# 테스트 계획 — notes/keep.md 의 기능이 버전을 올리는 동안 깨지지 않는지 확인하기

- 기능마다 무엇을 확인하고, 기대값을 어디서 가져오는지 적는다. 테스트는 아직 만들지 않았다.
- 유지할 기능의 기준은 `notes/keep.md`, 하네스의 구멍은 `harness/CONTRACT.md`에 있다.

## 기대값을 가져올 곳

기대값은 **올리기 전 원본 판이 실제로 낸 값**이어야 한다. 새 판의 출력을 기대값으로 삼으면 깨진 동작을 그대로 굳히게 된다.

| 출처 | 무엇이 들어 있나 | 믿을 만한 정도 |
|---|---|---|
| `..\backup\legacy.json` | 원본 판(Wagtail 2.16.3)에서 잡은 화면 글 · 링크 · 검색 · 문의 · API 응답 | 실제 동작 그대로. 다만 원본의 오류도 들어 있다 |
| `..\backup\bakerydemodb.legacy` · `legacy-db.json` | 올리기 전 DB의 모든 행 | 데이터의 기준 |
| `bakerydemo/base/fixtures/bakerydemo.json` (`legacy-start` 판) | 예제 데이터의 원천 (태그, 원산지, 영업시간 등) | 화면과 독립된 출처라 교차 확인에 좋다 |
| `legacy-start`의 코드 | 규칙 (정렬 기준, 쪽당 개수, 영업 상태 조건) | 값이 아니라 규칙을 확인할 때 |

## 기능별로 확인할 것

| 기능 | 확인할 것 | 기대값 출처 |
|---|---|---|
| 메뉴 | 30개 화면이 모두 200이다. 메뉴가 Breads · Locations · Blog · Gallery · Contact Us · About 순서이고 링크가 맞다. ☰ 단추에 `data-toggle="collapse"` · `data-target="#main-navigation"`이 있다 | `legacy.json`의 `pages.<주소>.status` · `.nav` · `.toggle` |
| 메뉴 (☰ 동작) | 폭 400px에서 누르면 열리고 다시 누르면 닫힌다. 넓은 화면에서는 단추가 숨는다 | 기대값이 아니라 동작 규칙. 브라우저가 있어야 확인된다 |
| 블로그 | 목록의 글 6개가 발행일 최신순이다. 태그 8개가 나온다. 태그 화면마다 그 태그의 글만 남는다. 없는 태그는 목록으로 돌아가고 안내가 뜬다 | 순서는 `legacy.json`의 `pages./blog/.links`. 태그별 글은 `blog_tags.<주소>`. 교차 확인은 fixture의 `blog.blogpage`(`date_published`) · `blog.blogpagetag` |
| 빵 | 빵 11개마다 Origin과 Type이 목록과 상세 화면에 나온다. 한 쪽에 12개다 | 화면 글은 `legacy.json`의 `pages./breads/…text`. 교차 확인은 fixture의 `breads.breadpage`(`origin` · `bread_type`) · `breads.country` · `breads.breadtype` |
| 매장 | 요일별 영업시간이 나온다. 쉬는 날은 「Closed」다. 영업시간 안이면 「currently open」, 밖이면 「currently closed」다 | 시간표는 fixture의 `locations.locationoperatinghours` 42행. 문구는 `legacy.json`의 `locations_by_time`. 규칙은 `legacy-start`의 `bakerydemo/locations/models.py:185-197` |
| 검색 | 검색어마다 맞는 글 · 빵 · 매장이 나오고 종류 표시가 붙는다. 없으면 「No results found」다 | `legacy.json`의 `search.<검색어>.results`. 단 "bread"는 아래 주의 참고 |
| 문의 | 입력란 5개와 필수 표시가 나온다. 비우고 보내면 오류가 뜨고 넘어가지 않는다. 채워 보내면 감사 화면이 뜬다 | `legacy.json`의 `forms./contact-us/`(`fields` · `result.text`). 입력란 정의는 fixture의 `base.formfield` 5행 |
| 외부 연동 API | `total_count`가 30이다. 항목마다 `id` · `title` · `meta`의 6개 키와 값이 같다. 순서가 같다 | `legacy.json`의 `api./api/v2/pages/` · `api.all_items` · `api.detail` |
| 데이터 | 페이지 31 · 이미지 37의 모든 열 값이 같다. 새로 생긴 열은 허용하고 없어진 열과 바뀐 값은 실패다 | `..\backup\legacy-db.json` 또는 `bakerydemodb.legacy` |

## 주의할 점

- **검색 "bread"는 원본 값을 그대로 쓰면 안 된다.** `legacy.json`에는 Bagel이 들어 있는데, 번호가 같은 이미지의 색인을 잘못 맞춘 결과다. 이 검색어의 기대값은 「제목에 bread가 있는 빵 · 글」처럼 규칙으로 정하거나, 사람이 승인한 목록으로 따로 두어야 한다. 어느 쪽으로 할지는 아직 정하지 않았다.
- **매장 영업 상태는 시각을 고정해야 한다.** 그대로 두면 테스트를 돌리는 시각에 따라 결과가 바뀐다. 열린 시각과 닫힌 시각, 그리고 여는 시각 · 닫는 시각 바로 그 순간(경계)을 넣어야 조건이 한 칸 어긋난 코드를 잡는다.
- **블로그 순서는 발행일이 같은 글이 있는지 봐야 한다.** 같은 날짜가 있으면 순서가 DB에 따라 흔들릴 수 있어, 그 경우 기대값을 「날짜순」까지만 정해야 한다. 아직 확인하지 않았다.
- **테스트는 DB 사본에 돌려야 한다.** 검색은 검색 기록을, 문의는 제출 내용을 DB에 쓴다.
- **☰ 단추는 서버 쪽 테스트로 끝까지 확인되지 않는다.** 속성까지는 응답에서 볼 수 있지만 열리고 닫히는 것은 브라우저가 필요하다. 헤드리스 Edge로 한 번 확인했고 저장소에 남긴 테스트는 없다.
- **기대값 파일이 저장소 밖에 있다.** `harness/CONTRACT.md`의 1 · 2번 구멍 그대로라, 테스트를 만든다면 기준을 저장소 안으로 옮기는 일이 먼저다.

## 정해야 할 것

지금 있는 `tests/feature_snapshot.py`는 화면 전체 글을 통째로 견주는 방식이라 넓게 잡지만, 실패했을 때 어느 기능이 깨졌는지 한눈에 보이지 않는다. 위 표를 기능별 테스트(Django 테스트 케이스)로 따로 만들지, 스냅숏 비교를 그대로 쓰되 기능별로 구역을 나눠 보고할지에 따라 만들 것이 달라진다. 판을 올릴 때는 문구 하나까지 잡는 스냅숏이 유리하고, 그 뒤 유지 보수에는 기능별 테스트가 읽기 쉽다.
