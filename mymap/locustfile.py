from locust import HttpUser, task, between
import random
import datetime
import json

class MaritimeUser(HttpUser):
    host = "http://localhost:8000"  # замените при необходимости
    wait_time = between(1, 3)

    @task(2)
    def create_voyage(self):
        start_time = (datetime.datetime.utcnow() + datetime.timedelta(minutes=random.randint(1, 120))).isoformat()

        data = {
            "start_time": start_time,
            "route_id": random.randint(1, 3),
            "ship_id": random.randint(1, 5),
        }

        headers = {
            "Content-Type": "application/json",
            "X-CSRFToken": "fake-csrf"  # csrf_exempt должен быть на view
        }

        self.client.post("/voyages/create/", data=json.dumps(data), headers=headers)

    @task(1)
    def get_available_voyages(self):
        date = datetime.datetime.utcnow().date().isoformat()
        self.client.get(f"/cargo/api/available_voyages/?origin=1&destination=2&date={date}")

    @task(1)
    def get_ports(self):
        self.client.get("/api/ports/")

    @task(1)
    def get_markers(self):
        self.client.get("/api/markers/")

    @task(1)
    def open_voyages_page(self):
        self.client.get("/voyages/")

    @task(1)
    def open_cargo_list(self):
        self.client.get("/cargo/list/")

    @task(1)
    def open_home(self):
        self.client.get("/")
