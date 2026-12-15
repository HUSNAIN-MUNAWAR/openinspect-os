from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from openinspect_api.database import Base, get_db
from openinspect_api.main import app


def test_report_type_cannot_escape_report_directory(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'report-security.db'}")
    session_local = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)

    def override_db():
        with session_local() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        organization = client.post("/organizations", json={"name": "Report Security Org"}).json()
        registered = client.post(
            "/auth/register",
            json={
                "organization_id": organization["id"],
                "email": "report-security@example.com",
                "password": "correct-horse-battery-staple",
                "full_name": "Report Security Inspector",
                "role": "inspector",
            },
        )
        assert registered.status_code == 200, registered.text
        token_response = client.post(
            "/auth/token",
            json={
                "email": "report-security@example.com",
                "password": "correct-horse-battery-staple",
            },
        )
        assert token_response.status_code == 200, token_response.text
        headers = {"Authorization": f"Bearer {token_response.json()['access_token']}"}

        facility = client.post(
            "/facilities",
            headers=headers,
            json={"name": "Report Security Facility"},
        )
        assert facility.status_code == 200, facility.text
        facility_id = facility.json()["id"]
        asset = client.post(
            "/assets",
            headers=headers,
            json={
                "facility_id": facility_id,
                "name": "Report Security Asset",
                "asset_type": "pipeline",
            },
        )
        assert asset.status_code == 200, asset.text
        mission = client.post(
            "/missions",
            headers=headers,
            json={
                "facility_id": facility_id,
                "asset_id": asset.json()["id"],
                "name": "Report Security Mission",
                "mission_type": "pipeline",
            },
        )
        assert mission.status_code == 200, mission.text

        response = client.post(
            f"/missions/{mission.json()['id']}/reports",
            headers=headers,
            params={"report_type": "../../outside"},
        )

        assert response.status_code == 422
        assert "report_type" in response.text
    finally:
        app.dependency_overrides.clear()
