"""Race-condition checks: several breeders act on the same deposit at the same time.

Extends the original concurrency tests in
mobile-app-GoWaste/backend/tests/test_concurrent_transactions.py.
"""
from concurrent.futures import ThreadPoolExecutor

import httpx

from conftest import BASE_URL, auth, register


def _accept(token, tx_id):
    with httpx.Client(base_url=BASE_URL, timeout=10) as c:
        return c.put(f"/transactions/{tx_id}/status",
                     json={"status": "diterima", "breeder_notes": ""},
                     headers=auth(token)).status_code


def test_tc_con_01_only_one_of_five_breeders_can_accept(client, pending_tx):
    """TC-CON-01: 5 breeders accept the same deposit simultaneously -> exactly one 200."""
    breeders = [register(client, "pembudidaya") for _ in range(5)]
    with ThreadPoolExecutor(max_workers=5) as pool:
        codes = list(pool.map(lambda b: _accept(b["token"], pending_tx["id"]), breeders))
    assert codes.count(200) == 1, codes
    assert codes.count(409) == 4, codes


def test_tc_con_02_accept_and_reject_race(client, pending_tx):
    """TC-CON-02: one breeder accepts while another rejects -> exactly one wins."""
    a, b = register(client, "pembudidaya"), register(client, "pembudidaya")

    def act(args):
        user, status = args
        with httpx.Client(base_url=BASE_URL, timeout=10) as c:
            return c.put(f"/transactions/{pending_tx['id']}/status",
                         json={"status": status, "breeder_notes": ""},
                         headers=auth(user["token"])).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(act, [(a, "diterima"), (b, "ditolak")]))
    assert sorted(codes) == [200, 409], codes
