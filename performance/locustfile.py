"""Load test for the GoWaste API.

Run (backend must be running):
    locust -f performance/locustfile.py --host http://127.0.0.1:8001 \
           --users 50 --spawn-rate 10 --run-time 1m --headless \
           --html performance/report.html

Each simulated citizen logs in once, then browses articles, checks stats,
and occasionally submits a deposit.
"""
import uuid

from locust import HttpUser, between, task

TX = {
    "waste_type": "sayur_buah",
    "estimated_weight": 1.5,
    "description": "load test",
    "pickup_address": "Jl. Load Test, Malang",
    "latitude": -7.96,
    "longitude": 112.63,
}


class Citizen(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        email = f"load_{uuid.uuid4().hex[:10]}@example.com"
        r = self.client.post("/api/auth/register", json={
            "email": email, "password": "test123", "name": "Load User",
            "phone": "081200000000", "role": "masyarakat"})
        self.headers = {"Authorization": f"Bearer {r.json().get('token', '')}"}

    @task(5)
    def list_articles(self):
        self.client.get("/api/articles")

    @task(3)
    def my_stats(self):
        self.client.get("/api/stats/user", headers=self.headers)

    @task(2)
    def my_history(self):
        self.client.get("/api/transactions", headers=self.headers)

    @task(1)
    def create_deposit(self):
        self.client.post("/api/transactions", json=TX, headers=self.headers)
