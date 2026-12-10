# 결정 기록

## 1. 검색 "bread"에서 Bagel이 빠지는 차이를 받아들일 것인가

- 상태: **미정** (사람이 정한다). 아무것도 고치지 않았다.
- 관련: `notes/keep.md`의 「검색」, `notes/problems.md` 14번, `CLAUDE.md:26`.

### 무엇이 다른가

스냅숏 비교(`tests\feature_snapshot.py compare`)에서 검색 구역만 `다른 곳 2`가 나온다. 둘 다 검색어 "bread"의 결과 목록과 화면 글이다.

| 검색어 | 원본 판 (Wagtail 2.16.3) | 새 판 (Wagtail 8.1) | 빠진 것 |
|---|---|---|---|
| bread | 6건 | 5건 | Bagel |
| breads | 4건 | 3건 | Arepa |
| baking soda | 4건 | 3건 | Bammy |

스냅숏이 잡는 검색어 8개 중에는 "bread"만 걸린다. 아래 두 줄은 원인을 찾으며 따로 돌려 본 것이다.

### 원인

원본 판의 검색 백엔드가 **색인 항목이 어느 모델의 것인지 가리지 않고 번호만으로** 페이지를 찾는다. 그래서 이미지의 색인 항목이 번호가 같은 페이지의 것으로 잘못 맞는다.

1. 검색어에 맞는 색인 항목을 **모든 모델에서** 찾는다(이미지 포함).
2. 그 항목들의 `object_id`(번호)만 모은다.
3. 찾으려는 모델(빵 페이지)에서 그 번호를 가진 것을 고른다.

"bread"를 검색하면 이미지 39번 「Rye Bread」가 맞고, 번호 39가 빵 페이지 39번 Bagel과 같아서 Bagel이 결과에 들어간다. Bagel 페이지 자체에는 "bread"라는 말이 없다.

새 판은 2번에서 모델 종류를 함께 거르므로 이 일이 생기지 않는다.

### 근거

**코드 — 원본 판** (`.venv\lib\site-packages\wagtail\search\backends\database\sqlite\sqlite.py`)

| 줄 | 내용 | 뜻 |
|---|---|---|
| 457 | `objs = SQLiteFTSIndexEntry.objects.filter(expr).select_related('index_entry')` | 색인 전체에서 찾는다. 모델 종류(`content_type`) 조건이 없다 |
| 471 | `obj_ids = [obj.index_entry.object_id for obj in objs]` | 번호만 모은다 |
| 476 | `queryset = self.queryset.filter(id__in=obj_ids)` | 그 번호로 대상 모델을 거른다 |

**코드 — 새 판** (`.venv312\Lib\site-packages\modelsearch\backends\database\sqlite\sqlite.py`)

| 줄 | 내용 | 뜻 |
|---|---|---|
| 526 | `index_entry__content_type__in=get_descendants_content_types_pks(` | 대상 모델과 그 하위 모델의 색인 항목만 본다 |
| 533 | `obj_ids = index_query.values_list("index_entry__object_id", flat=True)` | 거른 뒤에 번호를 모은다 |

**데이터 — 올리기 전 DB** (`..\backup\bakerydemodb.legacy`의 색인 표 `wagtailsearch_indexentry`)

검색어에 맞는 색인 항목 가운데, 이미지의 것인데 같은 번호의 페이지가 있는 항목은 검색어마다 하나씩이다.

| 검색어 | 색인 항목 | 항목의 모델 | 번호 | 항목의 제목 | 같은 번호의 페이지 |
|---|---|---|---|---|---|
| bread | 29 | `wagtailimages.image` | 39 | Rye Bread | Bagel (`breads.breadpage`) |
| breads | 28 | `wagtailimages.image` | 37 | Misc Breads | Arepa (`breads.breadpage`) |
| baking soda | 32 | `wagtailimages.image` | 42 | Baking Soda | Bammy (`breads.breadpage`) |

- "bread"에 맞는 색인 항목은 9개다: 이미지 4개(24 · 25 · 26 · 39번), 블로그 글 4개, 빵 페이지 1개(Black bread). 이미지 24 · 25 · 26번은 같은 번호의 페이지가 없어서 결과에 나타나지 않고, 39번만 Bagel로 나타난다.
- Bagel 페이지의 제목 · 소개 · 검색 설명 · 본문에서 "bread"가 들어간 낱말을 찾으면 하나도 없다.
- 빠지는 세 건은 위 표의 세 건과 정확히 일치한다. 그 밖의 결과는 두 판이 같다.

**화면 코드** — `bakerydemo/search/views.py:27-37`(`legacy-start`)은 블로그 · 빵 · 매장 모델마다 `.search()`를 부르고 번호를 합친다. 이 코드는 두 판에서 같고, 차이는 `.search()` 안쪽(위 백엔드)에서 생긴다.

### 근본 원인 — 실제로 돌려 확인한 것 (2026-12-10)

근본 원인은 **원본 판의 SQLite 검색 백엔드가 색인을 찾을 때 모델 종류를 거르지 않는 결함**이다. bakerydemo의 코드 문제가 아니다.

원인의 사슬:

1. 페이지 · 이미지 · 문서의 색인 항목이 모두 `wagtailsearch_indexentry` 한 표에 들어가고, 항목은 (모델 종류, 번호)로 구분된다.
2. 원본 판은 "bread"에 맞는 색인 항목을 모델 종류 조건 없이 전부 찾아 번호만 모은다.
3. 그 번호를 빵 페이지에 대조한다. 모은 번호에 이미지의 39가 있고 빵 페이지에도 39번(Bagel)이 있어 결과에 들어간다.
4. 새 판은 빵 페이지의 색인 항목만 보므로 이미지 39번은 처음부터 빠진다.

**두 판이 실제로 보낸 SQL** — DB 사본에서 `BreadPage.objects.live().search("bread")`를 돌려 잡았다.

원본 판(2.16.3): 색인 조회에 모델 종류 조건이 없고, 다음 쿼리의 번호 목록에 이미지 번호가 섞여 있다. 결과는 `['Bagel', 'Black bread']`.

```sql
FROM "wagtailsearch_indexentry_fts" INNER JOIN "wagtailsearch_indexentry" ...
WHERE wagtailsearch_indexentry_fts MATCH '{title body} : ("bread")'

WHERE ("wagtailcore_page"."live"
  AND "breads_breadpage"."page_ptr_id" IN (73, 68, 72, 24, 25, 26, 39, 57, 74))
```

- 24 · 25 · 26 · 39는 이미지의 번호, 68 · 72 · 73 · 74는 블로그 글, 57은 빵 페이지 Black bread다.
- 이 가운데 빵 페이지로 존재하는 번호는 39(Bagel)와 57뿐이다.

새 판(8.1): 같은 조회에 모델 종류 조건이 붙는다(18 = 빵 페이지). 결과는 `['Black bread']`.

```sql
WHERE (wagtailsearch_indexentry_fts MATCH '{title body} : ("bread")'
  AND U1."content_type_id" IN (18))
```

**반증 실험** — 원본 판, DB 사본에서 이미지 39번의 제목만 바꾸고 색인을 다시 만들었다. Bagel 페이지는 건드리지 않았다.

| 이미지 39번의 제목 | 원본 판의 결과 | 새 판의 결과 |
|---|---|---|
| Rye Bread (그대로) | Bagel, Black bread | Black bread |
| Rye Loaf (바꿈) | Black bread | Black bread |
| Rye Bread (되돌림) | Bagel, Black bread | Black bread |

Bagel이 나오던 이유는 페이지의 내용이 아니라 이미지의 제목이다.

**확인하지 못한 것 (「추측」)**

- 운영 환경에서도 같았는지. 이 결함은 SQLite 백엔드의 것이고 배포 설정은 Elasticsearch를 쓴다. 그쪽은 돌려 보지 못했다.
- 상위 프로젝트(Wagtail)의 어느 판에서 고쳐졌는지. 이슈를 한 번 검색했지만 이 결함을 다룬 것을 찾지 못했다.

**실험이 남긴 것:** 실험은 `..\backup\`에 만든 DB 사본에서 했고 사본은 지웠다. 실제 DB와 원본 가상환경은 바꾸지 않았다.

### 판단에 필요한 사실

- `notes/keep.md`의 기능은 「검색하면 **맞는** 글 · 빵 · 매장이 나온다」다. Bagel은 "bread"에 맞는 빵이 아니므로, 새 판의 결과가 이 문장에 더 가깝다.
- 원본의 결과를 그대로 되살리려면 새 판에 「번호가 같은 이미지의 제목으로도 페이지를 찾는」 코드를 일부러 넣어야 한다.
- 이 오류는 번호가 우연히 겹칠 때만 생긴다. 이미지나 페이지가 더해지면 겹치는 짝이 바뀌므로, 원본 판에서도 고정된 동작이 아니었다.
- 확인하지 못한 것: 이 예제 데이터 밖의 운영 데이터에서 유저가 이 결과에 기대고 있는지는 알 수 없다.

### 고를 수 있는 길

| 길 | 하는 일 | 결과 |
|---|---|---|
| A. 받아들인다 | 코드는 그대로. 이 차이를 「승인된 차이」로 적고, 비교가 이 두 줄만 허용하게 한다 | 검색이 맞는 결과만 낸다. 기준과의 차이 2는 남는다 |
| B. 원본대로 되살린다 | 검색 화면에 이미지 제목까지 보는 코드를 더한다 | 비교가 0이 된다. 틀린 결과를 일부러 유지한다 |
| C. 기대값을 규칙으로 바꾼다 | "bread"의 기대값을 원본 출력이 아니라 「제목 · 본문에 bread가 있는 글 · 빵 · 매장」으로 다시 정한다 | 기준이 원본의 오류에서 벗어난다. 기준 파일을 사람이 승인해 고쳐야 한다 |

A와 C는 함께 할 수 있다. 어느 길이든 기준 파일(`..\backup\legacy.json`)을 Claude가 스스로 고치지는 않는다(`CLAUDE.md:25`).
