from datetime import datetime

import pytest

from app.core.auth import service
from app.core.auth.models import Token

PIN = "482913"
NOW = datetime(2026, 1, 1, 12, 0)


def set_up(client) -> dict[str, str]:
    token = client.post("/api/v1/auth/setup", json={"pin": PIN}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_tools_need_a_signed_in_request(client):
    response = client.get("/api/v1/demo/ping")

    assert response.status_code == 401


def test_a_made_up_token_is_refused(client):
    headers = {"Authorization": "Bearer made-up"}

    response = client.get("/api/v1/demo/ping", headers=headers)

    assert response.status_code == 401


def test_setup_signs_in(client):
    headers = set_up(client)

    response = client.get("/api/v1/demo/ping", headers=headers)

    assert response.json() == {"ping": "pong"}


def test_status_tells_whether_a_pin_is_set(client):
    assert client.get("/api/v1/auth/status").json() == {"set_up": False}

    set_up(client)

    assert client.get("/api/v1/auth/status").json() == {"set_up": True}


def test_pin_can_only_be_set_once(client):
    set_up(client)

    response = client.post("/api/v1/auth/setup", json={"pin": "999999"})

    assert response.status_code == 409


def test_short_pin_is_refused(client):
    response = client.post("/api/v1/auth/setup", json={"pin": "12345"})

    assert response.status_code == 422


def test_login_before_setup_is_refused(client):
    response = client.post("/api/v1/auth/login", json={"pin": PIN})

    assert response.status_code == 409


def test_wrong_pin_is_refused(client):
    set_up(client)

    response = client.post("/api/v1/auth/login", json={"pin": "000000"})

    assert response.status_code == 401


def test_logout_cancels_the_token(client):
    headers = set_up(client)

    client.post("/api/v1/auth/logout", headers=headers)

    response = client.get("/api/v1/demo/ping", headers=headers)
    assert response.status_code == 401


def test_five_wrong_tries_lock_sign_in(client):
    set_up(client)

    for _ in range(4):
        client.post("/api/v1/auth/login", json={"pin": "000000"})
    fifth = client.post("/api/v1/auth/login", json={"pin": "000000"})
    right_pin = client.post("/api/v1/auth/login", json={"pin": PIN})

    assert fifth.status_code == 429
    assert right_pin.status_code == 429
    assert int(right_pin.headers["Retry-After"]) > 0


def test_lock_ends_after_15_minutes(session):
    service.set_up(session, PIN, NOW)
    for _ in range(4):
        with pytest.raises(service.WrongPin):
            service.login(session, "000000", NOW)
    with pytest.raises(service.Locked):
        service.login(session, "000000", NOW)

    token = service.login(session, PIN, NOW + service.LOCK_TIME)

    assert token


def test_token_expires_after_30_days(session):
    token = service.set_up(session, PIN, NOW)
    last_moment = NOW + service.TOKEN_LIFETIME

    assert service.is_valid_token(session, token, NOW)
    assert not service.is_valid_token(session, token, last_moment)


def test_pin_and_token_are_not_stored_as_typed(session):
    token = service.set_up(session, PIN, NOW)

    account = session.get(service.Account, service.ACCOUNT_ID)
    saved_token = session.query(Token).one()

    assert PIN not in account.pin_hash
    assert saved_token.token_hash != token


def change_pin(client, headers, current_pin, new_pin):
    body = {"current_pin": current_pin, "new_pin": new_pin}
    return client.post("/api/v1/auth/change-pin", json=body, headers=headers)


def login(client, pin):
    return client.post("/api/v1/auth/login", json={"pin": pin})


def test_changing_the_pin_replaces_the_old_one(client):
    headers = set_up(client)

    response = change_pin(client, headers, PIN, "135790")

    assert response.status_code == 204
    assert login(client, PIN).status_code == 401
    assert login(client, "135790").status_code == 200


def test_changing_the_pin_signs_out_everywhere_else(client):
    headers = set_up(client)
    other = {"Authorization": f"Bearer {login(client, PIN).json()['token']}"}

    change_pin(client, headers, PIN, "135790")

    assert client.get("/api/v1/demo/ping", headers=headers).status_code == 200
    assert client.get("/api/v1/demo/ping", headers=other).status_code == 401


def test_a_wrong_current_pin_changes_nothing(client):
    headers = set_up(client)

    response = change_pin(client, headers, "000000", "135790")

    assert response.status_code == 403
    assert login(client, PIN).status_code == 200


def test_wrong_current_pins_lock_like_sign_in(client):
    headers = set_up(client)

    for _ in range(4):
        change_pin(client, headers, "000000", "135790")
    fifth = change_pin(client, headers, "000000", "135790")

    assert fifth.status_code == 429
    assert change_pin(client, headers, PIN, "135790").status_code == 429


def test_a_short_new_pin_is_refused(client):
    headers = set_up(client)

    response = change_pin(client, headers, PIN, "12345")

    assert response.status_code == 422


def test_changing_the_pin_needs_a_signed_in_request(client):
    set_up(client)

    response = change_pin(client, {}, PIN, "135790")

    assert response.status_code == 401
