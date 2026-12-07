
from __future__ import annotations

import jwt
import pytest

from app.api.deps import verify_token

SECRET_AND_ALG = [
    ("s" * 32, "HS256"),
    ("s" * 48, "HS384"),
    ("s" * 64, "HS512"),
]

@pytest.mark.parametrize("secret,alg", SECRET_AND_ALG)
def test_accepts_every_hmac_alg_jjwt_may_pick(monkeypatch, secret, alg):
    monkeypatch.setattr("app.api.deps.settings.jwt_secret", secret)
    token = jwt.encode({"userId": 7, "role": "ADMIN"}, secret, algorithm=alg)

    user = verify_token(authorization=f"Bearer {token}")

    assert user.user_id == 7
    assert user.role == "ADMIN"

def test_rejects_token_signed_with_other_secret(monkeypatch):
    monkeypatch.setattr("app.api.deps.settings.jwt_secret", "s" * 64)
    token = jwt.encode({"userId": 7}, "other" * 16, algorithm="HS512")

    with pytest.raises(Exception):
        verify_token(authorization=f"Bearer {token}")

def test_rejects_missing_or_malformed_header(monkeypatch):
    monkeypatch.setattr("app.api.deps.settings.jwt_secret", "s" * 64)

    for header in (None, "", "token-without-bearer"):
        with pytest.raises(Exception):
            verify_token(authorization=header)
