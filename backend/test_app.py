import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "users.json").test_client()


@pytest.fixture
def auth(client):
    user = {"name": "Test", "email": "test@example.com", "password": "example"}
    assert client.post("/register", json=user).status_code == 201
    return {"Authorization": "Bearer " + client.post("/login", json=user).json["token"]}


def answers(client, *present):
    return {"symptoms": {s: int(s in present) for s in client.get("/symptoms").json}}


@pytest.mark.parametrize("present, expected", [
    (("fever", "headache", "sore_throat", "fatigue"), "Flu"),
    (("cough", "shortness_of_breath", "chest_pain"), "Asthma"),
    (("headache", "nausea", "dizziness"), "Migraine"),
])
def test_typical_cases(client, auth, present, expected):
    body = client.post("/predict", json=answers(client, *present), headers=auth).json
    assert body["prediction"] == expected
    assert body["top"][0]["probability"] >= body["top"][1]["probability"]


def test_login_is_required(client):
    assert client.post("/predict", json=answers(client)).status_code == 401


def test_missing_symptoms_are_rejected(client, auth):
    assert client.post("/predict", json={"symptoms": {"fever": 1}}, headers=auth).status_code == 400


def test_passwords_are_hashed_and_checked(client, auth, tmp_path):
    assert '"example"' not in (tmp_path / "users.json").read_text()
    wrong = {"email": "test@example.com", "password": "wrong"}
    assert client.post("/login", json=wrong).status_code == 401
