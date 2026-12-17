# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os
import secrets

import app
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.responses import FileResponse
from supabase_auth.errors import AuthApiError

tokens = {}

# 플레이어 데이터
players = {
    '윤민': {},
    '혜원': {},
    '민석': {}
}

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()

# .env 파일 읽어오기
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    supabase_url: str
    supabase_publishable_key: str

settings = Settings()
print(settings.supabase_url)
print(settings.supabase_publishable_key)

from supabase import create_client

# 수파베이스 연결
def make_supabase_client():
    return create_client(
        settings.supabase_url,
        settings.supabase_publishable_key
    )


# Bearer 토큰을 비교해서 누가(이메일) 보낸 요청인지 알야내는 함수
def get_current_user(credentials=Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없거나.. 우리가 준 토큰이 아니라면 401 상태 에러
    if credentials is None or credentials.credentials not in tokens:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 누구 이메일인지 반환
    return {"email": tokens[credentials.credentials]}

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    return players.get(user["email"], {})

@app.post("/player")
def save_currency(player_data: dict, user=Depends(get_current_user)):
    players[user["email"]] = player_data
    return player_data

# @app.get("/player")
# def get_currency():
#     raise HTTPException(status_code=400, detail="알수없는에러")
#     return player[email]
#


# @app.get("/")
# def root():
#     return "이것은 카피바라 서버입니다."
#
#
# @app.get("/hello")
# def hello():
#     return {'message': '안녕하세요 제 이름은 김민수입니다.'}
#
# @app.get("/image/ditto")
# def ditto():
#     return FileResponse("images/ditto.jpg")
#
# @app.get("/image/{name}")
# def image(name: str):
#     """이미지를 제공합니다."""
#     if os.path.exists(f"images/{name}.jpg"):
#         return FileResponse(f"images/{name}.jpg")
#     else:
#         raise HTTPException(status_code=404, detail="그런 이미지 없습니다.")

# 회원 가입 또는 로그인 요청 POST 데이터
class AcocountRequest(BaseModel):
    email: str
    password: str

# GET /auth/register?email=capy@dev.com&password=1234qwer!
@app.post("/auth/register")
def register(body: AcocountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_up({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환한다.
        if error.code == "user_already_exists":
            raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
        raise

    return {"email": body.email, "access_token": result.session.access_token}


@app.post("/auth/login")
def login(body: AcocountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 없거나 틀린 계정은 401로 반환한다.
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email": body.email, "access_token": result.session.access_token}

@app.get("/tables/attendance_reward")
def attendance_reward():
    rewards = []
    with open("tables/AttendanceRewardTable.csv") as file:
        for row in csv.DictReader(file):
            rewards.append({
                "day": int(row["day"]),
                "type": row["type"],
                "amount": int(row["amount"]),
            })

    return {"rewards": rewards}

# @app.get("/calculate/add")
# def add(number1: int, number2: int, number3: int = 0):
#     return {"result": number1 + number2 + number3 }
#
# @app.get("/calculate/sub")
# def sub(number1: int, number2: int):
#     return {"result": number1 - number2 }
#
# @app.get("/calculate/mul")
# def mul(number1: int, number2: int):
#     return {"result": number1 * number2 }
#
# @app.get("/calculate/div")
# def div(number1: int, number2: int):
#     if number2 == 0:
#         raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
#     return {"result": number1 / number2 }