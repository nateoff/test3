# 풀어야 할 문제 — 올리기를 막는 것과, 유지할 기능을 깨뜨릴 수 있는 것

- `notes/gap.md`에서 올리기를 막는 줄(1~11번)과 `notes/keep.md`의 8개 기능을 깨뜨릴 수 있는 줄만 골랐다. 번호는 `gap.md`의 번호다.
- 근거의 파일:줄은 2022년 원본인 `legacy-start` 태그 기준이다(`git show legacy-start:<파일>`).
- 확인 방법은 올린 브랜치(`upgrade-wagtail-8.1`)의 `bakerydemo` 폴더에서 PowerShell로 치는 명령이다.

## 확인에 쓰는 공통 명령

**A. 새 판이 뜨는지** — 마지막 줄이 `System check identified no issues`이면 통과다.

```powershell
.\.venv312\Scripts\python.exe -Wa manage.py check
```

**B. 올리기 전과 견주기** — DB 사본으로 스냅숏을 잡아 원본 판의 것(`..\backup\legacy.json`)과 비교한다. `--only` 뒤에 볼 구역을 적는다.

```powershell
Copy-Item bakerydemodb ..\backup\check.db -Force
.\.venv312\Scripts\python.exe tests\feature_snapshot.py capture --db ..\backup\check.db --out ..\backup\check.json
.\.venv312\Scripts\python.exe tests\feature_snapshot.py compare ..\backup\legacy.json ..\backup\check.json --only "^/api"
```

**C. 옛 이름이 남았는지** — 표에 적은 것만 나오면 통과다.

```powershell
git grep -n -E "<패턴>" -- . ":!notes"
```

**D. 서버** — 브라우저로 볼 때는 새 판 서버를 띄운다.

```powershell
.\.venv312\Scripts\python.exe manage.py runserver 8040
```

## 올리기를 막는 것

| # | 문제 | 근거 | 풀렸는지 확인하는 방법 |
|---|---|---|---|
| 1 | 버전 고정: Django `<4.1`, wagtail `<2.17`, Python 3.10.2 | `requirements/base.txt:1`, `:3` · `runtime.txt:1` | `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"` → `3.12.16 6.0.11 8.1` |
| 2 | `wagtailfontawesome` 패키지가 `pkg_resources`와 `wagtail.core`를 import해 새 판에서 뜨지 않는다 | `requirements/base.txt:4` · `bakerydemo/settings/base.py:65` | C의 패턴 `wagtailfontawesome` → 주석 한 줄(`bakerydemo/base/wagtail_hooks.py`)만 나온다 |
| 3 | `wagtail.core` 모듈이 5.0에서 없어졌다 | `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `bakerydemo/search/views.py:5` · `bakerydemo/base/blocks.py:3` · `bakerydemo/base/models.py:16-17` · `bakerydemo/blog/models.py:14-15` · `bakerydemo/breads/models.py:10-11` · `bakerydemo/locations/models.py:9`, `:11` · `bakerydemo/base/templatetags/navigation_tags.py:3` · `bakerydemo/base/management/commands/load_initial_data.py:8` | C의 패턴 `wagtail\.core` → 아무것도 안 나온다. 이어서 A |
| 4 | 옛 마이그레이션이 `wagtail.core`를 import한다 | 마이그레이션 8개 파일 36곳 (예: `bakerydemo/base/migrations/0001_initial.py`) | `.\.venv312\Scripts\python.exe manage.py showmigrations` 가 오류 없이 돌고 `[ ]`(미적용)가 없다 |
| 5 | `edit_handlers` 모듈과 옛 패널 4종이 없어졌다 | `bakerydemo/base/models.py:8`, `:19`, `:129` · `bakerydemo/blog/models.py:13`, `:16`, `:18`, `:38` · `bakerydemo/breads/models.py:7`, `:14` · `bakerydemo/locations/models.py:10`, `:13` (쓰는 곳 27곳) | C의 패턴 `edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|PageChooserPanel\|SnippetChooserPanel` → 아무것도 안 나온다 |
| 6 | `wagtail.contrib.modeladmin`이 6.0에서 없어졌다 | `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2`, `:71-72` | C의 패턴 `modeladmin` → 주석 한 줄만 나온다. A 통과 |
| 7 | 검색 기록 모델 `Query`의 자리가 옮겨져 검색 화면이 import에서 죽는다 | `bakerydemo/search/views.py:6` | D를 띄우고 http://127.0.0.1:8040/search/?q=bread 가 오류 없이 결과를 보여 준다 |
| 8 | 배포 설정의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`가 Django 5.1에서 없어졌다 | `bakerydemo/settings/production.py:92`, `:101`, `:110` | C의 패턴 `STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE` → 주석 한 줄만 나온다 |
| 9 | 배포 설정의 Elasticsearch 5 백엔드와 `RequestsHttpConnection`이 없어졌다 | `bakerydemo/settings/production.py:51`, `:54`, `:58`, `:62` · `requirements/production.txt:2` | C의 패턴 `elasticsearch5\|RequestsHttpConnection` → 주석만 나온다. 실제 연결은 Elasticsearch 8 서버가 있어야 확인된다 |
| 10 | 배포용 패키지가 2019년 버전으로 고정되어 Django 6 · Python 3.12와 함께 설치되지 않는다 | `requirements/production.txt:4-15` | Linux나 Docker에서 `pip install -r requirements.txt` 가 끝까지 된다 (uwsgi는 Windows에서 빌드되지 않는다) |
| 11 | Docker 이미지가 Python 3.9다 | `Dockerfile:1`, `:33` | Docker가 있는 곳에서 `docker build .` 가 끝까지 된다 |

8~11번은 이 PC에서 끝까지 확인할 수 없다. 지금까지 본 것은 배포용 패키지를 설치해 production 설정으로 `manage.py check`가 통과하는 데까지다.

## 유지할 기능을 깨뜨릴 수 있는 것

| # | 걸린 기능 (keep.md) | 문제 | 근거 | 풀렸는지 확인하는 방법 |
|---|---|---|---|---|
| 12 | 모든 화면 (메뉴 포함) | 머리 템플릿이 2번 패키지의 템플릿 태그를 부른다. 패키지를 빼면 모든 화면이 템플릿 오류로 죽고, 태그만 지우면 아이콘이 사라진다 | `bakerydemo/templates/includes/head.html:30-31` | B에서 `--only "^/pages"` → `다른 곳 0`. D를 띄우고 http://127.0.0.1:8040/blog/ 의 바닥글 아이콘 3개와 경로 표시의 집 아이콘이 보인다 |
| 13 | 데이터 · 모든 화면의 본문 | StreamField 저장 방식이 글자 열에서 JSON 열로 바뀐다 | `bakerydemo/base/models.py:124`, `:174`, `:306`, `:350` · `bakerydemo/blog/models.py:70` · `bakerydemo/breads/models.py:101` · `bakerydemo/locations/models.py:142` | B에서 `--only "^/pages"` → `다른 곳 0` |
| 14 | 검색 | 검색 엔진이 `django-modelsearch`로 바뀌어 색인을 다시 만들어야 하고 결과가 달라질 수 있다 | `bakerydemo/search/views.py:27-37` · `bakerydemo/settings/base.py:182` | B에서 `--only "^/search"` → `다른 곳 2` (둘 다 "bread"의 Bagel, 아래 참고) |
| 19 | 외부 연동 API | 여러 판을 건너뛰며 응답 항목이 늘거나 바뀔 수 있다 | `bakerydemo/api.py` 전체 | B에서 `--only "^/api"` → `다른 곳 0` |
| 20 | 문의 | Django 5에서 폼 기본 렌더링이 바뀌었다 | `bakerydemo/templates/base/form_page.html:38-48` | B에서 `--only "^/forms"` → `다른 곳 0`. 또는 D를 띄우고 http://127.0.0.1:8040/contact-us/ 에서 보내 감사 화면이 뜨는지 본다 |
| 21 | 블로그 (태그) | 태그 정렬 `sorted(set(tags))`가 taggit 내부 비교에 기댄다(taggit 2.1 → 6.1) | `bakerydemo/blog/models.py:218` | B에서 `--only "^/blog_tags"` → `다른 곳 0`. 또는 http://127.0.0.1:8040/blog/ 에서 태그를 눌러 본다 |
| 22 | 매장 (영업 상태) | 서버의 현재 시각에 기대어, 확인할 때마다 문구가 달라진다 | `bakerydemo/locations/models.py:186` | B에서 `--only "^/locations_by_time"` → `다른 곳 0` (스크립트가 시각을 월요일 10시 · 3시로 고정한다) |

- 메뉴의 ☰ 단추와 빵의 원산지 · 종류는 `gap.md`에 따로 오른 위험이 없다. ☰ 단추는 브라우저 창을 좁혀 직접 눌러 보고, 빵은 13번의 `"^/pages"` 비교에 들어 있다.
- 데이터(페이지 31 · 이미지 37)는 올리기 전 DB `..\backup\bakerydemodb.legacy`와 견준다: `tests\feature_snapshot.py db --db <DB> --out <결과.json>`으로 양쪽을 덤프해 비교한다.

## 알아 둘 점

- **14번은 0이 아니라 2가 정상이다.** 원본은 "bread" 검색에 Bagel이 나왔는데, 번호가 같은 이미지 「Rye Bread」의 색인을 잘못 맞춘 결과였다. 이 차이를 받아들일지는 정해야 한다.
- **B는 화면을 그리며 이미지 변환본을 `bakerydemo/media`에 만든다.** git이 무시하는 캐시라 해는 없다.
- **뺀 줄:** 15(예제 데이터 적재) · 16 · 17(관리자 화면) · 18(알림 메일 주소) · 23(디버그 도구) · 24(없어진 설정)는 올리기를 막지도, `keep.md`의 기능을 깨뜨리지도 않아 뺐다.
