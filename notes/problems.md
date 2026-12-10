# 문제 기록 (초안) — 올리기를 막는 것과, 유지할 기능을 깨뜨릴 수 있는 것

- `notes/gap.md`의 24줄 가운데 올리기를 막는 줄(1~11번)과 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄만 문제로 올렸다. 번호는 `gap.md`의 번호다. 뺀 줄은 맨 아래 「올리지 않은 줄」에 있다.
- 초안이다. 무엇을 문제로 올릴지는 사람이 고른다.
- 근거의 파일:줄은 2022년 원본인 `legacy-start` 태그 기준이다(`git show legacy-start:<파일>`).
- 요청은 `notes/request.md`에 있다. 유지할 기능 여덟 줄은 `notes/keep.md`와 같고, `keep.md` 쪽에 구체적인 값(메뉴 이름, 페이지 · 이미지 수)이 더 적혀 있다.
- 확인 방법은 `bakerydemo` 폴더에서 PowerShell로 치는 명령이다. 새 판의 가상환경은 `.venv312`다.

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
git grep -n -E "<패턴>" -- . ":!notes" ":!harness" ":!CLAUDE.md"
```

**D. 서버** — 브라우저로 볼 때는 새 판 서버를 띄운다.

```powershell
.\.venv312\Scripts\python.exe manage.py runserver 8040
```

## 올리기를 막는 것

| # | 문제 | 근거 | 완료 상태 | 직접 해 볼 확인 | 얽힘 |
|---|---|---|---|---|---|
| 1 | 버전 고정: Django `<4.1`, wagtail `<2.17`, Python 3.10.2. wagtail 8.1은 `Django>=5.2` · Python `>=3.11`, Django 6.0은 Python `>=3.12`를 요구한다 | `requirements/base.txt:1`, `:3` · `runtime.txt:1` | `.venv312`에 Python 3.12 · Django 6.0.x · Wagtail 8.1이 설치되어 있다 | `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"` → `3.12.16 6.0.11 8.1` | 2 · 23번과 같은 파일이라 함께 고친다 |
| 2 | `wagtailfontawesome` 패키지가 `pkg_resources`와 `wagtail.core`를 import한다. 둘 다 새 환경에 없다 | `requirements/base.txt:4` · `bakerydemo/settings/base.py:65` · 패키지의 `wagtail_hooks.py:2`, `:11` | 패키지가 requirements와 `INSTALLED_APPS`에서 빠졌다 | C의 패턴 `wagtailfontawesome` → 주석 한 줄(`bakerydemo/base/wagtail_hooks.py`)만 나온다 | 12번과 함께 풀어야 한다(패키지만 빼면 모든 화면이 죽는다) |
| 3 | `wagtail.core` 모듈이 5.0에서 없어졌다 | `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `bakerydemo/search/views.py:5` · `bakerydemo/base/blocks.py:3` · `bakerydemo/base/models.py:16-17` · `bakerydemo/blog/models.py:14-15` · `bakerydemo/breads/models.py:10-11` · `bakerydemo/locations/models.py:9`, `:11` · `bakerydemo/base/templatetags/navigation_tags.py:3` · `bakerydemo/base/management/commands/load_initial_data.py:8` | 저장소에 `wagtail.core`를 import하는 줄이 없다 | C의 패턴 `wagtail\.core` → `tests/feature_snapshot.py`의 원본 판용 한 줄만 나온다 | 3 · 4 · 5 · 6 · 7번은 하나라도 남으면 A가 통과하지 않는다. 함께 풀고 A로 한 번에 확인한다 |
| 4 | 옛 마이그레이션이 `wagtail.core`를 import한다 | 마이그레이션 8개 파일 36곳 (예: `bakerydemo/base/migrations/0001_initial.py`) | 마이그레이션이 오류 없이 읽히고 미적용이 없다. import 경로 말고는 바뀐 것이 없다 | `.\.venv312\Scripts\python.exe manage.py showmigrations` 가 오류 없이 돌고 `[ ]`가 없다. `git diff legacy-start -- "*/migrations/000[1-6]*"` 에 import 줄만 보인다 | 3번과 함께. 13번의 새 마이그레이션은 이것이 풀려야 만들 수 있다 |
| 5 | `edit_handlers` 모듈과 옛 패널 4종이 없어졌다 | `bakerydemo/base/models.py:8`, `:19`, `:129` · `bakerydemo/blog/models.py:13`, `:16`, `:18`, `:38` · `bakerydemo/breads/models.py:7`, `:14` · `bakerydemo/locations/models.py:10`, `:13` (쓰는 곳 27곳) | 옛 모듈과 옛 패널 이름이 저장소에 없다 | C의 패턴 `edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|PageChooserPanel\|SnippetChooserPanel` → 아무것도 안 나온다 | 3번과 함께 |
| 6 | `wagtail.contrib.modeladmin`이 6.0에서 없어졌다 | `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2`, `:71-72` | 관리자 메뉴 묶음 2개가 스니펫 뷰셋으로 등록되어 있다 | C의 패턴 `modeladmin` → 주석 한 줄만 나온다. D를 띄우고 관리자 메뉴에 「Bread Categories」 · 「Bakery Misc」가 보인다 | 3번과 함께. 올리지 않은 16번(아이콘 이름 · 스니펫 겹침)이 여기서 같이 풀린다 |
| 7 | 검색 기록 모델 `Query`의 자리가 옮겨져 검색 화면이 import에서 죽는다 | `bakerydemo/search/views.py:6` | 검색 화면이 오류 없이 결과를 낸다 | D를 띄우고 http://127.0.0.1:8040/search/?q=bread 가 결과를 보여 준다 | 3번과 함께. 14번의 앞 단계다 |
| 8 | 배포 설정의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`가 Django 5.1에서 없어졌다 | `bakerydemo/settings/production.py:92`, `:101`, `:110` | 배포 설정이 `STORAGES`를 쓴다 | C의 패턴 `STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE` → 주석 한 줄만 나온다 | 8 · 9 · 10 · 11번은 배포 묶음이다. 한 환경(Docker)에서 함께 확인한다 |
| 9 | 배포 설정의 Elasticsearch 5 백엔드와 `RequestsHttpConnection`이 없어졌다 | `bakerydemo/settings/production.py:51`, `:54`, `:58`, `:62` · `requirements/production.txt:2` | 배포 설정이 Elasticsearch 8 백엔드를 쓰고, 실제 서버에 색인이 만들어진다 | C의 패턴 `elasticsearch5\|RequestsHttpConnection` → 주석만 나온다. 색인은 Elasticsearch 8 서버가 있는 곳에서 `manage.py update_index` | 8번과 함께 |
| 10 | 배포용 패키지가 2019년 버전으로 고정되어 Django 6 · Python 3.12와 함께 설치되지 않는다 | `requirements/production.txt:4-15` | 배포용 requirements가 Linux에서 끝까지 설치된다 | Linux나 Docker에서 `pip install -r requirements.txt` (uwsgi는 Windows에서 빌드되지 않는다) | 8번과 함께 |
| 11 | Docker 이미지가 Python 3.9다 | `Dockerfile:1`, `:33` | 이미지가 Python 3.12로 빌드되고 뜬다 | Docker가 있는 곳에서 `docker build .` | 8번과 함께 |

8~11번은 이 PC에서 끝까지 확인할 수 없다. 설정이 읽히는 것(`check`)까지만 볼 수 있다.

## 유지할 기능을 깨뜨릴 수 있는 것

| # | 걸린 기능 (keep.md) | 문제 | 근거 | 완료 상태 | 직접 해 볼 확인 | 얽힘 |
|---|---|---|---|---|---|---|
| 12 | 메뉴 (모든 화면) | 머리 템플릿이 2번 패키지의 템플릿 태그를 부른다. 패키지를 빼면 모든 화면이 템플릿 오류로 죽고, 태그만 지우면 아이콘이 사라진다 | `bakerydemo/templates/includes/head.html:30-31` | 모든 화면이 뜨고 아이콘이 그대로 보인다 | B에서 `--only "^/pages"` → `다른 곳 0`. D를 띄우고 http://127.0.0.1:8040/blog/ 의 바닥글 아이콘 3개와 경로 표시의 집 아이콘을 본다 | 2번과 함께 풀어야 한다 |
| 13 | 데이터 · 블로그 · 빵 · 매장의 본문 | StreamField 저장 방식이 글자 열에서 JSON 열로 바뀐다. 새 마이그레이션이 필요하다 | `bakerydemo/base/models.py:124`, `:174`, `:306`, `:350` · `bakerydemo/blog/models.py:70` · `bakerydemo/breads/models.py:101` · `bakerydemo/locations/models.py:142` | 새 마이그레이션이 있고, 옮긴 뒤 본문과 DB 값이 올리기 전과 같다 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` → `No changes detected`. B에서 `--only "^/pages"` → `다른 곳 0` | 3 · 4 · 5번이 풀려야 시작할 수 있다. 실제 DB를 바꾸므로 백업이 먼저다 |
| 14 | 검색 | 검색 엔진이 `django-modelsearch`로 바뀐다. 색인을 다시 만들어야 하고 결과가 달라질 수 있다 | `bakerydemo/search/views.py:27-37` · `bakerydemo/settings/base.py:182` | 색인을 다시 만든 뒤 검색 결과가 올리기 전과 같다. 다른 곳은 사람이 받아들인 것뿐이다 | B에서 `--only "^/search"`. 지금은 `다른 곳 2`가 나온다(둘 다 "bread"의 Bagel, `notes/decisions.md` 1번) | 7번이 풀려야 한다. 13번의 마이그레이션 뒤에 `update_index`를 돌려야 한다. 받아들일지가 미정이라 완료 상태도 미정이다 |
| 19 | 외부 연동 API | 여러 판을 건너뛰며 응답 항목이 늘거나 바뀔 수 있다 | `bakerydemo/api.py` 전체 | `/api/v2/pages/`의 항목 이름과 값이 올리기 전과 같다 | B에서 `--only "^/api"` → `다른 곳 0` | 고칠 곳이 아니라 확인할 곳이다 |
| 20 | 문의 | Django 5에서 폼 기본 렌더링이 바뀌었다 | `bakerydemo/templates/base/form_page.html:38-48` | 입력란과 감사 화면이 올리기 전과 같다 | B에서 `--only "^/forms"` → `다른 곳 0`. 또는 D를 띄우고 http://127.0.0.1:8040/contact-us/ 에서 보내 본다 | 확인할 곳 |
| 21 | 블로그 (태그) | 태그 정렬 `sorted(set(tags))`가 taggit 내부 비교에 기댄다(taggit 2.1 → 6.1) | `bakerydemo/blog/models.py:218` | 태그의 순서와 태그별 글이 올리기 전과 같다 | B에서 `--only "^/blog_tags"` → `다른 곳 0` | 확인할 곳 |
| 22 | 매장 (영업 상태) | 서버의 현재 시각에 기대어, 확인할 때마다 문구가 달라진다 | `bakerydemo/locations/models.py:186` | 같은 시각에서 영업 상태 문구가 올리기 전과 같다 | B에서 `--only "^/locations_by_time"` → `다른 곳 0` (스크립트가 시각을 월요일 10시 · 3시로 고정한다) | 판과 무관하다. 테스트의 시각 고정으로 푼다 |

- 메뉴의 ☰ 단추와 빵의 원산지 · 종류는 `gap.md`에 따로 오른 위험이 없다. ☰ 단추는 브라우저 창을 좁혀 직접 눌러 보고, 빵은 13번의 `"^/pages"` 비교에 들어 있다.
- 데이터(페이지 31 · 이미지 37)는 올리기 전 DB `..\backup\bakerydemodb.legacy`와 견준다: `tests\feature_snapshot.py db --db <DB> --out <결과.json>`으로 양쪽을 덤프해 비교한다.

## 올리지 않은 줄

| # | gap.md의 줄 | 뺀 이유 |
|---|---|---|
| 15 | 예제 데이터 적재(`load_initial_data`) | 빈 DB를 새로 채울 때만 쓴다. `keep.md`의 데이터는 이미 있는 DB의 것이라 걸리지 않는다 |
| 16 | 관리자 메뉴와 아이콘 | 관리자 화면은 `keep.md`의 범위(유저 화면 · API)가 아니다. 6번을 풀 때 같이 풀린다 |
| 17 | 관리자에서 제목 → 주소 자동 입력 | 관리자 화면의 편의 기능이다. 유저 화면과 API에 닿지 않는다 |
| 18 | 알림 메일의 주소(`BASE_URL`) | 관리자 알림 메일에만 쓰인다. 남겨도 뜨는 데 지장이 없다 |
| 23 | 디버그 도구(`django-debug-toolbar`) | 개발용 도구다. 1번에서 `requirements/base.txt`를 고칠 때 같이 풀린다 |
| 24 | 없어진 설정(`USE_L10N` · 검색 `INDEX`) | 남겨 두면 무시될 뿐 막지도 깨뜨리지도 않는다 |

빼기는 했지만 15번은 새 PC에 설치하는 사람에게, 16 · 17번은 글을 올리는 사람에게 보인다. 올릴지는 사람이 고른다.
