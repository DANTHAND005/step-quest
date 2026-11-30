from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from . import auth, crates, economy, history, profile, progress, social, steps
from .db import get_db

router = APIRouter()


class Credentials(BaseModel):
    username: str = Field(max_length=20)
    password: str = Field(max_length=128)


class StepDay(BaseModel):
    date: date
    steps: int = Field(ge=0, le=100_000)


class StepsUpload(BaseModel):
    days: list[StepDay] = Field(max_length=31)


class FriendRequest(BaseModel):
    username: str = Field(max_length=20)


class TodaySteps(BaseModel):
    steps: int = Field(ge=0, le=100_000)


class ProfileEdit(BaseModel):
    display_name: str = ""
    color: str = Field(max_length=7)
    bio: str = ""


class GoalChoice(BaseModel):
    goal: int


class AvatarChoice(BaseModel):
    item: str = Field(max_length=20)


bearer = HTTPBearer(auto_error=False)


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(get_db)):
    user = auth.user_from_token(db, creds.credentials) if creds else None
    if not user:
        raise HTTPException(401, "Log in first")
    return user


Db = Annotated[object, Depends(get_db)]
User = Annotated[object, Depends(current_user)]


@router.post("/auth/signup")
def signup(body: Credentials, db: Db):
    return {"token": auth.signup(db, body.username, body.password)}


@router.post("/auth/login")
def login(body: Credentials, db: Db):
    return {"token": auth.login(db, body.username, body.password)}


@router.get("/me")
def me(user: User, db: Db):
    return {
        "username": user["username"],
        "avatar": crates.equipped(db, user["id"]),
        **steps.summary(db, user["id"]),
    }


@router.post("/steps")
def post_steps(body: StepsUpload, user: User, db: Db):
    latest_allowed = date.today() + timedelta(days=1)
    for day in body.days:
        if day.date > latest_allowed:
            raise ValueError("Date is in the future")
        steps.save_steps(db, user["id"], day.date, day.steps)
    return steps.summary(db, user["id"])


@router.post("/steps/today")
def post_today(body: TodaySteps, user: User, db: Db):
    steps.save_steps(db, user["id"], date.today(), body.steps)
    return steps.summary(db, user["id"])


@router.get("/history")
def get_history(user: User, db: Db):
    return history.history(db, user["id"])


@router.get("/profile")
def get_profile(user: User, db: Db):
    return profile.get(db, user["id"])


@router.post("/profile")
def save_profile(body: ProfileEdit, user: User, db: Db):
    profile.save(db, user["id"], body.display_name, body.color, body.bio)
    return profile.get(db, user["id"])


@router.get("/progress")
def get_progress(user: User, db: Db):
    return progress.progress(db, user["id"])


@router.post("/goal")
def set_goal(body: GoalChoice, user: User, db: Db):
    progress.set_goal(db, user["id"], body.goal)
    return progress.progress(db, user["id"])


@router.get("/quests")
def get_quests(user: User, db: Db):
    return economy.quests(db, user["id"])


@router.post("/quests/{quest_id}/claim")
def claim_quest(quest_id: str, user: User, db: Db):
    economy.claim(db, user["id"], quest_id)
    return steps.summary(db, user["id"])


@router.get("/shop")
def get_shop(user: User):
    return economy.shop()


@router.post("/shop/{product_id}")
def buy(product_id: str, user: User, db: Db):
    found = economy.buy(db, user["id"], product_id)
    return {**found, **steps.summary(db, user["id"])}


@router.get("/collection")
def get_collection(user: User, db: Db):
    return crates.collection(db, user["id"])


@router.post("/avatar")
def set_avatar(body: AvatarChoice, user: User, db: Db):
    crates.equip(db, user["id"], body.item)
    return {"ok": True}


@router.get("/friends")
def get_friends(user: User, db: Db):
    return {
        "friends": social.friends(db, user["id"]),
        "requests": social.incoming_requests(db, user["id"]),
    }


@router.post("/friends/request")
def request_friend(body: FriendRequest, user: User, db: Db):
    social.send_request(db, user["id"], body.username)
    return {"ok": True}


@router.post("/friends/{from_id}/accept")
def accept_friend(from_id: int, user: User, db: Db):
    social.accept(db, user["id"], from_id)
    return {"ok": True}


@router.get("/leaderboard")
def get_leaderboard(user: User, db: Db, range_name: Annotated[str, Query(alias="range")] = "week"):
    return social.leaderboard(db, user["id"], range_name)


@router.get("/friends/{username}/stats")
def get_friend_stats(username: str, user: User, db: Db):
    return social.friend_stats(db, user["id"], username)
