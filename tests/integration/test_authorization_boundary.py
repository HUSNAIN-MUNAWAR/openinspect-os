from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from openinspect_api.database import Base, get_db
from openinspect_api.main import app
from services.synchronization.edge_sync import checksum_payload


def _register(client: TestClient, name: str, email: str) -> tuple[dict, str]:
    organization = client.post("/organizations", json={"name": name}).json()
    response = client.post(
        "/auth/register",
        json={
            "organization_id": organization["id"],
            "email": email,
            "password": "correct-horse-battery-staple",
            "full_name": "Inspector One",
            "role": "inspector",
        },
    )
    assert response.status_code == 200, response.text
    token = client.post(
        "/auth/token",
        json={"email": email, "password": "correct-horse-battery-staple"},
    )
    assert token.status_code == 200, token.text
    return organization, token.json()["access_token"]


def test_operational_routes_require_bearer_and_bind_tenant(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'authorization.db'}")
    session_local = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)

    def override_db():
        with session_local() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        first_org, first_token = _register(client, "First Org", "first@example.com")
        second_org, _ = _register(client, "Second Org", "second@example.com")

        unauthenticated = client.get("/facilities")
        assert unauthenticated.status_code == 401

        cross_tenant = client.get(
            "/facilities",
            headers={
                "Authorization": f"Bearer {first_token}",
                "X-Organization-Id": second_org["id"],
            },
        )
        assert cross_tenant.status_code == 403

        authorized = client.get(
            "/facilities",
            headers={
                "Authorization": f"Bearer {first_token}",
                "X-Organization-Id": first_org["id"],
            },
        )
        assert authorized.status_code == 200

        assert client.get("/organizations").status_code == 401
        visible_orgs = client.get(
            "/organizations", headers={"Authorization": f"Bearer {first_token}"}
        )
        assert visible_orgs.status_code == 200
        assert [item["id"] for item in visible_orgs.json()] == [first_org["id"]]

        edge = client.post(
            "/edge-devices",
            headers={"Authorization": f"Bearer {first_token}"},
            params={"name": "edge-a", "device_type": "cpu"},
        )
        assert edge.status_code == 200, edge.text
        edge_id = edge.json()["id"]
        payload = {"result": {"sequence": 1}}
        mismatch = client.post(
            f"/edge-devices/{edge_id}/sync",
            headers={"Authorization": f"Bearer {first_token}"},
            json={
                "event_id": "sync-mismatch",
                "edge_device_id": "another-device",
                "sequence": 1,
                "payload": payload,
                "checksum": checksum_payload(payload),
            },
        )
        assert mismatch.status_code == 400
        bad_checksum = client.post(
            f"/edge-devices/{edge_id}/sync",
            headers={"Authorization": f"Bearer {first_token}"},
            json={
                "event_id": "sync-bad-checksum",
                "edge_device_id": edge_id,
                "sequence": 1,
                "payload": payload,
                "checksum": "0" * 64,
            },
        )
        assert bad_checksum.status_code == 400
        accepted = client.post(
            f"/edge-devices/{edge_id}/sync",
            headers={"Authorization": f"Bearer {first_token}"},
            json={
                "event_id": "sync-valid",
                "edge_device_id": edge_id,
                "sequence": 1,
                "payload": payload,
                "checksum": checksum_payload(payload),
            },
        )
        assert accepted.status_code == 200, accepted.text
        assert accepted.json()["status"] == "accepted"
    finally:
        app.dependency_overrides.clear()
