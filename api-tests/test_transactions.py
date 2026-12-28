"""Waste-deposit transactions: create, validation, access control, status flow."""
import base64

import pytest

from conftest import VALID_TRANSACTION, auth


def create(client, user, **overrides):
    body = dict(VALID_TRANSACTION, **overrides)
    return client.post("/transactions", json=body, headers=auth(user["token"]))


def set_status(client, user, tx_id, status, notes=""):
    return client.put(f"/transactions/{tx_id}/status",
                      json={"status": status, "breeder_notes": notes},
                      headers=auth(user["token"]))


# ---------- create ----------

def test_tc_trx_01_citizen_creates_transaction(client, citizen):
    """TC-TRX-01: citizen creates a deposit; status starts as 'menunggu'."""
    r = create(client, citizen)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "menunggu"
    assert body["breeder_id"] is None
    assert body["user_id"] == citizen["id"]


def test_tc_trx_02_breeder_cannot_create_transaction(client, breeder):
    """TC-TRX-02: breeders are not allowed to create deposits."""
    assert create(client, breeder).status_code == 403


def test_tc_trx_03_invalid_waste_type_rejected(client, citizen):
    """TC-TRX-03: waste_type outside the 3 categories is rejected."""
    assert create(client, citizen, waste_type="plastik").status_code == 400


def test_tc_trx_04_negative_weight_rejected(client, citizen):
    """TC-TRX-04: negative weight must be rejected."""
    assert create(client, citizen, estimated_weight=-5).status_code in (400, 422)


def test_tc_trx_05_zero_weight_rejected(client, citizen):
    """TC-TRX-05: zero weight must be rejected."""
    assert create(client, citizen, estimated_weight=0).status_code in (400, 422)


def test_tc_trx_06_out_of_range_coordinates_rejected(client, citizen):
    """TC-TRX-06: latitude must be within -90..90."""
    assert create(client, citizen, latitude=999, longitude=999).status_code in (400, 422)


def test_tc_trx_07_photo_upload_valid_jpeg(client, citizen):
    """TC-TRX-07: a valid base64 JPEG is saved and a photo_url is returned."""
    tiny_jpeg = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/2wBDARweHigjKE4rK06kbl1upKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKT/wAARCAACAAIDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDPooorjOA//9k="
    r = create(client, citizen, photo_base64=tiny_jpeg)
    assert r.status_code == 200
    assert r.json()["photo_url"].startswith("/api/uploads/")


def test_tc_trx_08_photo_upload_non_image_rejected(client, citizen):
    """TC-TRX-08: data that is not an image must not be stored as a photo."""
    not_image = base64.b64encode(b"<?php echo 'not an image'; ?>").decode()
    assert create(client, citizen, photo_base64=not_image).status_code in (400, 422)


# ---------- read / access control ----------

def test_tc_trx_09_citizen_sees_only_own_history(client, citizen, pending_tx):
    """TC-TRX-09: history endpoint returns the citizen's own transactions."""
    r = client.get("/transactions", headers=auth(citizen["token"]))
    assert r.status_code == 200
    assert all(t["user_id"] == citizen["id"] for t in r.json())
    assert any(t["id"] == pending_tx["id"] for t in r.json())


def test_tc_trx_10_citizen_cannot_open_other_citizens_transaction(client, pending_tx):
    """TC-TRX-10: another citizen gets 403 on someone else's transaction."""
    from conftest import register
    other = register(client, "masyarakat")
    r = client.get(f"/transactions/{pending_tx['id']}", headers=auth(other["token"]))
    assert r.status_code == 403


def test_tc_trx_11_unknown_transaction_404(client, citizen):
    """TC-TRX-11: unknown transaction id returns 404."""
    r = client.get("/transactions/does-not-exist", headers=auth(citizen["token"]))
    assert r.status_code == 404


def test_tc_trx_12_breeder_sees_pending_list(client, breeder, pending_tx):
    """TC-TRX-12: new deposits appear in the breeder's pending list."""
    r = client.get("/transactions/pending", headers=auth(breeder["token"]))
    assert r.status_code == 200
    assert any(t["id"] == pending_tx["id"] for t in r.json())


def test_tc_trx_13_citizen_cannot_open_pending_list(client, citizen):
    """TC-TRX-13: pending list is breeder-only."""
    assert client.get("/transactions/pending", headers=auth(citizen["token"])).status_code == 403


# ---------- status flow ----------

def test_tc_trx_14_breeder_accepts_then_completes(client, breeder, pending_tx):
    """TC-TRX-14: menunggu -> diterima -> selesai by the same breeder."""
    r = set_status(client, breeder, pending_tx["id"], "diterima")
    assert r.status_code == 200 and r.json()["status"] == "diterima"
    r = set_status(client, breeder, pending_tx["id"], "selesai")
    assert r.status_code == 200 and r.json()["status"] == "selesai"


def test_tc_trx_15_cannot_complete_before_accept(client, breeder, pending_tx):
    """TC-TRX-15: 'selesai' is only allowed after 'diterima'."""
    assert set_status(client, breeder, pending_tx["id"], "selesai").status_code == 409


def test_tc_trx_16_second_breeder_cannot_accept_taken_transaction(client, breeder, breeder_b, pending_tx):
    """TC-TRX-16: once breeder A accepts, breeder B gets 409."""
    assert set_status(client, breeder, pending_tx["id"], "diterima").status_code == 200
    assert set_status(client, breeder_b, pending_tx["id"], "diterima").status_code == 409


def test_tc_trx_17_citizen_cannot_change_status(client, citizen, pending_tx):
    """TC-TRX-17: citizens cannot change transaction status."""
    assert set_status(client, citizen, pending_tx["id"], "diterima").status_code == 403


def test_tc_trx_18_invalid_status_value(client, breeder, pending_tx):
    """TC-TRX-18: unknown status value is rejected."""
    assert set_status(client, breeder, pending_tx["id"], "dibatalkan").status_code == 400


def test_tc_trx_19_stats_count_completed_weight(client, citizen, breeder, pending_tx):
    """TC-TRX-19: completed weight is reflected in the citizen's stats."""
    set_status(client, breeder, pending_tx["id"], "diterima")
    set_status(client, breeder, pending_tx["id"], "selesai")
    r = client.get("/stats/user", headers=auth(citizen["token"]))
    assert r.status_code == 200
    assert r.json()["completed"] == 1
    assert r.json()["total_weight_kg"] == VALID_TRANSACTION["estimated_weight"]
