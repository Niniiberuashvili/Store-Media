import jwt
from datetime import datetime, timedelta, timezone
from django.contrib.auth import authenticate
from django.conf import settings
from django.contrib.auth.models import User
from ninja import Router, Schema
from ninja.security import HttpBearer
from ninja.errors import HttpError


ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

class TokenAuth(HttpBearer):
    def authenticate(self, request, token: str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            return User.objects.get(id=payload["user_id"])
        except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist):
            return None


class SuperUserAuth(HttpBearer):
    def authenticate(self, request, token: str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = User.objects.get(id=payload["user_id"])

            if not user.is_superuser:
                return None

            return user

        except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist):
            return None

def create_access_token(user_id: int):
    payload = {
        "user_id": user_id,
        "type": "access",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def create_refresh_token(user_id: int):
    payload = {
        "user_id": user_id,
        "type": "refresh",
        "exp": datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

class TokenRequest(Schema):
    username: str
    password: str


class TokenResponse(Schema):
    access_token: str
    refresh_token: str


class RefreshRequest(Schema):
    refresh_token: str


class AccessTokenResponse(Schema):
    access_token: str


auth_router = Router(tags=["Auth"])

@auth_router.post("/token", response=TokenResponse, auth=None)
def get_token(request, data: TokenRequest):

    user = authenticate(username=data.username, password=data.password)

    if user is None:
        raise HttpError(401, "Invalid credentials")

    return {
        "access_token": create_access_token(user.id),
        "refresh_token": create_refresh_token(user.id),
    }


@auth_router.post("/refresh", response=AccessTokenResponse, auth=None)
def refresh_token(request, data: RefreshRequest):

    try:
        payload = jwt.decode(data.refresh_token, settings.SECRET_KEY, algorithms=["HS256"])

        if payload["type"] != "refresh":
            raise HttpError(401, "Invalid refresh token")

        return {
            "access_token": create_access_token(payload["user_id"])
        }

    except jwt.ExpiredSignatureError:
        raise HttpError(401, "Refresh token expired")

    except jwt.DecodeError:
        raise HttpError(401, "Invalid refresh token")