"""Route tests for GET /api/v1/optimizer/* (T2.1)."""

from fastapi.testclient import TestClient


class TestFindingsRoute:
    def test_returns_all_findings_with_separate_totals(self, client: TestClient) -> None:
        response = client.get("/api/v1/optimizer/findings")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["metadata"]["data_source"] == "synthetic"

        data = body["data"]
        assert data["finding_count"] == 2
        assert data["total_monthly_savings_usd"] > 0
        assert data["total_one_time_savings_usd"] > 0
        types = sorted(f["finding_type"] for f in data["findings"])
        assert types == ["spike", "underutilized"]

    def test_finding_type_filter_returns_only_spikes(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/optimizer/findings", params={"finding_type": "spike"}
        ).json()["data"]
        assert data["finding_count"] == 1
        assert data["findings"][0]["finding_type"] == "spike"
        assert data["findings"][0]["savings_type"] == "one_time"

    def test_finding_type_filter_returns_only_underutilized(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/optimizer/findings", params={"finding_type": "underutilized"}
        ).json()["data"]
        assert data["finding_count"] == 1
        assert data["findings"][0]["finding_type"] == "underutilized"
        assert data["findings"][0]["savings_type"] == "monthly"

    def test_min_savings_filter_removes_all_findings_when_high(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/optimizer/findings", params={"min_savings_usd": 50}
        ).json()["data"]
        assert data["finding_count"] == 0
        assert data["findings"] == []

    def test_invalid_finding_type_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/optimizer/findings", params={"finding_type": "idle"}
        )
        assert response.status_code == 422
        assert response.json()["success"] is False

    def test_negative_min_savings_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/optimizer/findings", params={"min_savings_usd": -1}
        )
        assert response.status_code == 422


class TestRecommendationsRoute:
    def test_returns_recommendations_with_basis_and_steps(self, client: TestClient) -> None:
        response = client.get("/api/v1/optimizer/recommendations")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["metadata"]["data_source"] == "synthetic"

        data = body["data"]
        assert data["recommendation_count"] >= 1
        for recommendation in data["recommendations"]:
            assert recommendation["action_steps"]
            assert recommendation["calculation_basis"]
            assert recommendation["savings_type"] in ("monthly", "one_time")

    def test_recommendations_sorted_by_savings_descending(self, client: TestClient) -> None:
        data = client.get("/api/v1/optimizer/recommendations").json()["data"]
        savings = [r["estimated_savings_usd"] for r in data["recommendations"]]
        assert savings == sorted(savings, reverse=True)

    def test_totals_are_reported_per_savings_category(self, client: TestClient) -> None:
        data = client.get("/api/v1/optimizer/recommendations").json()["data"]
        monthly = sum(
            r["estimated_savings_usd"]
            for r in data["recommendations"]
            if r["savings_type"] == "monthly"
        )
        one_time = sum(
            r["estimated_savings_usd"]
            for r in data["recommendations"]
            if r["savings_type"] == "one_time"
        )
        assert data["total_monthly_savings_usd"] == round(monthly, 2)
        assert data["total_one_time_savings_usd"] == round(one_time, 2)

    def test_limit_truncates_results(self, client: TestClient) -> None:
        data = client.get(
            "/api/v1/optimizer/recommendations", params={"limit": 1}
        ).json()["data"]
        assert data["recommendation_count"] == 1
        assert len(data["recommendations"]) == 1

    def test_limit_below_minimum_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/optimizer/recommendations", params={"limit": 0}
        )
        assert response.status_code == 422

    def test_limit_above_maximum_is_rejected(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/optimizer/recommendations", params={"limit": 51}
        )
        assert response.status_code == 422
