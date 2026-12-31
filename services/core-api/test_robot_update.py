import json
import time

import pytest
from fastapi.testclient import TestClient

import main
import oidc


@pytest.fixture
def update_client(monkeypatch):
    slug = "test-update-defaults"
    monkeypatch.setattr(oidc, "WEB_AUTH_ENABLED", True)
    monkeypatch.setattr(oidc, "WEB_AUTH_HOST", "standard.test")
    monkeypatch.setattr(main, "robot_registry", {slug: {"last_seen": time.time()}})
    monkeypatch.setattr(
        main,
        "_session_user",
        lambda token: {"sub": "test-user", "role": token} if token in {"operator", "viewer"} else None,
    )
    published = []
    monkeypatch.setattr(
        main.mqtt_client,
        "publish",
        lambda topic, data, qos: published.append((topic, json.loads(data), qos)),
    )
    return TestClient(main.app, base_url="https://standard.test"), slug, published


@pytest.mark.parametrize("request_payload", [None, {}])
def test_update_defaults_match_stable_release(update_client, request_payload):
    client, slug, published = update_client
    client.cookies.set(main.SESSION_COOKIE, "operator")
    response = client.post(f"/api/v1/robots/{slug}/update", json=request_payload)

    expected = {
        "action": "update",
        "version_name": "1.9.51-stable",
        "version_code": 727,
        "url": "https://lib.kku.ac.th/liff/download/zenbo-1.9.51-stable.apk",
        "sha256": "8e980144233c52fd9722de7023a96608ec93c0f9ae23f45b0e7fa0251e57c8f4",
    }
    assert response.status_code == 200
    assert response.json()["update"] == expected
    assert published == [(f"zenbo/{slug}/cmd/update", expected, 1)]


@pytest.mark.parametrize(
    ("host", "role", "status"),
    [("standard.test", None, 401), ("standard.test", "viewer", 403), ("liff.test", None, 403)],
)
def test_update_requires_an_operator_without_publishing(update_client, host, role, status):
    client, slug, published = update_client
    if role:
        client.cookies.set(main.SESSION_COOKIE, role)
    response = client.post(f"https://{host}/api/v1/robots/{slug}/update")

    assert response.status_code == status
    assert published == []
