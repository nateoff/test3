"""유저가 보는 것을 읽는 도구 — 기능 중심 테스트가 쓴다.

화면에서 읽는 것은 보이는 글, 순서, 링크뿐이다. 클래스 이름이나 태그 구조 같은 HTML의 세부는 보지 않는다.
2022년 원본 판(Wagtail 2.16)과 목표 판 양쪽에서 같은 코드가 돈다. 표준 라이브러리와 Django 테스트 도구만 쓴다.
"""
import contextlib
import datetime as real_datetime
import io
import json
import os
import re
import shutil
import tempfile
from html.parser import HTMLParser
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected")
MENU_NAMES = ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]
SEARCH_TERMS = ["bread", "bakery", "wagtail", "blog", "sourdough", "reykjavik", "flour", "zzzznothing"]
# 매장 영업 상태는 지금 시각에 따라 바뀐다 — 시각을 고정해 본다(2024-01-01은 월요일, 2024-01-07은 일요일)
FROZEN = {
    "월요일 10:00": (2024, 1, 1, 10, 0),
    "월요일 03:00": (2024, 1, 1, 3, 0),
    "일요일 12:00": (2024, 1, 7, 12, 0),
}
NOT_A_SCREEN = ("/admin", "/django-admin", "/api", "/documents", "/media", "/static", "/search", "/__debug__")
VOID = {"br", "img", "input", "hr", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_MEDIA = tempfile.mkdtemp(prefix="bakery-test-media-")


class _Reader(HTMLParser):
    def __init__(self, menu_id=None):
        super().__init__(convert_charrefs=True)
        self.menu_id, self.menu_depth, self.menu = menu_id, 0, []
        self.skip, self.chunks, self.links, self.toggles = 0, [], [], []
        self.labels, self.fields = [], []
        self._a = self._h = self._label = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        if self.menu_depth:
            if tag not in VOID:
                self.menu_depth += 1
        elif self.menu_id and a.get("id") == self.menu_id:
            self.menu_depth = 1
        target = a.get("data-target") or a.get("data-bs-target") or ""
        if tag == "button" and target.startswith("#"):
            self.toggles.append(target[1:])
        if tag in HEADINGS:
            self._h = []
        if tag == "a":
            self._a = {"href": a.get("href"), "text": [], "heading": None,
                       "before": " ".join(self._h) if self._h is not None else None}
        if tag == "label":
            self._label = []
        if tag in ("input", "textarea", "select") and a.get("name"):
            self.fields.append({"tag": tag, "name": a["name"], "type": a.get("type"), "options": []})
        if tag == "option" and self.fields and self.fields[-1]["tag"] == "select":
            self.fields[-1]["options"].append(a.get("value"))

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if self.menu_depth and tag not in VOID:
            self.menu_depth -= 1
        if tag in HEADINGS and self._h is not None:
            if self._a is not None and self._a["heading"] is None and self._a["before"] is None:
                self._a["heading"] = " ".join(self._h)
            self._h = None
        if tag == "label" and self._label is not None:
            self.labels.append(" ".join(self._label))
            self._label = None
        if tag == "a" and self._a is not None:
            link = {"href": self._a["href"], "text": " ".join(self._a["text"]),
                    "heading": self._a["heading"], "before": self._a["before"]}
            self.links.append(link)
            if self.menu_depth:
                self.menu.append([link["text"], link["href"]])
            self._a = None

    def handle_data(self, data):
        if self.skip:
            return
        s = " ".join(data.split())
        if not s:
            return
        self.chunks.append(s)
        for buf in (self._h, self._label, self._a["text"] if self._a is not None else None):
            if buf is not None:
                buf.append(s)


class Screen:
    """한 화면에서 유저가 보는 것."""

    def __init__(self, resp):
        self.status = resp.status_code
        html = resp.content.decode("utf-8", "replace")
        first = _Reader()
        first.feed(html)
        self.toggle = first.toggles[0] if first.toggles else None
        r = _Reader(self.toggle)
        r.feed(html)
        self.chunks, self.links, self.menu = r.chunks, r.links, r.menu
        self.labels, self.fields = r.labels, r.fields
        self.text = " ".join(r.chunks)

    def after(self, label):
        """글 조각 label 바로 다음에 보이는 글."""
        for i, c in enumerate(self.chunks[:-1]):
            if c == label:
                return self.chunks[i + 1]
        return None

    def new_since(self, other):
        """다른 화면에는 없고 이 화면에만 보이는 글."""
        seen = set(other.chunks)
        return [c for c in self.chunks if c not in seen]


def links_under(screen, prefix):
    """prefix 바로 아래 화면으로 가는 링크를 화면에 나온 순서대로(같은 주소는 한 번만)."""
    pat = re.compile("^" + re.escape(prefix) + r"[^/?#]+/$")
    out, seen = [], set()
    for l in screen.links:
        if l["href"] and pat.match(l["href"]) and l["href"] not in seen:
            seen.add(l["href"])
            out.append(l)
    return out


@contextlib.contextmanager
def at(key):
    y, mo, d, h, mi = FROZEN[key]

    class Frozen(real_datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(y, mo, d, h, mi)

    with mock.patch("bakerydemo.locations.models.datetime", Frozen):
        yield


@override_settings(MEDIA_ROOT=_MEDIA)
class SiteCase(TestCase):
    """테스트 DB에 원본 서버와 같은 예제 데이터를 넣는다(`manage.py load_initial_data`)."""

    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(_MEDIA, ignore_errors=True)

    def see(self, url, **kw):
        # 유저의 브라우저처럼 넘겨 주는 주소는 따라간다
        return Screen(self.client.get(url, follow=True, **kw))


# --- 기능마다: 유저가 보는 것을 JSON으로 옮길 수 있는 값으로 읽는다 ---

def menu(t):
    home = t.see("/")
    screens, queue = {}, ["/"]
    while queue:
        url = queue.pop(0)
        if url in screens:
            continue
        s = t.see(url)
        screens[url] = {"status": s.status, "menu_same_as_home": s.menu == home.menu,
                        "has_menu_button": bool(s.toggle)}
        for l in s.links:
            h = l["href"] or ""
            if h.startswith("/") and not h.startswith("//") and not h.startswith(NOT_A_SCREEN) \
                    and "?" not in h and "#" not in h and h not in screens:
                queue.append(h)
    return {
        "menu": home.menu,
        "menu_names": [m[0] for m in home.menu],
        "menu_button_opens": "#" + home.toggle if home.toggle else None,
        "menu_destinations": {m[1]: t.see(m[1]).status for m in home.menu},
        "screens": screens,
    }


def blog(t):
    index = t.see("/blog/")
    posts = lambda s: [[l["heading"], l["href"]] for l in links_under(s, "/blog/")]
    tags = [[l["text"], l["href"]] for l in index.links if l["href"] and "/tags/" in l["href"]]
    missing = t.client.get("/blog/tags/zzzz-no-such-tag/", follow=True)
    landed = Screen(missing)
    return {
        "posts_in_order": posts(index),
        "post_dates": [re.sub(r"^.*?(\w+\.? \d{1,2}, \d{4}).*$", r"\1", l["text"]) for l in links_under(index, "/blog/")],
        "tags": tags,
        "posts_by_tag": {href: posts(t.see(href)) for _, href in tags},
        "missing_tag": {"lands_on": missing.redirect_chain[-1][0] if missing.redirect_chain else None,
                        "notice": [c for c in landed.new_since(index)]},
    }


def breads(t):
    out, url, seen = [], "/breads/", set()
    while url and url not in seen:
        seen.add(url)
        s = t.see(url)
        for l in links_under(s, "/breads/"):
            d = t.see(l["href"])
            out.append({"title": l["heading"], "url": l["href"], "in_list": l["text"],
                        "origin": d.after("Origin"), "type": d.after("Type")})
        nxt = [l["href"] for l in s.links if l["text"].lower().startswith("next") and (l["href"] or "").startswith("?")]
        url = "/breads/" + nxt[0] if nxt else None
    return {"breads": out, "count": len(out)}


def locations(t):
    out = {}
    for l in links_under(t.see("/locations/"), "/locations/"):
        entry = {"title": l["heading"] or l["text"], "status_by_time": {}}
        for key in FROZEN:
            with at(key):
                s = t.see(l["href"])
            entry["status_by_time"][key] = [c for c in s.chunks if "currently" in c]
        try:
            i, j = s.chunks.index("Opening hours"), s.chunks.index("Address")
            entry["opening_hours"] = " ".join(s.chunks[i + 1:j])
        except ValueError:
            entry["opening_hours"] = None
        out[l["href"]] = entry
    return out


def search(t):
    out = {}
    for q in SEARCH_TERMS + [""]:
        s = t.see("/search/", data={"q": q} if q else {})
        out[q or "(빈 검색)"] = {
            "status": s.status,
            "results": [[(l["before"] or "").strip(), l["text"], l["href"]]
                        for l in s.links if l["before"] is not None and [l["text"], l["href"]] not in s.menu],
            "says_no_results": "No results found" in s.text,
            "says_nothing_searched": "search for anything" in s.text,
        }
    return out


def contact(t):
    url = "/contact-us/"
    form = t.see(url)
    data = {}
    for f in form.fields:
        n, ty = f["name"], f["type"]
        if n in ("csrfmiddlewaretoken", "q") or ty in ("submit", "hidden"):
            continue
        if f["tag"] == "select":
            opts = [o for o in f["options"] if o]
            data[n] = opts[0] if opts else ""
        elif ty == "email":
            data[n] = "visitor@example.com"
        elif ty == "number":
            data[n] = "3"
        elif ty == "url":
            data[n] = "https://example.com/"
        elif ty == "date":
            data[n] = "2024-01-01"
        elif ty in ("checkbox", "radio"):
            data[n] = "on"
        else:
            data[n] = "Feature test message"
    sent = Screen(t.client.post(url, data))
    empty = Screen(t.client.post(url, {}))
    return {
        "labels": form.labels,
        "fields": sorted(data),
        "after_sending": {"status": sent.status, "shows": sent.new_since(form), "form_still_shown": bool(sent.labels)},
        "after_sending_empty": {"status": empty.status, "shows": empty.new_since(form),
                                "form_still_shown": bool(empty.labels)},
    }


def api(t):
    first = t.client.get("/api/v2/pages/").json()
    items, offset = [], 0
    while True:
        j = t.client.get("/api/v2/pages/", {"offset": offset, "limit": 20}).json()
        items += j.get("items", [])
        offset += 20
        if offset >= j.get("meta", {}).get("total_count", 0):
            break
    return {"/api/v2/pages/": first, "all_items": items}


def data(t):
    try:
        from wagtail.models import Page
    except ImportError:  # 2022년 원본 판
        from wagtail.core.models import Page
    from wagtail.images import get_image_model

    Image = get_image_model()
    pages = [list(r) for r in Page.objects.order_by("id").values_list("id", "title", "slug", "url_path", "live")]
    images = [list(r) for r in Image.objects.order_by("id").values_list("id", "title", "file", "width", "height")]
    return {"page_count": len(pages), "image_count": len(images), "pages": pages, "images": images}


FEATURES = {"menu": menu, "blog": blog, "breads": breads, "locations": locations,
            "search": search, "contact": contact, "api": api, "data": data}


def plain(value):
    """JSON 파일에서 읽은 값과 견줄 수 있게 바꾼다."""
    return json.loads(json.dumps(value, ensure_ascii=False, default=str))


def expected(name):
    with open(os.path.join(EXPECTED_DIR, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)
