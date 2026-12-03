from datetime import datetime, timedelta, timezone

import jwt

from app.config.settings import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES
)


def create_access_token(
    doctor_id: int,
    hospital_id: int
) -> str:

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(doctor_id),
        "hospital_id": hospital_id,
        "iat": now,
        "exp": now + timedelta(
            minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        ),
        "iss": "MarsAI-HealthOS"
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:

    return jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
        issuer="MarsAI-HealthOS",
        options={
            "require": [
                "sub",
                "hospital_id",
                "iat",
                "exp",
                "iss"
            ]
        }
    )