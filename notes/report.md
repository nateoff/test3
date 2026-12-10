# 전후 비교 보고 — 완료 조건에 왔는가

- 결론: **완료 기준에 왔다(`harness/CONTRACT.md`의 여섯 조건).** 기능 중심 테스트 8개 중 1개가 실패하지만, 실패하는 곳은 사람이 받아들인 차이(검색 "bread"의 Bagel) 한 곳뿐이다. 배포 환경은 확인하지 못했다(맨 아래 「확인하지 못한 줄」).
- 처음 쓸 때의 결론은 「아직 아니다」였다. 2026-12-10에 차이를 받아들이고 완료 기준 3번을 고친 뒤 위와 같이 바뀌었다.
- 확인만 했다. 고친 것은 없다. 확인한 날: 2026-12-10.
- 원본 = 태그 `legacy-start`와 가상환경 `.venv`. 지금 = 브랜치 `upgrade-wagtail-8.1`의 작업 폴더와 `.venv312`.
- 기준은 요청 `notes/request.md`와 지킬 기능 체크리스트 `notes/keep.md`다. 유지할 기능 여덟 줄은 두 파일이 같다.
- 명령은 `bakerydemo` 폴더에서 PowerShell로 실행했다.

## 1. 판

| 항목 | 원본 | 지금 | 달라졌나 | 근거 (명령 → 출력) |
|---|---|---|---|---|
| Python · Django · Wagtail | 3.10.22 · 4.0.10 · 2.16.3 | 3.12.16 · 6.0.11 · 8.1 | 목표대로 | `.\.venv\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"` → `3.10.22 4.0.10 2.16.3` / 같은 명령을 `.venv312`로 → `3.12.16 6.0.11 8.1` |
| 새 판이 뜨는가 | — | 뜬다 | — | `.\.venv312\Scripts\python.exe -Wa manage.py check` → `System check identified no issues (0 silenced).` |
| 마이그레이션 | — | 빠진 것 없음 | — | `manage.py makemigrations --check --dry-run` → `No changes detected` / `manage.py showmigrations`에서 `[ ]` 0줄 |
| 원본 가상환경 | `lock-2022.txt` | 그대로 | 아니다 | `py -3.14 ..\setup\kituv.py pip freeze -p .venv`를 `..\setup\lock-2022.txt`와 대조 → 다른 줄 0 |
| 원본 태그 | `e6ce35a` | 그대로 | 아니다 | `git rev-parse --short "legacy-start^{commit}"` → `e6ce35a` |

## 2. 기능 중심 테스트

| 항목 | 고정할 때 | 지금 | 달라졌나 | 근거 |
|---|---|---|---|---|
| 테스트 수 | 8 | 8 | 아니다 | `.\.venv312\Scripts\python.exe manage.py test -v 2` → `Ran 8 tests in 12.670s` |
| 건너뛴 것 | 0 | 0 | 아니다 | 같은 출력에 `skipped`가 없다 |
| 결과 | — | 7개 통과 · 1개 실패 | — | 같은 출력 → `FAILED (failures=1)` |
| 완료 기준 3번에 맞는가 | — | 맞는다 | — | `FAIL`은 `test_5_search` 한 줄뿐 · `-`나 `+`로 시작하는 줄 3줄(Bagel이 빠진 줄, Black bread가 첫 자리로 온 줄, 원래 자리의 Black bread가 빠진 줄) |
| 기대값을 낸 판 | 원본 | — | — | 원본 소스 사본(`..\backup\legacy-src`)을 `.venv`로 돌려 기록 → `3.10.22 4.0.10 2.16.3` · `Ran 1 test` · `OK` |

- 고정할 때 = 오늘 테스트를 만든 때다. 테스트와 기대값은 커밋 `cece39b`에 들어 있고, 그 뒤로 바뀌지 않았다(`git diff --stat cece39b HEAD -- tests` → 출력 없음).
- 테스트는 새 판에서만 돌렸다. 기대값을 원본 판에서 같은 읽는 도구로 기록했으므로 원본 판에서는 8개 모두 맞는다고 보지만, 원본 판에서 `test_features.py`를 직접 돌리지는 않았다(「추측」).

## 3. 화면 — keep.md 의 줄마다

| keep.md의 줄 | 테스트 | 지금 | 유저가 보는 결과가 달라졌나 | 근거 (`manage.py test -v 2`의 줄) |
|---|---|---|---|---|
| 메뉴 | `test_1_menu` | 통과 | 아니다 | `manage.py test tests.test_features.KeepFeatures.test_1_menu` → `Ran 1 test` · `OK` |
| 블로그 | `test_2_blog` | 통과 | 아니다 | `test_2_blog … ok` |
| 빵 | `test_3_breads` | 통과 | 아니다 | `test_3_breads … ok` |
| 매장 | `test_4_locations` | 통과 | 아니다 | `test_4_locations … ok` |
| 검색 | `test_5_search` | **실패** (받아들인 차이) | **달라졌다** — "bread"를 검색하면 원본은 6건, 지금은 5건이다. Bagel이 빠졌다. 받아들임 | `test_5_search … FAIL` · 출력의 `- ['Bread', 'Bagel', '/breads/bagel/']` |
| 문의 | `test_6_contact` | 통과 | 아니다 | `test_6_contact … ok` |
| 외부 연동 API | `test_7_api` | 통과 | 아니다 | `test_7_api … ok` |
| 데이터 | `test_8_data` | 통과 | 아니다 | `test_8_data … ok` |

- **검색의 차이:** 그 밖의 검색어 7개와 빈 검색은 같다. Bagel은 원본이 번호가 같은 이미지 「Rye Bread」의 색인을 잘못 맞춰 나오던 결과다. 원인과 검토는 `notes/decisions.md` 1번에 있다. 상태는 「받아들임」이다(2026-12-10, 사람이 정했다). 기대값 `tests/expected/search.json`은 원본 출력 그대로 두었고, 그래서 이 테스트는 계속 실패로 나온다.
- **☰ 단추:** 테스트는 단추가 메뉴를 가리키는지까지 본다. 실제로 열리고 닫히는 것은 오늘 헤드리스 Edge로 봤다: 폭 400에서 열림 · 닫힘 · Locations로 이동, 폭 1280에서 단추 숨김 · 메뉴 보임, 브라우저 오류 0.

### 일부러 깨 보기 — 테스트가 버그를 잡는가

앱 코드에 버그를 하나씩 넣고 그 줄의 테스트를 돌린 뒤 `git restore`로 되돌렸다.

| keep.md의 줄 | 넣은 버그 | 파일 | 테스트 | 결과 |
|---|---|---|---|---|
| 메뉴 | 메뉴 순서를 이름순으로 | `bakerydemo/base/templatetags/navigation_tags.py` | `test_1_menu` | FAIL (잡음) |
| 메뉴 | ☰ 단추가 없는 메뉴를 가리킴 | `bakerydemo/templates/includes/header.html` | `test_1_menu` | FAIL (잡음) |
| 블로그 | 글 순서를 오래된 순으로 | `bakerydemo/blog/models.py` | `test_2_blog` | FAIL (잡음) |
| 블로그 | 태그로 거르지 않음 | `bakerydemo/blog/models.py` | `test_2_blog` | FAIL (잡음) |
| 빵 | 목록의 원산지 자리에 종류를 보임 | `bakerydemo/templates/breads/breads_index_page.html` | `test_3_breads` | FAIL (잡음) |
| 빵 | 상세의 종류 자리에 원산지를 보임 | `bakerydemo/templates/breads/bread_page.html` | `test_3_breads` | FAIL (잡음) |
| 매장 | 닫는 시각 조건을 뒤집음 | `bakerydemo/locations/models.py` | `test_4_locations` | FAIL (잡음) |
| 매장 | 여는 시각 정각을 닫힘으로 (`<=`를 `<`로) | `bakerydemo/locations/models.py` | `test_4_locations` | **PASS (못 잡음)** |
| 매장 | 쉬는 날 문구를 바꿈 | `bakerydemo/templates/locations/location_page.html` | `test_4_locations` | FAIL (잡음) |
| 검색 | 검색 결과에서 매장을 뺌 | `bakerydemo/search/views.py` | `test_5_search` | FAIL (잡음) — 다른 줄이 3 → 7 |
| 문의 | 감사 화면의 글을 뺌 | `bakerydemo/templates/base/form_page_landing.html` | `test_6_contact` | FAIL (잡음) |
| 외부 연동 API | 응답의 주소 값을 바꿈 | `bakerydemo/settings/base.py` | `test_7_api` | FAIL (잡음) |
| 데이터 | 적재 뒤 페이지 하나를 지움 | `bakerydemo/base/management/commands/load_initial_data.py` | `test_8_data` | FAIL (잡음) |

- **못 잡은 줄에 대한 제안:** 고정한 시각이 월 10:00 · 월 03:00 · 일 12:00뿐이라 경계가 없다. 여는 시각 정각(월 09:00)과 닫는 시각 정각(월 18:00), 그 1분 앞뒤를 더하면 잡힌다. 기대값을 원본 판에서 한 번 더 기록해야 하므로 사람이 정한다.
- 검색 테스트는 지금도 실패하는 상태라, 「잡음」은 다른 줄의 수가 늘었는지로 봤다.
- 되돌린 뒤 `git status --short`에 앱 파일은 없었다(남은 것은 `.claude/settings.json` · `CLAUDE.md` · `notes/` · `tests/`의 이번 작업뿐이다).

## 4. 데이터 — 실제 DB

원본 = 올리기 전 백업 `..\backup\bakerydemodb.legacy`, 지금 = `bakerydemodb`. 두 파일을 읽기 전용으로 열어 표의 행 수를 셌다.

| 항목 | 원본 | 지금 | 달라졌나 | 유저가 보는 결과가 달라졌나 |
|---|---|---|---|---|
| 페이지 | 31 | 31 | 아니다 | 아니다 |
| 공개된 페이지 | 30 | 30 | 아니다 | 아니다 |
| 이미지 | 37 | 37 | 아니다 | 아니다 |
| 태그 | 13 | 13 | 아니다 | 아니다 |
| 보낸 문의 | 1 (2019-02-15) | 1 (같은 행) | 아니다 | 아니다 |
| 관리자 계정 | 1 | 1 | 아니다 | 아니다 |
| 검색 기록 | 3건 (chocolate · london · circus) | 4건 (원본의 3건 + bread, 2026-12-10) | 1건 늘었다 | 아니다 — 관리자 화면의 검색 기록에만 보인다 |
| 이미지 변환본 | 15 | 29 | 달라졌다 | 아니다 — 화면을 그리며 다시 만드는 캐시다 |

- **검색 기록 3건은 올리는 동안 없어졌다가, 백업에서 다시 넣었다(2026-12-10).** 원본의 표 `wagtailsearch_query` · `wagtailsearch_querydailyhits`가 올리는 동안 없어졌고, 새 표 `wagtailsearchpromotions_query`에는 옮겨지지 않았다. `notes/gap.md`에는 이 데이터가 지워진다는 줄이 없었다.
  - 다시 넣은 것: chocolate(2019-02-11, 2회) · london(2019-02-15, 1회) · circus(2019-02-24, 1회). 날짜와 횟수는 원본과 같다.
  - 번호는 달라졌다. 원본에서는 1 · 2 · 3번이었고 지금은 2 · 3 · 4번이다. 1번 자리에 "bread"가 먼저 있었다.
  - 늘어난 1건 "bread"는 원본에 없던 기록이다. 오늘 새 판 서버에서 검색해 생긴 것이고 지우지 않았다.
  - 넣기 직전의 DB는 `..\backup\bakerydemodb.before-query-restore`에 있다.
  - 근거: 새 판으로 읽은 값 `[('bread', 1), ('chocolate', 2), ('london', 1), ('circus', 1)]` · `pragma integrity_check` → `ok` · 외래 키 문제 없음 · 넣은 뒤 페이지 31 · 이미지 37.
- 페이지 31 · 이미지 37의 모든 열 값이 같다는 것은 앞서 `tests\feature_snapshot.py db`로 양쪽을 덤프해 견줬다(문제 있는 표 0, 새 열 `latest_revision_id` · `description`만 더해짐).
- 실제 DB는 이번 요청보다 먼저 올라가 있었다. 올리기 전에 빼 둔 것은 없고, 위의 검색 기록만 올린 뒤에 백업에서 다시 넣었다.

## 5. 커밋

| 항목 | 결과 | 근거 |
|---|---|---|
| 지금 브랜치 · 마지막 커밋 | `upgrade-wagtail-8.1` · `4d9b318` (원격과 같음). 이 절을 고친 커밋이 그 뒤에 하나 더 붙는다 | `git log --oneline -1` · `git status -sb` → `## upgrade-wagtail-8.1...origin/upgrade-wagtail-8.1` |
| 테스트와 기대값을 고정한 커밋 | `cece39b` (테스트 3개 · 기대값 8개 · `tests/__init__.py`, 추적되는 `tests/` 파일 12개) | `git ls-files tests` |
| 고정한 뒤 테스트와 기대값이 바뀌었나 | 아니다 | `git diff --stat cece39b HEAD -- tests` → 출력 없음 |
| 원본에서 바뀐 파일 (커밋된 것) | 63개 | `git diff --name-only legacy-start HEAD` |
| 커밋되지 않은 것 | 없다 (이 절을 고치기 직전 기준) | `git status --short` → 출력 없음 |
| 셋업 파일이 추적되는가 | 0개 | `git ls-files`에서 `.venv` · `.tools` · `bakerydemodb` · `.env` · `settings.local.json` · `__pycache__`를 찾은 결과 |
| git이 무시하는 것 | `.venv312` · `bakerydemodb` · `.claude/settings.local.json` | `git check-ignore -v` → `.gitignore:23`, `:15`, `:26` |

- 테스트와 기대값은 `cece39b`에 커밋되어 있다. 그 뒤로 바뀌면 `git diff cece39b -- tests`에 보인다. 태그는 달지 않았다.
- 실제 DB `bakerydemodb`는 git이 무시하므로 커밋에 들어가지 않는다. 검색 기록을 다시 넣은 것도 커밋에는 보이지 않는다.

## 확인하지 못한 줄 — 직접 볼 방법

| 무엇 | 직접 볼 방법 |
|---|---|
| ☰ 단추를 사람 눈으로 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` 뒤 http://127.0.0.1:8040/ 에서 창을 좁혀 단추를 누른다 |
| 지도(구글 지도) | http://127.0.0.1:8040/locations/reykjavik/ 에서 지도가 뜨는지 본다 |
| 원본 판에서 테스트 8개 | `..\backup\legacy-src`에 `tests\`를 복사하고 `..\..\bakerydemo\.venv\Scripts\python.exe manage.py test tests.test_features` |
| 배포 (Docker · Elasticsearch · S3) | Docker가 있는 곳에서 `docker build .`, Elasticsearch 8이 있는 곳에서 `manage.py update_index` |
| 권한 규칙이 실제로 걸리는가 | `bakerydemo` 폴더에서 Claude를 새로 켜고 `/permissions`를 본다 |

## 사람이 판단할 것

1. 검색 "bread"에서 Bagel이 빠지는 차이는 받아들였다(`notes/decisions.md` 1번). 남은 것은 같은 원인으로 빠지는 "breads"의 Arepa와 "baking soda"의 Bammy도 같이 받아들인 것으로 볼지다.
2. 검색 기록 3건은 백업에서 다시 넣었다(「4. 데이터」). 남은 것은 원본에 없던 "bread" 1건을 지워 원본과 똑같이 맞출지다.
3. 매장 테스트에 경계 시각을 더할지 (기대값을 원본 판에서 한 번 더 기록해야 한다).
