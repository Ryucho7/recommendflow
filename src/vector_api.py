"""FastAPI는 카페·식당의 합성 장바구니로 학습한 벡터를 pgvector에서 조회한다."""
from pathlib import Path as SecretPath
from fastapi import APIRouter, HTTPException
import os
import psycopg
from recommend import fit, profile, recommend


def local_secret(name):
    """Compose에서는 전용 파일을 읽고 기존 단독 실행만 환경 변수를 사용한다."""
    path=SecretPath('/run/secrets') / name
    return path.read_text(encoding='utf-8') if path.is_file() else os.environ[name]


router=APIRouter()


@router.get("/similar/{shop}/{item}")
def similar(shop:int,item:int):
    """조회용 임시 테이블로 모델 버전과 세션 간 간섭을 방지한다."""
    if shop not in (0,1) or item not in range(6):
        raise HTTPException(400)
    rows=[[shop,1,0,100,*[int(i==item) for i in range(6)]]]
    vectors=fit()
    _,query=profile(rows,shop,vectors)
    with psycopg.connect(host="vectors",user="postgres",password=local_secret("LAB_PASS")) as db:
        db.execute("create extension if not exists vector")
        db.execute("create temp table items(id int, embedding vector)")
        for i in range(6):
            if i!=item:
                db.execute("insert into items values(%s,%s::vector)",(i,str(vectors[6*shop+i])))
        top=db.execute("select id from items order by embedding <=> %s::vector, id limit 3",(str(query),)).fetchall()
    return {"neighbors":[r[0] for r in top],"expected":[r[0] for r in recommend(rows,shop)["items"]]}
