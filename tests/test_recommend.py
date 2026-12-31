"""외부 계정 없이 RecommendFlow의 정상 동작과 실패 경계를 확인한다."""
import unittest
from src.recommend import *


class Rules(unittest.TestCase):
    """업무 규칙이 우연한 실행 순서에 의존하지 않는지 검증한다."""
    def test_cold(self):
        self.assertEqual(recommend([],1)["kind"],"popular")
        self.assertEqual(recommend([],1,range(6))["items"],[])

    def test_history(self):
        # 구매 매장의 연관 품목만 선택하고 품절된 메뉴는 제외한다.
        h=[[0,101,0,3500,1,0,0,0,0,0]]
        self.assertEqual(recommend(h,0)["items"][0][0],4)
        self.assertNotIn(4,dict(recommend(h,0,[4])["items"]))
        self.assertEqual(recommend(h,1)["kind"],"popular")
