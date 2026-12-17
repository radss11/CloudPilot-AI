"""
Tests for GET /api/v1/health

Acceptance criteria from T1.1:
  - Returns HTTP 200.
  - Response body contains "status": "healthy".
  - Response uses the standard API envelope (success, data, metadata).
  - metadata.data_source is present.
"""

from fastapi.testclient import TestClient


class TestHealthEndpoint:
    """Tests for the health check endpoint."""

    def test_health_returns_200(self, client: TestClient) -> None:
        """Health check must return HTTP 200 OK."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    def test_health_status_is_healthy(self, client: TestClient) -> None:
        """data.status must equal 'healthy'."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert body["data"]["status"] == "healthy"

    def test_health_response_envelope_shape(self, client: TestClient) -> None:
        """Response must include the standard envelope keys."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert "success" in body
        assert "data" in body
        assert "metadata" in body

    def test_health_success_flag_is_true(self, client: TestClient) -> None:
        """success must be True on a healthy response."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert body["success"] is True

    def test_health_metadata_has_data_source(self, client: TestClient) -> None:
        """metadata must include a data_source field."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert "data_source" in body["metadata"]

    def test_health_metadata_has_request_id(self, client: TestClient) -> None:
        """metadata must include a request_id for log correlation."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert "request_id" in body["metadata"]
        assert len(body["metadata"]["request_id"]) > 0

    def test_health_metadata_has_timestamp(self, client: TestClient) -> None:
        """metadata must include a timestamp."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert "timestamp" in body["metadata"]

    def test_health_data_source_is_synthetic(self, client: TestClient) -> None:
        """data_source must be 'synthetic' when DATA_SOURCE=synthetic."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert body["metadata"]["data_source"] == "synthetic"

    def test_health_data_contains_version(self, client: TestClient) -> None:
        """data must contain a version string."""
        response = client.get("/api/v1/health")
        body = response.json()
        assert "version" in body["data"]
        assert isinstance(body["data"]["version"], str)
        assert len(body["data"]["version"]) > 0

    def test_health_response_is_json(self, client: TestClient) -> None:
        """Content-Type must be application/json."""
        response = client.get("/api/v1/health")
        assert "application/json" in response.headers["content-type"]
