"""Route tests for the estimator endpoints (T3.1)."""

from fastapi.testclient import TestClient

EC2_BODY = {
    "kind": "ec2",
    "instance_type": "t3.medium",
    "monthly_running_hours": 730.0,
    "instance_count": 2,
    "storage_gb": 100.0,
    "data_transfer_out_gb": 50.0,
}

LAMBDA_BODY = {
    "kind": "lambda",
    "monthly_invocations": 1_000_000,
    "memory_mb": 512,
    "average_duration_ms": 200.0,
}

S3_BODY = {"kind": "s3", "storage_class": "standard", "storage_gb": 100.0}

RDS_BODY = {
    "kind": "rds",
    "instance_class": "db.t3.medium",
    "monthly_running_hours": 730.0,
    "instance_count": 1,
    "storage_gb": 50.0,
}


def compare_body(**overrides):
    body = {
        "alternatives": [
            {**EC2_BODY, "instance_count": 1, "storage_gb": 0.0,
             "data_transfer_out_gb": 0.0, "name": "EC2 baseline"},
            {**LAMBDA_BODY, "name": "Lambda target"},
        ],
        "migration_one_time_usd": 500.0,
    }
    body.update(overrides)
    return body


class TestEstimateRoute:
    def test_ec2_estimate_returns_envelope_with_amounts(self, client: TestClient) -> None:
        response = client.post("/api/v1/estimator/estimate", json=EC2_BODY)
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["metadata"]["data_source"] == "synthetic"
        data = body["data"]
        assert data["kind"] == "ec2"
        assert data["monthly_recurring_usd"] == 82.49
        assert data["annual_recurring_usd"] == 989.87
        assert data["one_time_usd"] == 0.0
        assert data["first_year_total_usd"] == 989.87
        assert {entry["item"] for entry in data["cost_breakdown"]} == {
            "Compute", "Storage (EBS gp3)", "Data transfer out",
        }
        assert data["pricing_sources"] == [
            "ec2_pricing v1.0.0 — illustrative demo values"
        ]
        assert "not official AWS prices" in data["disclaimer"]
        assert data["currency"] == "USD"
        assert data["region"] == "ap-south-1"

    def test_lambda_estimate_returns_expected_amount(self, client: TestClient) -> None:
        response = client.post("/api/v1/estimator/estimate", json=LAMBDA_BODY)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["kind"] == "lambda"
        assert data["monthly_recurring_usd"] == 1.87
        assert data["annual_recurring_usd"] == round(1.86667 * 12, 2)

    def test_s3_estimate_returns_expected_amount(self, client: TestClient) -> None:
        response = client.post("/api/v1/estimator/estimate", json=S3_BODY)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["kind"] == "s3"
        assert data["monthly_recurring_usd"] == 2.50
        assert data["annual_recurring_usd"] == 30.00

    def test_rds_estimate_returns_expected_amount(self, client: TestClient) -> None:
        response = client.post("/api/v1/estimator/estimate", json=RDS_BODY)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["kind"] == "rds"
        assert data["monthly_recurring_usd"] == 64.21

    def test_unsupported_instance_type_returns_422_envelope(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={**EC2_BODY, "instance_type": "c6g.2xlarge"},
        )
        assert response.status_code == 422
        body = response.json()
        assert body["success"] is False
        assert body["error"]["code"] == "UNSUPPORTED_CONFIGURATION"
        assert "t3.medium" in body["error"]["message"]

    def test_unsupported_memory_returns_422_envelope(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={**LAMBDA_BODY, "memory_mb": 300},
        )
        assert response.status_code == 422
        body = response.json()
        assert body["success"] is False
        assert body["error"]["code"] == "UNSUPPORTED_CONFIGURATION"

    def test_unsupported_storage_class_returns_422_envelope(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={**S3_BODY, "storage_class": "glacier_deep"},
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "UNSUPPORTED_CONFIGURATION"

    def test_invalid_hours_returns_422_envelope(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={**EC2_BODY, "monthly_running_hours": 0},
        )
        assert response.status_code == 422
        body = response.json()
        assert body["success"] is False
        assert body["error"]["code"] == "VALIDATION_ERROR"

    def test_negative_storage_returns_422(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={**S3_BODY, "storage_gb": -1.0},
        )
        assert response.status_code == 422

    def test_unknown_kind_returns_422(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/estimator/estimate",
            json={"kind": "fargate", "vcpu": 1},
        )
        assert response.status_code == 422


class TestCompareRoute:
    def test_comparison_returns_savings_and_break_even(self, client: TestClient) -> None:
        response = client.post("/api/v1/estimator/compare", json=compare_body())
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["metadata"]["data_source"] == "synthetic"
        data = body["data"]
        assert data["baseline_name"] == "EC2 baseline"
        assert data["target_name"] == "Lambda target"
        assert data["lower_cost_alternative"] == "Lambda target"
        assert data["monthly_savings_usd"] == round(33.872 - 1.86667, 2)
        assert data["break_even_months"] == round(500 / (33.872 - 1.86667), 2)
        assert data["break_even_status"] == "achieves_savings"
        assert data["migration_one_time_usd"] == 500.0
        assert len(data["alternatives"]) == 2
        assert data["disclaimer"]

    def test_zero_savings_comparison_returns_null_break_even(self, client: TestClient) -> None:
        body = compare_body(
            alternatives=[
                {**EC2_BODY, "name": "A"},
                {**EC2_BODY, "name": "B"},
            ],
            migration_one_time_usd=100.0,
        )
        response = client.post("/api/v1/estimator/compare", json=body)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["break_even_months"] is None
        assert data["break_even_status"] == "no_recurring_savings"

    def test_comparison_with_one_alternative_is_rejected(self, client: TestClient) -> None:
        body = compare_body(alternatives=[{**EC2_BODY, "name": "only"}])
        response = client.post("/api/v1/estimator/compare", json=body)
        assert response.status_code == 422
        assert response.json()["success"] is False

    def test_comparison_with_unsupported_target_is_rejected(self, client: TestClient) -> None:
        body = compare_body(
            alternatives=[
                {**EC2_BODY, "name": "EC2"},
                {**LAMBDA_BODY, "memory_mb": 300, "name": "Lambda"},
            ]
        )
        response = client.post("/api/v1/estimator/compare", json=body)
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "UNSUPPORTED_CONFIGURATION"

    def test_negative_migration_cost_is_rejected(self, client: TestClient) -> None:
        body = compare_body(migration_one_time_usd=-5.0)
        response = client.post("/api/v1/estimator/compare", json=body)
        assert response.status_code == 422


class TestArchitecturesRoute:
    def test_lists_catalog_backed_options(self, client: TestClient) -> None:
        response = client.get("/api/v1/estimator/architectures")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["metadata"]["data_source"] == "synthetic"
        data = body["data"]
        options = data["options"]
        assert set(options) == {"ec2", "lambda", "s3", "rds"}
        assert set(options["ec2"]["instance_types"]) == {
            "t3.micro", "t3.small", "t3.medium", "t3.large", "m5.large",
        }
        assert [m["memory_mb"] for m in options["lambda"]["memory_options"]] == [
            128, 512, 1024, 2048,
        ]
        assert {c["class_id"] for c in options["s3"]["storage_classes"]} == {
            "standard", "intelligent_tiering", "standard_ia",
            "glacier_instant", "glacier_flexible", "glacier_deep_archive",
        }
        assert set(options["rds"]["instance_classes"]) == {
            "db.t3.micro", "db.t3.medium", "db.m5.large",
        }
        assert data["currency"] == "USD"
        assert data["region"] == "ap-south-1"
        assert len(data["pricing_sources"]) == 4
        assert "not official AWS prices" in data["disclaimer"]
