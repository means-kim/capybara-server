# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os

import app
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from starlette.responses import FileResponse

# 계정들: {이메일: 비밀번호}
accounts = {}

# 데이터
currencies = {}
upgrades = {}

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

@app.get("/player/currency")
def get_currency():
    return currencies

@app.post("/player/currency")
def save_currency(currency_data: dict):
    currencies.clear()
    currencies.update(currency_data)
    return currencies

@app.get("/player/upgrade")
def get_upgrade():
    return upgrades

@app.post("/player/upgrade")
def save_upgrade(currency_data: dict):
    upgrades.clear()
    upgrades.update(currency_data)
    return upgrades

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
    # 중복된 계정이면 에러코드 400과 이유를 반환한다.
    if body.email in accounts:
        raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")

    accounts[body.email] = body.password
    return {"result": True}


@app.post("/auth/login")
def login(body: AcocountRequest):
    # 없거나 틀린 계정은 401로 반환한다.
    if accounts.get(body.email) != body.password:
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email": body.email}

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