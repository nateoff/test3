# 격차 분석 — bakerydemo 2022 원본 → Wagtail 8.1 · Django 6 · Python 3.12

- 파일:줄은 2022년 원본인 `legacy-start` 태그 기준이다(`git show legacy-start:<파일>`로 본다).
- 「확인」 열은 실제로 올려 보며 확인한 정도다.

## 올리기를 막는 것 (그대로는 설치되지 않거나 뜨지 않는다)

| # | 무엇이 | 근거 (legacy-start) | 왜 막히나 | 확인 |
|---|---|---|---|---|
| 1 | 버전 고정 | `requirements/base.txt:1`, `:3` · `runtime.txt:1` | Django `<4.1`, wagtail `<2.17`, Python 3.10.2로 묶여 있다. Wagtail 8.1은 Django 5.2 이상 · Python 3.11 이상만 받는다 | 실제 확인 |
| 2 | `wagtailfontawesome` 패키지 | `requirements/base.txt:4` · `bakerydemo/settings/base.py:65` · 패키지의 `wagtail_hooks.py:2`, `:11` | 패키지가 `pkg_resources`와 `wagtail.core`를 import한다. 유지 보수가 끝난 패키지라 새 판에서 뜨지 않는다 | 실제 확인 |
| 3 | `wagtail.core` 모듈 | `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `bakerydemo/search/views.py:5` · `bakerydemo/base/blocks.py:3` · `bakerydemo/base/models.py:16-17` · `bakerydemo/blog/models.py:14-15` · `bakerydemo/breads/models.py:10-11` · `bakerydemo/locations/models.py:9`, `:11` · `bakerydemo/base/templatetags/navigation_tags.py:3` · `bakerydemo/base/management/commands/load_initial_data.py:8` | Wagtail 5.0에서 없어졌다(`wagtail.models` · `wagtail.fields` · `wagtail.blocks`로 옮김) | 실제 확인 |
| 4 | 옛 마이그레이션의 `wagtail.core` | 앱 4개의 마이그레이션 8개 파일, 36곳 (예: `bakerydemo/base/migrations/0001_initial.py` 9곳) | 마이그레이션을 읽는 순간 import 오류가 난다. `migrate`와 `check`가 모두 막힌다 | 실제 확인 |
| 5 | `edit_handlers`와 옛 패널 | `bakerydemo/base/models.py:8`, `:19` · `bakerydemo/blog/models.py:13`, `:16`, `:18` · `bakerydemo/breads/models.py:7`, `:14` · `bakerydemo/locations/models.py:10`, `:13` · 쓰는 곳 27곳 (예: `bakerydemo/base/models.py:129`, `bakerydemo/blog/models.py:38`) | 모듈은 `wagtail.admin.panels`로 옮겨졌고, `StreamFieldPanel` · `ImageChooserPanel` · `PageChooserPanel` · `SnippetChooserPanel`은 5.0에서 없어졌다 | 실제 확인 |
| 6 | `wagtail.contrib.modeladmin` | `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2`, `:71-72` | Wagtail 6.0에서 없어졌다. 관리자 메뉴 묶음 2개를 스니펫 뷰셋으로 다시 써야 한다 | 실제 확인 |
| 7 | 검색 기록 모델의 자리 | `bakerydemo/search/views.py:6` | `wagtail.search.models.Query`가 `wagtail.contrib.search_promotions.models`로 옮겨졌다. 검색 화면이 import에서 죽는다 | 실제 확인 |
| 8 | 배포 설정의 저장소 설정 | `bakerydemo/settings/production.py:92`, `:101`, `:110` | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 Django 5.1에서 없어졌다(`STORAGES`로) | check까지만 확인 |
| 9 | 배포 설정의 Elasticsearch | `bakerydemo/settings/production.py:51`, `:54`, `:58`, `:62` · `requirements/production.txt:2` | `elasticsearch5` 백엔드는 Wagtail 6.0에서 없어졌고, `RequestsHttpConnection` · `use_ssl`은 클라이언트 8에 없다 | check까지만 확인 |
| 10 | 배포용 패키지 고정 | `requirements/production.txt:4-15` | 2019년 버전 고정(`django-storages<1.9`, `whitenoise<5.1`, `boto3==1.9.189` 등)이라 Django 6 · Python 3.12와 함께 설치되지 않는다. 루트 `requirements.txt`가 이 파일을 가리킨다 | 설치까지만 확인 |
| 11 | Docker 이미지 | `Dockerfile:1`, `:33` | Python 3.9 이미지와 `python3.9 -m venv` | 빌드는 못 해 봄 |

## 올리면 깨질 수 있는 기능

| # | 기능 | 근거 (legacy-start) | 무엇이 위험한가 | 확인 |
|---|---|---|---|---|
| 12 | 화면의 아이콘 (바닥글 · 경로 표시의 Home) | `bakerydemo/templates/includes/head.html:30-31` | Font Awesome CSS를 2번 패키지의 템플릿 태그로 불러온다. 패키지를 빼면 템플릿 오류가 나거나 아이콘이 사라진다 | 실제 확인 |
| 13 | 본문 데이터 (모든 화면의 본문) | `bakerydemo/base/models.py:124`, `:174`, `:306`, `:350` · `bakerydemo/blog/models.py:70` · `bakerydemo/breads/models.py:101` · `bakerydemo/locations/models.py:142` | StreamField 저장 방식이 글자 열에서 JSON 열로 바뀐다. 새 마이그레이션 4개가 필요하고 기존 본문이 그대로 읽히는지 봐야 한다 | 값 동일 확인 |
| 14 | 검색 결과 | `bakerydemo/search/views.py:27-37` · `bakerydemo/settings/base.py:182` | 검색 엔진이 `django-modelsearch`로 바뀌어 색인을 다시 만들어야 한다. 결과가 달라질 수 있다 | 검색어 8개 중 "bread" 1개가 달라짐 |
| 15 | 예제 데이터 적재 | `bakerydemo/base/fixtures/bakerydemo.json:1142`, `:1163` 외 | fixture에 없어진 모델(`wagtailsearch.query`)과 필드(`permission_type`)가 있고, 페이지 31개에 `locale`이 없다. 새 판에서 `load_initial_data`가 실패한다 | 실제 확인 |
| 16 | 관리자 메뉴와 아이콘 | `bakerydemo/base/wagtail_hooks.py:43`, `:51`, `:64` · `bakerydemo/base/blocks.py:48`, `:59`, `:66` | `fa-…` 아이콘 이름은 새 판에 없다. `bakerydemo/base/models.py:26`, `:85` · `bakerydemo/breads/models.py:19`, `:40`, `:62`의 `@register_snippet`은 뷰셋 등록과 겹친다 | 실제 확인 |
| 17 | 관리자에서 제목 → 주소 자동 입력 | `bakerydemo/locations/models.py:167` | 5.0부터 `FieldPanel('title')`은 slug를 채우지 않는다(`TitleFieldPanel`이 필요) | 코드로만 확인 |
| 18 | 알림 메일의 주소 | `bakerydemo/settings/dev.py:8` · `bakerydemo/settings/production.py:34` | `BASE_URL`은 더 읽히지 않는다(`WAGTAILADMIN_BASE_URL`로) | check 경고 없음 확인 |
| 19 | 외부 연동 API | `bakerydemo/api.py` 전체 (`PagesAPIViewSet` 등 14줄) | 7년치 판을 건너뛰므로 응답 항목이 늘거나 바뀔 수 있다. v2는 8.2부터 사용 중단 경고, 9.0에서 별도 패키지로 빠진다 | 8.1에서는 응답 동일 |
| 20 | 문의 폼 | `bakerydemo/templates/base/form_page.html:38-48` | Django 5에서 폼 기본 렌더링이 바뀌었다. 이 템플릿은 필드를 직접 그려서 영향이 작다 | 화면 동일 확인 |
| 21 | 블로그 태그 정렬 | `bakerydemo/blog/models.py:218` | `sorted(set(tags))`가 taggit의 Tag 비교에 기댄다. taggit 2.1 → 6.1로 뛴다 | 화면 동일 확인 |
| 22 | 매장 영업 상태 | `bakerydemo/locations/models.py:186` | 서버의 현재 시각(시간대 없음)에 기댄다. 판과 무관하지만 테스트가 시각에 따라 흔들린다 | 시각 고정해 동일 확인 |
| 23 | 디버그 도구 | `requirements/base.txt:5` · `bakerydemo/settings/base.py:66`, `:78` · `bakerydemo/urls.py:5`, `:24` | `django-debug-toolbar<4`는 Django 6을 받지 않는다. 3.x에서 6.x로 올려야 한다 | 실제 확인 |
| 24 | 없어진 설정 | `bakerydemo/settings/base.py:152`, `:182` | `USE_L10N`은 Django 5에서, 검색 백엔드의 `INDEX`는 Wagtail 8.0에서 없어졌다. 남겨 두면 무시된다 | 실제 확인 |

## 알아 둘 점

- **테스트가 없다:** 원본 저장소에 테스트가 0개라서, 올리기 전에 지금 동작을 잡아 두지 않으면 깨졌는지 알 방법이 없다.
- **14번의 차이:** 원본은 "bread" 검색에 Bagel이 나오는데, 번호가 같은(39번) 이미지 「Rye Bread」의 색인을 잘못 맞춘 결과다. 새 판에서는 나오지 않는다. 같은 이유로 "breads"의 Arepa, "baking soda"의 Bammy도 빠진다.
- **프런트엔드는 막지 않는다:** jQuery 1.12 · Bootstrap 3.3(`bakerydemo/templates/base.html`의 스크립트 2줄)은 목표 판과 무관해서 그대로 둬도 된다.
- **확인 못 한 것:** 8 · 9 · 10 · 11번은 실제 Elasticsearch · S3 · Docker 환경이 없어 설정이 읽히는 것까지만 봤다.
