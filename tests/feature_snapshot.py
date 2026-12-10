"""기능 스냅숏 — 판을 올리기 전후에 유저가 보는 것이 그대로인지 견준다.

    python tests/feature_snapshot.py capture --db <DB 사본> --out <결과.json>
    python tests/feature_snapshot.py compare <전.json> <후.json>

capture는 DB 사본에 대고 돈다(검색 기록 · 문의 제출이 DB에 쓰이므로 작업본 DB에는 쓰지 않는다).
원본(Wagtail 2.16)과 새 판 양쪽에서 같은 스크립트가 돈다. 표준 라이브러리 + Django 테스트 클라이언트만 쓴다.
담는 것: 화면마다 상태 코드 · 보이는 글 · 링크, 메뉴, 블로그 순서와 태그, 매장 영업 상태(시각 고정),
검색, 문의 제출, /api/v2/pages/ 응답, DB의 페이지 · 이미지 · 앱 테이블.
"""
import argparse
import datetime as real_datetime
import hashlib
import json
import os
import re
import sqlite3
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEARCH_TERMS = ["bread", "bakery", "wagtail", "blog", "sourdough", "reykjavik", "flour", "zzzznothing"]
# 매장 영업 상태는 지금 시각에 따라 바뀐다 — 두 시각으로 고정해 본다(월요일 낮 · 월요일 새벽)
FROZEN = {"mon_1000": (2024, 1, 1, 10, 0), "mon_0300": (2024, 1, 1, 3, 0)}
DB_TABLE_PREFIXES = ("base_", "blog_", "breads_", "locations_", "taggit_")
DB_TABLES = ("wagtailcore_page", "wagtailimages_image", "wagtailcore_site", "wagtailcore_collection")


class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.links, self.skip, self.imgs = [], [], 0, 0
        self.nav_depth, self.nav, self.toggle = 0, [], None
        self.fields, self.form_action = [], None
        self._a = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        if self.nav_depth:
            if tag not in ("br", "img", "input", "hr", "meta", "link"):
                self.nav_depth += 1
        elif a.get("id") == "main-navigation":
            self.nav_depth = 1
        if tag == "button" and "navbar-toggle" in (a.get("class") or ""):
            self.toggle = {k: a.get(k) for k in ("data-toggle", "data-target", "aria-label")}
        if tag == "img":
            self.imgs += 1
        if tag == "a":
            self._a = [a.get("href"), ""]
        if tag == "form" and (a.get("method") or "").lower() == "post":
            self.form_action = a.get("action")
        if tag in ("input", "textarea", "select") and a.get("name"):
            self.fields.append({"tag": tag, "name": a["name"], "type": a.get("type"), "required": "required" in a})
        if tag == "option" and self.fields and self.fields[-1]["tag"] == "select":
            self.fields[-1].setdefault("options", []).append(a.get("value"))

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if self.nav_depth and tag not in ("br", "img", "input", "hr", "meta", "link"):
            self.nav_depth -= 1
        if tag == "a" and self._a:
            link = [self._a[0], " ".join(self._a[1].split())]
            self.links.append(link)
            if self.nav_depth:
                self.nav.append(link)
            self._a = None

    def handle_data(self, data):
        if self.skip:
            return
        self.text.append(data)
        if self._a:
            self._a[1] += data


def parse(html):
    p = Extract()
    p.feed(html)
    return p


def page_facts(resp):
    html = resp.content.decode("utf-8", "replace")
    p = parse(html)
    return {
        "status": resp.status_code,
        "text": " ".join(" ".join(p.text).split()),
        "links": p.links,
        "nav": p.nav,
        "toggle": p.toggle,
        "imgs": p.imgs,
    }


def dump_db(path):
    con = sqlite3.connect(path)
    out = {}
    names = [r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
    for t in names:
        if not (t in DB_TABLES or t.startswith(DB_TABLE_PREFIXES)):
            continue
        cur = con.execute('select * from "%s"' % t)
        cols = [c[0] for c in cur.description]
        rows = []
        for r in cur.fetchall():
            row = {}
            for c, v in zip(cols, r):
                if isinstance(v, bytes):
                    v = "bytes:" + hashlib.sha1(v).hexdigest()
                if isinstance(v, str) and v[:1] in "[{":
                    try:
                        v = {"json": json.loads(v)}
                    except ValueError:
                        pass
                row[c] = v
            rows.append(row)
        key = "id" if "id" in cols else cols[0]
        rows.sort(key=lambda x: (str(type(x[key])), x[key]))
        out[t] = rows
    con.close()
    return out


def capture(db, out, media=None):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")
    sys.path.insert(0, ROOT)
    import django
    from django.conf import settings

    settings.DATABASES["default"]["NAME"] = os.path.abspath(db)
    if media:
        settings.MEDIA_ROOT = os.path.abspath(media)
    django.setup()
    from django.test import Client

    try:
        from wagtail.models import Page
    except ImportError:
        from wagtail.core.models import Page
    import wagtail
    import bakerydemo.locations.models as loc

    def freeze(key):
        y, mo, d, h, mi = FROZEN[key]

        class Frozen(real_datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(y, mo, d, h, mi)

        loc.datetime = Frozen

    freeze("mon_1000")
    c = Client()
    snap = {"versions": {"wagtail": wagtail.__version__, "django": django.get_version(),
                         "python": sys.version.split()[0]}}

    # 화면 — 공개된 모든 페이지
    pages = {}
    urls = []
    for pg in Page.objects.live().filter(depth__gt=1).order_by("path"):
        url = pg.url
        urls.append(url)
        pages[url] = page_facts(c.get(url))
        pages[url]["type"] = pg.specific_class.__name__
    snap["pages"] = pages

    # 매장 — 영업 상태를 두 시각에서
    hours = {}
    for key in FROZEN:
        freeze(key)
        for url, f in pages.items():
            if f["type"] in ("LocationPage", "LocationsIndexPage"):
                hours["%s @%s" % (url, key)] = page_facts(c.get(url))["text"]
    freeze("mon_1000")
    snap["locations_by_time"] = hours

    # 블로그 — 태그 화면(목록 화면의 태그 링크를 따라간다)
    tags = {}
    for url, f in pages.items():
        if f["type"] == "BlogIndexPage":
            for href, _ in f["links"]:
                if href and "/tags/" in href and href not in tags:
                    r = c.get(href, follow=True)
                    tags[href] = page_facts(r)
            r = c.get(url + "tags/zzzz-no-such-tag/", follow=True)
            tags[url + "tags/zzzz-no-such-tag/"] = page_facts(r)
    snap["blog_tags"] = tags

    # 검색
    search = {}
    for q in SEARCH_TERMS:
        r = c.get("/search/", {"q": q})
        f = page_facts(r)
        search[q] = {"status": f["status"], "text": f["text"],
                     "results": [l for l in f["links"] if l not in f["nav"]]}
    search["(empty)"] = page_facts(c.get("/search/"))["text"]
    snap["search"] = search

    # 문의 — 폼이 있는 화면에 값을 채워 보낸다
    forms = {}
    for url, f in pages.items():
        if f["type"] != "FormPage":
            continue
        p = parse(c.get(url).content.decode("utf-8"))
        data = {}
        for fld in p.fields:
            n, t = fld["name"], fld["type"]
            if n == "csrfmiddlewaretoken" or n == "q":
                continue
            if fld["tag"] == "select":
                opts = [o for o in fld.get("options", []) if o]
                data[n] = opts[0] if opts else ""
            elif t == "email":
                data[n] = "visitor@example.com"
            elif t == "number":
                data[n] = "3"
            elif t == "url":
                data[n] = "https://example.com/"
            elif t == "date":
                data[n] = "2024-01-01"
            elif t in ("checkbox", "radio"):
                data[n] = "on"
            elif t in ("submit", "hidden"):
                continue
            else:
                data[n] = "Snapshot test message"
        r = c.post(url, data)
        forms[url] = {"fields": [[x["tag"], x["name"], x["type"], x["required"]] for x in p.fields
                                 if x["name"] not in ("csrfmiddlewaretoken", "q")],
                      "posted": sorted(data), "result": page_facts(r)}
        forms[url + " (empty post)"] = page_facts(c.post(url, {}))["text"]
    snap["forms"] = forms

    # 외부 연동 API
    api = {}
    api["/api/v2/pages/"] = c.get("/api/v2/pages/").json()
    items, offset = [], 0
    while True:
        j = c.get("/api/v2/pages/", {"offset": offset, "limit": 20}).json()
        items += j.get("items", [])
        offset += 20
        if offset >= j.get("meta", {}).get("total_count", 0):
            break
    api["all_items"] = items
    api["fields=*"] = c.get("/api/v2/pages/", {"fields": "*"}).json()
    for t in ("blog.BlogPage", "breads.BreadPage", "locations.LocationPage"):
        api["type=%s&fields=*" % t] = c.get("/api/v2/pages/", {"type": t, "fields": "*"}).json()
    api["detail"] = {str(i["id"]): c.get("/api/v2/pages/%s/" % i["id"]).json() for i in items}
    api["/api/v2/images/"] = c.get("/api/v2/images/").json()
    api["/api/v2/documents/"] = c.get("/api/v2/documents/").json()
    snap["api"] = api

    # 그 밖의 URL
    other = {}
    for u in ("/sitemap.xml", "/no-such-page/", "/admin/", "/favicon.ico"):
        r = c.get(u)
        other[u] = {"status": r.status_code, "location": r.get("Location")}
    snap["other"] = other

    with open(out, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False, indent=1, sort_keys=True, default=str)
    print("capture: 화면 %d · 태그 화면 %d · 검색 %d · API 항목 %d → %s"
          % (len(pages), len(tags), len(search), len(items), out))


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a:
                out.append((path + "/" + str(k), "(없음)", b[k]))
            elif k not in b:
                out.append((path + "/" + str(k), a[k], "(없음)"))
            else:
                diff(a[k], b[k], path + "/" + str(k), out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, "%s[%d]" % (path, i), out)
    elif a != b:
        out.append((path, a, b))


def compare(before, after, only=None):
    with open(before, encoding="utf-8") as fh:
        a = json.load(fh)
    with open(after, encoding="utf-8") as fh:
        b = json.load(fh)
    a.pop("versions", None)
    print("판:", b.pop("versions", None))
    out = []
    diff(a, b, "", out)
    if only:
        out = [o for o in out if re.search(only, o[0])]
    for path, x, y in out:
        sx, sy = json.dumps(x, ensure_ascii=False, default=str), json.dumps(y, ensure_ascii=False, default=str)
        if len(sx) > 300 or len(sy) > 300:
            i = 0
            while i < min(len(sx), len(sy)) and sx[i] == sy[i]:
                i += 1
            s = max(0, i - 80)
            sx, sy = "…" + sx[s:i + 200], "…" + sy[s:i + 200]
        print("다름 %s\n   전: %s\n   후: %s" % (path, sx, sy))
    print("결과: 다른 곳 %d" % len(out))
    return 1 if out else 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture")
    c.add_argument("--db", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--media", help="미디어 폴더(주지 않으면 설정의 MEDIA_ROOT — 이미지 변환본이 그 폴더에 생긴다)")
    d = sub.add_parser("db")
    d.add_argument("--db", required=True)
    d.add_argument("--out", required=True)
    m = sub.add_parser("compare")
    m.add_argument("before")
    m.add_argument("after")
    m.add_argument("--only")
    args = ap.parse_args()
    if args.cmd == "capture":
        capture(args.db, args.out, args.media)
    elif args.cmd == "db":
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(dump_db(args.db), fh, ensure_ascii=False, indent=1, sort_keys=True)
        print("db →", args.out)
    else:
        return compare(args.before, args.after, args.only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
