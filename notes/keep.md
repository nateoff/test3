# 유지할 기능 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린 뒤에도 그대로여야 하는 것

- 범위: 유저가 쓰는 화면과 외부 연동 API, 그리고 그 화면이 기대는 데이터.
- 항목별 세부 확인 목록은 `notes/checklist.md`, 깨질 위험과 근거는 `notes/gap.md`에 있다.

| 기능 | 그대로여야 하는 것 | 보는 곳 |
|---|---|---|
| 메뉴 | 홈과 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 모든 화면의 머리 |
| 블로그 | 글 목록의 순서(발행일 최신순)가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `/blog/` · `/blog/tags/<태그>/` |
| 빵 | 빵마다 원산지(Origin)와 종류(Type)가 보인다 | `/breads/` · `/breads/<빵>/` |
| 매장 | 영업시간과 영업 상태 문구(currently open / currently closed)가 보인다 | `/locations/<매장>/` |
| 검색 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | `/search/?q=…` |
| 문의 | 문의를 보내면 감사 화면이 뜬다 | `/contact-us/` |
| 외부 연동 API | `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | `/api/v2/pages/` |
| 데이터 | DB의 페이지(31개)와 이미지(37개)가 그대로다 | 작업본 DB `bakerydemodb` |

## 확인하는 법

올리기 전후를 `tests/feature_snapshot.py`로 견준다. `bakerydemo` 폴더에서:

```powershell
Copy-Item bakerydemodb ..\backup\check.db -Force
.\.venv312\Scripts\python.exe tests\feature_snapshot.py capture --db ..\backup\check.db --out ..\backup\check.json
.\.venv312\Scripts\python.exe tests\feature_snapshot.py compare ..\backup\legacy.json ..\backup\check.json
```

- `..\backup\legacy.json`은 원본 판(2022)에서 잡아 둔 기준이다.
- 기능별로 보려면 `compare` 끝에 `--only`를 붙인다: 화면 `"^/pages"`, 태그 `"^/blog_tags"`, 매장 영업 상태 `"^/locations_by_time"`, 검색 `"^/search"`, 문의 `"^/forms"`, API `"^/api"`.
- ☰ 단추는 브라우저 창을 좁혀 직접 눌러 본다.

## 정해야 하는 것

- **검색 "bread"의 Bagel:** 원본 판은 "bread"를 검색하면 Bagel이 나오지만, 번호가 같은 이미지 「Rye Bread」의 색인을 잘못 맞춘 결과다(Bagel 페이지에는 "bread"라는 말이 없다). 새 판에서는 나오지 않아 비교에서 `다른 곳 2`로 남는다. 이것을 「맞는 결과가 나온다」로 받아들일지 정한다.
- **매장 영업 상태:** 지금 시각에 따라 문구가 바뀐다. 스냅숏 스크립트는 시각을 월요일 10시 · 3시로 고정해 두 경우를 본다.
