"""Small local auth API backed by Neon PostgreSQL."""

import base64
import hashlib
import hmac
import os
import re

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()


ITERATIONS = 310_000
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
app = FastAPI(title="Gustavo Auth API", docs_url=None, redoc_url=None)


class Credentials(BaseModel):
    email: str
    password: str


def database_url() -> str:
    value = os.environ.get("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not configured")
    return value


def connect() -> psycopg.Connection:
    return psycopg.connect(database_url(), connect_timeout=8)


def ensure_schema() -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS gustavo_users (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )


@app.on_event("startup")
def startup() -> None:
    ensure_schema()


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(
        ITERATIONS,
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(digest).decode("ascii"),
    )


def password_matches(password: str, stored: str) -> bool:
    try:
        algorithm, rounds, salt_text, digest_text = stored.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode("ascii"))
        expected = base64.urlsafe_b64decode(digest_text.encode("ascii"))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


@app.post("/register")
def register(credentials: Credentials) -> dict[str, str]:
    email = credentials.email.strip().lower()
    password = credentials.password
    if not EMAIL_RE.fullmatch(email):
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO gustavo_users (email, password_hash) VALUES (%s, %s)",
                (email, hash_password(password)),
            )
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="An account with that email already exists") from None
    return {"message": "ACCOUNT CREATED — YOU CAN SIGN IN"}


@app.post("/login")
def login(credentials: Credentials) -> dict[str, str]:
    email = credentials.email.strip().lower()
    with connect() as conn:
        row = conn.execute(
            "SELECT password_hash FROM gustavo_users WHERE email = %s",
            (email,),
        ).fetchone()
    if row is None or not password_matches(credentials.password, row[0]):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    return {"message": "SIGNED IN — WELCOME TO GUSTAVO"}
