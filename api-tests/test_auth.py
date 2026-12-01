"""Authentication: register, login, logout, token handling."""
import uuid

import pytest

from conftest import auth, register, unique_email


def test_tc_auth_01_register_valid_citizen(client):
    """TC-AUTH-01: register with valid data returns user + token."""
    user = register(client, "masyarakat")
    assert user["role"] == "masyarakat"
    assert user["token"]
    assert "password" not in user


def test_tc_auth_02_register_duplicate_email_rejected(client):
    """TC-AUTH-02: second registration with the same email is rejected."""
    email = unique_email("dup")
    register(client, email=email)
    r = client.post("/auth/register", json={
        "email": email, "password": "test123", "name": "Dup", "phone": "08123", "role": "masyarakat"})
    assert r.status_code == 400


def test_tc_auth_03_register_duplicate_email_case_insensitive(client):
    """TC-AUTH-03: e-mail uniqueness ignores letter case."""
    email = unique_email("case")
    register(client, email=email)
    r = client.post("/auth/register", json={
        "email": email.upper(), "password": "test123", "name": "Case", "phone": "08123", "role": "masyarakat"})
    assert r.status_code == 400


def test_tc_auth_04_register_invalid_role_rejected(client):
    """TC-AUTH-04: only 'masyarakat' and 'pembudidaya' are valid roles."""
    r = client.post("/auth/register", json={
        "email": unique_email("role"), "password": "test123", "name": "X", "phone": "08123", "role": "admin"})
    assert r.status_code == 400


def test_tc_auth_05_register_missing_field_rejected(client):
    """TC-AUTH-05: request without a required field fails validation."""
    r = client.post("/auth/register", json={"email": unique_email("miss"), "password": "test123"})
    assert r.status_code == 422


@pytest.mark.xfail(strict=True, reason="BUG-005: see bug-reports/BUG-005.md")
def test_tc_auth_06_register_invalid_email_format_rejected(client):
    """TC-AUTH-06: e-mail must have a valid format."""
    r = client.post("/auth/register", json={
        "email": f"not-an-email-{uuid.uuid4().hex[:6]}", "password": "test123", "name": "X", "phone": "08123", "role": "masyarakat"})
    assert r.status_code in (400, 422)


@pytest.mark.xfail(strict=True, reason="BUG-006: see bug-reports/BUG-006.md")
def test_tc_auth_07_register_short_password_rejected(client):
    """TC-AUTH-07: password shorter than 6 characters is rejected (app UI enforces min 6)."""
    r = client.post("/auth/register", json={
        "email": unique_email("pw"), "password": "1", "name": "X", "phone": "08123", "role": "masyarakat"})
    assert r.status_code in (400, 422)


def test_tc_auth_08_login_valid(client, citizen):
    """TC-AUTH-08: login with correct credentials returns a new token."""
    r = client.post("/auth/login", json={"email": citizen["email"], "password": citizen["_password"]})
    assert r.status_code == 200
    assert r.json()["token"]


def test_tc_auth_09_login_wrong_password(client, citizen):
    """TC-AUTH-09: wrong password returns 401."""
    r = client.post("/auth/login", json={"email": citizen["email"], "password": "wrong-pass"})
    assert r.status_code == 401


def test_tc_auth_10_login_unknown_email(client):
    """TC-AUTH-10: unknown e-mail returns 401."""
    r = client.post("/auth/login", json={"email": unique_email("ghost"), "password": "test123"})
    assert r.status_code == 401


def test_tc_auth_11_old_token_invalid_after_relogin(client, citizen):
    """TC-AUTH-11: logging in again invalidates the previous token."""
    old = citizen["token"]
    client.post("/auth/login", json={"email": citizen["email"], "password": citizen["_password"]})
    r = client.get("/users/profile", headers=auth(old))
    assert r.status_code == 401


def test_tc_auth_12_logout_invalidates_token(client, citizen):
    """TC-AUTH-12: after logout the token can no longer be used."""
    r = client.post("/auth/logout", headers=auth(citizen["token"]))
    assert r.status_code == 200
    r = client.get("/users/profile", headers=auth(citizen["token"]))
    assert r.status_code == 401


def test_tc_auth_13_protected_endpoint_without_token(client):
    """TC-AUTH-13: protected endpoint without token returns 401."""
    assert client.get("/users/profile").status_code == 401


def test_tc_auth_14_protected_endpoint_with_fake_token(client):
    """TC-AUTH-14: protected endpoint with a made-up token returns 401."""
    assert client.get("/users/profile", headers=auth("deadbeef")).status_code == 401
