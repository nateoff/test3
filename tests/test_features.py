"""기능 중심 테스트 — notes/keep.md 의 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 「2022년 원본이 실제로 낸 동작」이다.
기대값은 tests/expected/ 에 있고, 원본(태그 legacy-start 와 .venv)의 출력에서 꺼낸 것이다. 고치지 않는다.

    .\\.venv312\\Scripts\\python.exe manage.py test
"""
from tests import observe
from tests.observe import SiteCase, expected, plain


class KeepFeatures(SiteCase):
    def check(self, name):
        self.assertEqual(expected(name), plain(observe.FEATURES[name](self)))

    # 메뉴: 홈과 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_1_menu(self):
        self.assertEqual(observe.MENU_NAMES, expected("menu")["menu_names"])
        self.check("menu")

    # 블로그: 글 목록의 순서(발행일 최신순)가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_2_blog(self):
        self.check("blog")

    # 빵: 빵마다 원산지(Origin)와 종류(Type)가 보인다
    def test_3_breads(self):
        self.check("breads")

    # 매장: 영업시간과 영업 상태 문구(currently open / currently closed)가 보인다
    def test_4_locations(self):
        self.check("locations")

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    # [원본의 버그] "bread"에 Bagel이 나온다 — 번호가 같은 이미지 「Rye Bread」의 색인을 잘못 맞춘 결과다(notes/decisions.md 1번).
    # 기대값은 원본 출력 그대로 둔다. 받아들일지는 사람이 정한다.
    def test_5_search(self):
        self.check("search")

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_6_contact(self):
        self.check("contact")

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_7_api(self):
        self.check("api")

    # 데이터: DB의 페이지(31개)와 이미지(37개)가 그대로다
    def test_8_data(self):
        want = expected("data")
        self.assertEqual((31, 37), (want["page_count"], want["image_count"]))
        self.check("data")
