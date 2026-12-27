from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import database


def test_connections_are_returned_under_load(client, auth):
    headers = auth()
    user = {"full_name": "T", "email": "user@example.com", "password": "Passw0rd!"}

    def call(number):
        kind = number % 4
        if kind == 0:
            return kind, client.get("/me", headers=headers).status_code
        if kind == 1:
            return kind, client.post("/register", json=user).status_code
        if kind == 2:
            form = {"username": user["email"], "password": "wrong"}
            return kind, client.post("/login", data=form).status_code
        return kind, client.post(
            "/resume/analyze/999", headers=headers, json={"target_role": "Data Scientist"}
        ).status_code

    with ThreadPoolExecutor(8) as pool:
        results = Counter(pool.map(call, range(40)))

    assert results == {(0, 200): 10, (1, 409): 10, (2, 401): 10, (3, 404): 10}
    assert database.engine.pool.checkedout() == 0
