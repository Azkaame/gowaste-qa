"""Shared fixtures for GoWaste API tests.

The backend under test is the FastAPI app from
https://github.com/Azkaame/mobile-app-GoWaste (backend/server.py).
Point BASE_URL at a running instance, e.g.:

    set BASE_URL=http://localhost:8001/api
"""
import os
import uuid

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8001/api")


def unique_email(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


def register(client: httpx.Client, role: str = "masyarakat", **overrides) -> dict:
    payload = {
        "email": unique_email(role),
        "password": "test123",
        "name": f"QA {role}",
        "phone": "081234567890",
        "role": role,
    }
    payload.update(overrides)
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 200, r.text
    data = r.json()
    data["_password"] = payload["password"]
    return data


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


VALID_TRANSACTION = {
    "waste_type": "sisa_makanan",
    "estimated_weight": 2.5,
    "description": "QA test deposit",
    "pickup_address": "Jl. Semarang No. 5, Malang",
    "latitude": -7.9666,
    "longitude": 112.6326,
}


@pytest.fixture(scope="session")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=10) as c:
        yield c


@pytest.fixture
def citizen(client):
    return register(client, "masyarakat")


@pytest.fixture
def breeder(client):
    return register(client, "pembudidaya")


@pytest.fixture
def breeder_b(client):
    return register(client, "pembudidaya")


@pytest.fixture
def pending_tx(client, citizen):
    r = client.post("/transactions", json=VALID_TRANSACTION, headers=auth(citizen["token"]))
    assert r.status_code == 200, r.text
    return r.json()
