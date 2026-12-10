# 계획 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 한 번에 올린다

- `legacy-start`(2022 원본)에서 출발한다고 보고 쓴 계획이다. 괄호 안 번호는 `notes/gap.md`의 번호다.
- 이 계획대로의 작업은 이미 `upgrade-wagtail-8.1` 브랜치에 들어가 있다. 버전 숫자는 실제로 설치된 값이다.

## 0. 시작 전에 잡아 둘 것

- **기준 스냅숏:** 원본 판(`.venv`)에서 `tests\feature_snapshot.py capture`로 화면 · 검색 · 문의 · API 응답을 잡는다. 코드를 한 줄이라도 고치면 원본 판이 뜨지 않으므로 반드시 먼저 한다.
- **DB 백업:** 작업본 `bakerydemodb`를 `..\backup\`에 복사한다.

## 1. 설치할 것

| 무엇 | 어디에 | 근거 |
|---|---|---|
| Python 3.12.16 가상환경 `.venv312` | 키트의 Python으로 새로 만든다. `.venv`(3.10)는 그대로 둔다 | 1번 |
| Django 6.0.x, wagtail 8.1 | `.venv312` | 1번 |
| django-debug-toolbar 6.x | `.venv312` | 23번 |
| django-dotenv 1.4.1 | 그대로 | 변경 없음 |
| `wagtailfontawesome` | 설치하지 않는다 | 2번 |

설치는 `py -3.14 ..\setup\kituv.py pip install -p .venv312 -r requirements\base.txt`로 한다. Wagtail이 끌고 오는 패키지(django-modelsearch, django-taggit 6, django-modelcluster 6.5 등)는 따로 적지 않는다.

## 2. 고칠 파일 (순서대로)

| 순서 | 파일 | 무엇을 | 근거 |
|---|---|---|---|
| 1 | `requirements/base.txt` | 버전 범위를 목표 판으로, `wagtailfontawesome` 줄 삭제 | 1 · 2 · 23번 |
| 2 | `bakerydemo/settings/base.py` | `wagtail.core` → `wagtail`, `modeladmin` · `wagtailfontawesome` 앱 삭제, `USE_L10N` · 검색 `INDEX` 삭제 | 2 · 3 · 6 · 24번 |
| 3 | `bakerydemo/settings/dev.py` | `BASE_URL` → `WAGTAILADMIN_BASE_URL` | 18번 |
| 4 | 앱 코드 (`bakerydemo/urls.py`, `search/views.py`, `base/blocks.py`, 모델 4개, `base/templatetags/navigation_tags.py`, `base/management/commands/load_initial_data.py`) | `wagtail.core` · `edit_handlers` import를 새 경로로, 옛 패널 27곳을 `FieldPanel`로 | 3 · 5번 |
| 5 | `bakerydemo/search/views.py` | `Query`를 `search_promotions`에서 import | 7번 |
| 6 | 옛 마이그레이션 8개 파일 | `wagtail.core` import 경로만 고친다(36곳). 연산은 건드리지 않는다 | 4번 |
| 7 | `bakerydemo/base/wagtail_hooks.py` + 모델 2개(`base/models.py`, `breads/models.py`) | `modeladmin`을 스니펫 뷰셋 묶음으로 다시 쓰고, 겹치는 `@register_snippet` 5곳 삭제, 아이콘을 Wagtail 기본 아이콘으로 | 6 · 16번 |
| 8 | `bakerydemo/base/blocks.py` | 블록 아이콘 `fa-…` 3곳을 기본 아이콘으로 | 16번 |
| 9 | `bakerydemo/static/fontawesome/` (새로) + `bakerydemo/templates/includes/head.html` | Font Awesome CSS · 글꼴을 저장소로 옮기고, 템플릿 태그 대신 `<link>`로 부른다 | 12번 |
| 10 | `bakerydemo/locations/models.py` | 제목 패널을 `TitleFieldPanel`로 | 17번 |
| 11 | 새 마이그레이션 4개 (`makemigrations`가 만든다) | StreamField의 JSON 열 전환 등 | 13번 |
| 12 | `bakerydemo/base/fixtures/bakerydemo.json` | 검색 기록 모델 이름, 페이지 권한 필드, 페이지 `locale` | 15번 |
| 13 | `bakerydemo/settings/production.py` · `requirements/production.txt` · `Dockerfile` · `runtime.txt` · `readme.md` | `STORAGES`, Elasticsearch 8 백엔드, 배포용 패키지 버전, Python 3.12 | 8 · 9 · 10 · 11번 |

고치지 않는 것: `bakerydemo/api.py`, 문의 템플릿, 블로그 태그 정렬, 매장 영업 상태 코드(19~22번)는 위험 목록에 있지만 고칠 곳이 아니라 **확인할 곳**이다. jQuery · Bootstrap도 그대로 둔다.

## 3. 확인 (단계마다)

1. **4~10번 뒤:** `.\.venv312\Scripts\python.exe -Wa manage.py check` → 문제 없음, 사용 중단 경고 없음.
2. **11번 뒤:** DB 사본에 `migrate` → `update_index` → `rebuild_references_index`. 이어서 `makemigrations --check --dry-run` → 변경 없음.
3. **스냅숏 비교:** 사본으로 `capture` 후 기준과 `compare`. 구역별 기대는 화면 · 태그 · 매장 · 문의 · API 모두 `다른 곳 0`.
4. **12번 뒤:** 빈 DB에 `migrate` + `load_initial_data`(미디어 폴더는 따로 돌린다) 후 다시 비교.
5. **13번 뒤:** 배포용 패키지를 시험용 가상환경에 설치해 production 설정으로 `check`.
6. **마지막:** 작업본 DB를 마이그레이션하고, 올리기 전 DB 덤프와 행 단위로 비교. 브라우저에서 ☰ 단추를 눌러 본다.

## 4. 멈추고 물을 지점

- **검색 차이(14번):** 비교에서 "bread"의 Bagel이 빠진다. 원본의 오류로 보이지만 받아들일지는 사람이 정한다.
- **작업본 DB 마이그레이션:** 사본에서 모두 통과한 뒤, 실행 전에 묻는다.
- **커밋 · push:** 요청받았을 때만 한다.

## 5. 이 계획의 한계

- **한 번에 올리는 것의 위험:** Wagtail 문서는 한 판씩 올리며 사용 중단 경고를 풀라고 권한다. 한 번에 뛰면 중간 판의 경고를 볼 수 없어, 릴리스 노트 대조와 스냅숏 비교에 기대게 된다.
- **확인할 수 없는 것:** Docker 빌드, uwsgi, 실제 Elasticsearch · S3 · GCS 연결(8~11번)은 이 PC에서 끝까지 볼 수 없다.
- **하네스의 구멍:** `harness/CONTRACT.md`대로 기준 파일과 `.venv`는 아직 규칙으로 보호되지 않는다. 계획을 실행하기 전에 그쪽을 먼저 막을지 정하는 편이 좋다.
