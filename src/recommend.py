"""집계된 장바구니에서 품목 동시 구매 벡터를 만들고 사용자 이력과 비교한다."""
import math

# 두 매장의 메뉴 번호 0~11에 대응하는 합성 학습 자료다. 이름과 구매자 정보는 쓰지 않는다.
BASKETS = [(0,4), (0,4,5), (1,4), (1,5), (2,5), (2,3), (3,5),
           (6,9,10), (6,10), (7,9), (7,10), (8,10,11), (8,9), (9,10), (7,11)]


def fit(baskets=BASKETS):
    """품목을 포함한 장바구니를 열로 사용한다. 새 학습 자료를 넣으면 차원도 함께 달라진다."""
    return [[int(i in cart) for cart in baskets] for i in range(12)]


def profile(history, shop, vectors):
    """최근 구매한 매장의 품목에 수량과 순서별 가중치를 부여한다."""
    weights = [0]*12
    for age, row in enumerate(reversed(history[-10:])):
        if row[0] == shop:
            for i, qty in enumerate(row[4:]):
                weights[shop*6+i] += qty*(10-age)
    query = [sum(w*v[j] for w, v in zip(weights, vectors)) for j in range(len(vectors[0]))]
    return weights, query


def recommend(history, shop, blocked=()):
    """이력이 없으면 학습 표본의 등장 빈도순으로, 있으면 코사인 유사도순으로 고른다."""
    vectors = fit()
    weights, query = profile(history, shop, vectors)
    size = math.hypot(*query)
    ranking = []
    for i in range(6*shop, 6*shop+6):
        if i % 6 in blocked:
            continue
        v = vectors[i]
        score = sum(a*b for a,b in zip(v, query))/(math.hypot(*v)*size) if size else sum(v)/len(v)
        ranking.append((bool(weights[i]), -score, i%6))
    # 구매하지 않은 품목을 먼저 추천하되 모든 품목을 샀다면 재구매도 허용한다.
    return {"kind": "history" if size else "popular",
            "items": [[i, round(-score*100, 1)] for _,score,i in sorted(ranking)[:3]]}
