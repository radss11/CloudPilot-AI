"""Route tests for GET /api/v1/dashboard/* (T2.1)."""

from fastapi.testclient import TestClient


class TestDashboardSummaryRoute:
    def test_returns_200_with_envelope(self, client: TestClient) -> None:
        response = client.get("/api/v1/dashboard/summary")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert "data" in body
        assert body["metadata"]["data_source"] == "synthetic"

    def test_payload_contains_months_and_findings_summary(self, client: TestClient) -> None:
        data = client.get("/api/v1/dashboard/summary").json()["data"]
        assert data["current_month"]["month"] == "2024-09"
        assert data["previous_month"]["month"] == "2024-08"
        assert data["comparison_day_window"] == 28
        summary = data["findings_summary"]
        assert summary["underutilized_count"] == 1
        assert summary["spike_count"] == 1
        assert summary["total_monthly_savings_usd"] > 0
        assert summary["total_one_time_savings_usd"] > 0


class TestSpendingHistoryRoute:
    def test_returns_monthly_and_daily_series(self, client: TestClient) -> None:
        response = client.get("/api/v1/dashboard/spending-history")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["months_returned"] == 3
        assert [m["month"] for m in data["months"]] == [
            "2024-07", "2024-08", "2024-09",
        ]
        assert len(data["daily_totals"]) == 90

    def test_months_query_limits_returned_months(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/dashboard/spending-history", params={"months": 1}
        ).json()["data"]
        assert data["months_returned"] == 1
        assert data["months"][0]["month"] == "2024-09"

    def test_months_below_minimum_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/dashboard/spending-history", params={"months": 0}
        )
        assert response.status_code == 422
        assert response.json()["success"] is False

    def test_months_above_maximum_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/dashboard/spending-history", params={"months": 25}
        )
        assert response.status_code == 422


class TestServiceBreakdownRoute:
    def test_defaults_to_latest_month(self, client: TestClient) -> None:
        response = client.get("/api/v1/dashboard/service-breakdown")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["month"] == "2024-09"
        assert data["total_spend_usd"] > 0
        services = {entry["service"] for entry in data["services"]}
        assert services == {"ec2", "rds", "s3", "lambda"}

    def test_explicit_month_is_honoured(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/dashboard/service-breakdown", params={"month": "2024-08"}
        ).json()["data"]
        assert data["month"] == "2024-08"
        assert data["day_window"] == 31

    def test_month_without_data_returns_empty_breakdown(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/dashboard/service-breakdown", params={"month": "2024-01"}
        ).json()["data"]
        assert data["total_spend_usd"] == 0.0
        assert data["services"] == []

    def test_invalid_month_format_is_rejected(self, client: TestClient) -> None:
        for bad_month in ("2024-13", "24-01", "august"):
            response = client.get(
                "/api/v1/dashboard/service-breakdown", params={"month": bad_month}
            )
            assert response.status_code == 422, bad_month
