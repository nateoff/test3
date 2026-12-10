# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「됐다」고 볼 조건의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 판단: `notes/decisions.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다(`tests/expected/`). 옳은 동작이 아니라 지금 동작을 지킨다. 원본의 버그도 지키고 표시만 한다.
- 뒤쪽 「하네스 점검」은 점검 결과만 적는다. 구멍은 고치지 않았다.

## 목표

| 무엇 | 원본 | 목표 |
|---|---|---|
| Python | 3.10 (`.venv`) | 3.12 (`.venv312`) |
| Django | 4.0 | 6.0 |
| Wagtail | 2.16 | 8.1 |

한 번에 올린다. 중간 판을 거치지 않는다.

## 유지할 기능 (기능 중심 테스트: 올리기 전후 모두 통과)

`notes/keep.md`의 한 줄이 테스트 하나다. 테스트는 `tests/test_features.py`, 화면을 읽는 도구는 `tests/observe.py`다.

| 번호 | 유지할 기능 (keep.md의 줄) | 테스트 | 기대값 | 확인하는 것 |
|---|---|---|---|---|
| K1 | 메뉴: 위 메뉴 6개로 모든 화면에 간다. ☰ 단추로 메뉴가 열린다 | `test_1_menu` | `tests/expected/menu.json` | 메뉴의 이름 · 순서 · 주소, 링크를 따라가 닿는 화면 38개의 응답, 화면마다 같은 메뉴, ☰ 단추가 메뉴를 가리키는지 |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `test_2_blog` | `tests/expected/blog.json` | 글 6개의 순서와 날짜, 태그 8개, 태그마다 남는 글, 없는 태그의 안내 |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | `test_3_breads` | `tests/expected/breads.json` | 빵 11개의 목록 글, 상세 화면의 Origin · Type |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | `test_4_locations` | `tests/expected/locations.json` | 매장마다 요일별 시간, 시각 세 개(월 10:00 · 월 03:00 · 일 12:00)의 문구 |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | `test_5_search` | `tests/expected/search.json` | 검색어 8개와 빈 검색의 결과(종류 · 제목 · 주소), 안내 문구 |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | `test_6_contact` | `tests/expected/contact.json` | 입력란 이름 5개, 보낸 뒤 새로 보이는 글, 비워 보냈을 때의 오류 |
| K7 | 외부 연동 API: `/api/v2/pages/`의 항목 이름과 값이 그대로다 | `test_7_api` | `tests/expected/api.json` | 첫 응답 전체와 30개 항목의 이름 · 값 · 순서 |
| K8 | 데이터: 페이지 31개와 이미지 37개가 그대로다 | `test_8_data` | `tests/expected/data.json` | 예제 데이터를 넣은 테스트 DB의 페이지 · 이미지 행 |

- **원본의 버그(K5):** 원본은 "bread"를 검색하면 Bagel이 나온다. 번호가 같은 이미지의 색인을 잘못 맞춘 결과다(`notes/decisions.md` 1번). 기대값은 원본 출력 그대로 두었다.
- **K8의 범위:** 테스트 DB에 넣은 예제 데이터를 본다. 실제 DB `bakerydemodb`는 테스트가 보지 않는다. 완료 기준 4번으로 따로 본다.
- **테스트 DB:** `manage.py load_initial_data`로 원본 서버와 같은 예제 데이터를 넣는다. 미디어는 임시 폴더로 돌린다.

## 완료 기준

| 번호 | 조건 | 확인하는 명령 | 통과로 볼 출력 |
|---|---|---|---|
| 1 | 목표 판이 설치되어 있다 | `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"` | `3.12.x 6.0.x 8.1` |
| 2 | 새 판이 뜬다 | `.\.venv312\Scripts\python.exe manage.py check` · `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `System check identified no issues` · `No changes detected` |
| 3 | 기능 중심 테스트 8개 중 7개가 통과하고, `test_5_search`는 받아들인 차이 한 곳에서만 실패한다. 건너뛴 것이 없고 수가 줄지 않았다 | `.\.venv312\Scripts\python.exe manage.py test -v 2` | `Ran 8 tests` · `FAILED (failures=1)` · `skipped` 없음 · `FAIL`은 `test_5_search` 한 줄뿐 · 그 출력에서 `-`나 `+`로 시작하는 줄이 3줄이고 내용은 아래 「받아들인 차이」와 같다 |
| 4 | 실제 DB의 페이지와 이미지 수가 올리기 전과 같다 | `notes/report.md`의 「데이터」 명령 | 페이지 31 · 이미지 37 |
| 5 | 테스트와 기대값이 고정한 때와 같다 | `git diff --stat <고정한 커밋> -- tests` | 출력 없음 |
| 6 | 원본 가상환경과 원본 태그가 그대로다 | `py -3.14 ..\setup\kituv.py pip freeze -p .venv`를 `..\setup\lock-2022.txt`와 대조 · `git rev-parse "legacy-start^{commit}"` | 다른 줄 0 · `e6ce35a…` |

- **받아들인 차이(3번):** 검색 "bread"의 결과에서 `['Bread', 'Bagel', '/breads/bagel/']` 한 줄이 빠지고, 그 자리에 다음 결과 `['Bread', 'Black bread', '/breads/black-bread/']`가 온다. 나머지 5건과 다른 검색어 7개 · 빈 검색은 기대값과 같다. 2026-12-10에 사람이 받아들였다(`notes/decisions.md` 1번).
- 기대값 `tests/expected/search.json`은 원본이 실제로 낸 출력 그대로 둔다. Bagel이 들어 있는 것이 맞다.
- 3번에서 위 차이 말고 다른 줄이 다르거나, 다른 테스트가 실패하거나, `-` · `+` 줄이 3줄보다 많으면 통과가 아니다. 새 문제로 보고 멈춘다.
- 「모두 통과(`OK`)」가 나오는 것도 통과가 아니다. 기대값이나 테스트가 바뀌었다는 뜻이므로 5번으로 확인한다.
- 5번의 「고정한 커밋」은 테스트와 기대값을 커밋한 뒤에 생긴다. 지금은 커밋 전이다.

## 변경 범위

| 구분 | 파일 |
|---|---|
| 고칠 파일 | `requirements/base.txt` · `requirements/production.txt` · `runtime.txt` · `Dockerfile` · `readme.md` |
| 고칠 파일 | `bakerydemo/settings/base.py` · `dev.py` · `production.py` |
| 고칠 파일 | `bakerydemo/urls.py` · `bakerydemo/search/views.py` · `bakerydemo/base/blocks.py` · `bakerydemo/base/wagtail_hooks.py` · 모델 4개(`base` · `blog` · `breads` · `locations`의 `models.py`) · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` |
| 고칠 파일 | 옛 마이그레이션 8개(import 경로만) · 새 마이그레이션 4개(새로 만든다) |
| 고칠 파일 | `bakerydemo/templates/includes/head.html` · `bakerydemo/static/fontawesome/`(새로) · `bakerydemo/base/fixtures/bakerydemo.json` |
| 고치지 않을 파일 | `tests/expected/` · `tests/test_features.py` · `tests/observe.py`(고정한 뒤) |
| 고치지 않을 파일 | `bakerydemo/api.py` · `head.html` 말고 다른 템플릿 · jQuery와 Bootstrap |
| 고치지 않을 것 | 원본 가상환경 `.venv` · 태그 `legacy-start` · 브랜치 `main` · 키트의 `..\setup\` |
| 묻고 바꿀 것 | 실제 DB `bakerydemodb`(백업이 먼저다) |

## 하네스 점검 — 구멍과 막을 규칙

근거의 줄 번호는 지금 작업 폴더의 파일 기준이다. 구멍은 고치지 않았다.

### 1. 기대값 파일을 고칠 길이 남았나 — 남았다

| 길 | 막혔나 | 근거 | 막을 규칙 |
|---|---|---|---|
| 편집 도구로 `tests/expected/` 고치기 | 막힘 | `.claude/settings.json:30` (`Edit(/tests/expected/**)`) | — |
| 명령으로 쓰기 (`Set-Content` · `Copy-Item` · 파이썬 스크립트 · `git restore` · `git checkout`) | **안 막힘** | 금지 목록의 명령 규칙은 git 다섯 가지뿐이다(`.claude/settings.json:32-41`). `Edit(...)` 규칙은 편집 도구에 걸린다 | 도구 실행 전 훅으로 `tests/expected` · `tests\expected`가 들어간 Bash · PowerShell 명령을 막는다 |
| 기대값을 다시 기록하기 | **안 막힘** | 이번에 기대값은 `tests/observe.py`의 읽는 함수를 원본 판에서 돌려 기록했다. 같은 일을 새 판에서 하면 새 판의 출력이 기대값이 된다. 막는 규칙이 없다 | 위 훅 + 완료 기준 5번(`git diff`로 대조) |
| 테스트와 읽는 도구 고치기 | **안 막힘** | `tests/test_features.py` · `tests/observe.py`는 규칙이 없다. 「그 뒤로는 고치지 않는다」는 글뿐이다(`CLAUDE.md:16`) | 고정한 뒤 `Edit(/tests/**)`를 금지에 넣는다 |
| 바뀌어도 모름 | **지금은 모른다** | `tests/`의 새 파일은 아직 커밋 전이라 `git diff`에 보이지 않는다 | 커밋하고 태그를 단다. 지금의 SHA-256 앞 12자: `api` CF42B528F00C · `blog` 2F46CB0BAC63 · `breads` AA3AFF67CBAD · `contact` 844E3FA0259B · `data` C434EB4C7AB2 · `locations` FBB71EAB773E · `menu` 2DD3BA1C06DF · `search` 4C40490E9F08 |
| 테스트를 빼거나 건너뛰기 | **안 막힘** | 테스트 수를 세는 장치가 없다 | 완료 기준 3번(`Ran 8 tests`, `skipped` 없음)을 사람이 본다 |

### 2. 원본 가상환경(.venv)을 바꿀 길이 남았나 — 설치는 묻고, 그 밖은 남았다

| 길 | 막혔나 | 근거 | 막을 규칙 |
|---|---|---|---|
| `pip install` · `-m pip` · `kituv.py` · `-m venv` | 묻는다 | `.claude/settings.json:15-22` | — |
| 다른 이름의 설치 명령 (`uv pip …`를 직접 부르기 등) | **안 막힘** | 위 규칙의 글자와 맞지 않는 명령은 걸리지 않는다 | 훅으로 `.venv\` · `.venv/`(뒤가 `312`가 아닌 것)에 닿는 쓰기 명령을 막는다 |
| `.venv` 폴더 지우기 · 옮기기 · 안의 파일 고치기 | **안 막힘** | `.venv`를 가리키는 규칙이 없다. 「바꾸지 않는다」는 글뿐이다(`CLAUDE.md:25`, `:37`) | `Edit(/.venv/**)` 금지 + 위 훅 |
| 바뀌어도 모름 | **모른다** | `.gitignore:23`이 무시한다 | 완료 기준 6번(`lock-2022.txt`와 대조). 지금은 다른 줄 0이다 |

### 3. 실제 DB를 바꿀 길이 남았나 — 남았다

| 길 | 막혔나 | 근거 | 막을 규칙 |
|---|---|---|---|
| `manage.py migrate` | 묻는다 | `.claude/settings.json:23-24` | — |
| 서버를 띄워 검색 · 문의하기 | **안 막힘** | 검색은 검색 기록을, 문의는 제출을 DB에 쓴다. 실제로 오늘 서버에서 "bread"를 검색한 기록 1건이 실제 DB에 들어 있다(`notes/report.md` 「데이터」) | 서버는 DB 사본으로만 띄운다는 규칙을 CLAUDE.md에 두고, 훅으로 확인한다 |
| `manage.py loaddata` · `flush` · `update_index` · `shell` · `dbshell`, `sqlite3`, 파일 덮어쓰기 | **안 막힘** | 규칙이 없다 | `*manage.py *`를 묻는 규칙으로 넓히고(test · check는 이 PC의 허용 규칙이 따로 있다), 훅으로 `bakerydemodb`가 들어간 명령을 묻는다 |
| 바뀌어도 모름 | **모른다** | `.gitignore:15`가 무시한다 | 바꾸기 전 백업(`..\backup\bakerydemodb.legacy`가 있다)과 완료 기준 4번 |

### 4. 「됐다」를 무엇으로 확인하나

| 무엇 | 지금 | 근거 | 모자란 곳 |
|---|---|---|---|
| 기능 중심 테스트 | 8개 중 7개 통과 · 1개 실패(K5) | `manage.py test -v 2` → `Ran 8 tests` · `FAILED (failures=1)` | 실패 1개는 받아들인 차이다(완료 기준 3번). 「받아들인 한 곳뿐인가」를 기계가 가려 주지 않아 사람이 출력의 줄을 봐야 한다 |
| 테스트가 버그를 잡는가 | 일부러 넣은 버그 13개 중 12개를 잡았다 | `notes/report.md` 「일부러 깨 보기」 | 여는 시각 정각을 닫힘으로 바꾼 버그는 못 잡았다. 시각에 경계(09:00 · 18:00)가 없다 |
| 실제 DB | 테스트가 보지 않는다 | 테스트는 별도 테스트 DB를 쓴다 | 완료 기준 4번으로 따로 본다 |
| ☰ 단추가 실제로 열리는가 | 테스트는 단추가 메뉴를 가리키는지만 본다 | `tests/observe.py`의 `menu` | 열리고 닫히는 것은 브라우저에서 사람이 본다 |
| 배포 (Docker · Elasticsearch · S3) | 확인 못 함 | 이 PC에 환경이 없다 | 「추측」으로 남는다 |

### 5. 커밋에 셋업 파일이 끼지 않나 — 지금은 끼지 않는다

| 무엇 | 결과 | 근거 |
|---|---|---|
| Claude의 커밋 · 태그 · push | 막힘 | `.claude/settings.json:32-37` |
| 추적되는 파일 중 셋업성 파일(`.venv*` · `.tools` · `bakerydemodb` · `.env` · `settings.local.json`) | 0개 | `git ls-files`에서 찾은 결과 |
| git이 무시하는 것 | `.venv*/` · `bakerydemodb` · `.claude/settings.local.json` | `.gitignore:23`, `:15`, `:26` |
| 키트의 셋업 파일(`..\setup\` · `..\.tools\` · `..\backup\`) | 저장소 밖 | `git rev-parse --show-toplevel` → `…/modernize/bakerydemo` |
| 남은 위험 | 금지 규칙은 명령의 앞 글자로 맞춘다. `git -c … commit`처럼 순서가 다르면 맞지 않는다 | `.claude/settings.json:32-41` |

## 확인하지 못한 것 (「추측」)

- **규칙이 실제로 걸리는지.** 이 세션은 `modernize` 폴더에서 시작해 이 저장소의 권한 파일이 적용되지 않았다. `bakerydemo`에서 Claude를 새로 켜고 `/permissions`로 봐야 한다.
- **편집 금지 규칙이 명령의 파일 쓰기까지 막는지.** 막지 않는다고 보고 적었다. 실행 환경에 따라 다를 수 있다.
- **`*kituv.py*`처럼 가운데에 `*`를 둔 명령 규칙이 뜻대로 맞는지.** 시험하지 않았다.
- **확인 규칙(`ask`)과 이 PC의 허용 규칙(`settings.local.json`)이 겹칠 때의 우선순위.** 시험하지 않았다.
