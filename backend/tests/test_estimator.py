"""
Service-level tests for T3.1 (app/services/estimator_service.py).

Expected amounts are hand-computed from the static pricing catalogs
(region ap-south-1, USD, illustrative values):

- EC2 t3.medium hourly 0.0464; gp3 0.0928/GB-month; egress 0.1093/GB.
- Lambda compute 0.0000166667 USD/GB-second; requests 0.20 per million.
- S3 Standard 0.025/GB-month; Glacier Deep Archive 0.002/GB-month.
- RDS db.t3.medium hourly 0.0785; gp2 0.138/GB-month.

All money assertions compare against the cent-rounded presentation values produced
by the service (Decimal internally, rounding only for presentation).
"""

import pytest
from pydantic import ValidationError

from app.services import estimator_service
from app.schemas.estimator import (
    CompareRequest,
    Ec2Input,
    LambdaInput,
    RdsInput,
    S3Input,
)


def ec2_input(**overrides):
    base = dict(
        kind="ec2",
        instance_type="t3.medium",
        monthly_running_hours=730.0,
        instance_count=2,
        storage_gb=100.0,
        data_transfer_out_gb=50.0,
    )
    base.update(overrides)
    return Ec2Input(**base)


def lambda_input(**overrides):
    base = dict(
        kind="lambda",
        monthly_invocations=1_000_000,
        memory_mb=512,
        average_duration_ms=200.0,
    )
    base.update(overrides)
    return LambdaInput(**base)


def s3_input(**overrides):
    base = dict(kind="s3", storage_class="standard", storage_gb=100.0)
    base.update(overrides)
    return S3Input(**base)


def rds_input(**overrides):
    base = dict(
        kind="rds",
        instance_class="db.t3.medium",
        monthly_running_hours=730.0,
        instance_count=1,
        storage_gb=50.0,
    )
    base.update(overrides)
    return RdsInput(**base)


# ── EC2 ─────────────────────────────────────────────────────────────────────────

class TestEc2Estimation:
    def test_known_monthly_and_annual_amounts(self) -> None:
        # compute 730 × 2 × 0.0464 = 67.744; storage 100 × 0.0928 = 9.28;
        # transfer 50 × 0.1093 = 5.465; recurring = 82.489 → 82.49
        result, _, _ = estimator_service.estimate_ec2(ec2_input())
        assert result["monthly_recurring_usd"] == 82.49
        assert result["annual_recurring_usd"] == round(82.489 * 12, 2)  # 989.87
        assert result["one_time_usd"] == 0.0
        assert result["first_year_total_usd"] == round(82.489 * 12, 2)

    def test_breakdown_lists_compute_storage_and_transfer(self) -> None:
        result, _, _ = estimator_service.estimate_ec2(ec2_input())
        items = {entry["item"]: entry for entry in result["cost_breakdown"]}
        assert set(items) == {"Compute", "Storage (EBS gp3)", "Data transfer out"}
        assert items["Compute"]["monthly_usd"] == 67.74
        assert items["Storage (EBS gp3)"]["monthly_usd"] == 9.28
        assert items["Data transfer out"]["monthly_usd"] == 5.47
        assert "0.0464" in items["Compute"]["detail"]

    def test_unsupported_instance_type_raises_with_supported_list(self) -> None:
        with pytest.raises(ValueError, match="Unsupported EC2 instance type 'c6g.2xlarge'"):
            estimator_service.estimate_ec2(ec2_input(instance_type="c6g.2xlarge"))

    def test_metadata_fields_are_present(self) -> None:
        result, _, _ = estimator_service.estimate_ec2(ec2_input())
        assert result["currency"] == "USD"
        assert result["region"] == "ap-south-1"
        assert result["pricing_sources"] == [
            "ec2_pricing v1.0.0 — illustrative demo values"
        ]
        assert "not official AWS prices" in result["disclaimer"]
        assert result["assumptions"]

    def test_input_validation_rejects_invalid_hours_and_counts(self) -> None:
        with pytest.raises(ValidationError):
            ec2_input(monthly_running_hours=800.0)  # above the 744-hour ceiling
        with pytest.raises(ValidationError):
            ec2_input(monthly_running_hours=0)
        with pytest.raises(ValidationError):
            ec2_input(instance_count=0)
        with pytest.raises(ValidationError):
            ec2_input(storage_gb=-1.0)

    def test_extras_stay_separate_from_primary_estimate(self) -> None:
        model = ec2_input(extra_monthly_usd=10.0, extra_one_time_usd=100.0)
        result, recurring, one_time = estimator_service.estimate_ec2(model)
        # Primary recurring is unchanged; extras add on top and are reported apart.
        assert result["monthly_recurring_usd"] == 92.49  # 82.489 + 10
        assert result["one_time_usd"] == 100.0
        assert float(recurring) == pytest.approx(92.489, abs=1e-6)
        assert one_time == 100.0
        items = {entry["item"]: entry for entry in result["cost_breakdown"]}
        assert "Additional recurring cost" in items
        assert any("one-time supporting cost" in a.lower() for a in result["assumptions"])


# ── Lambda ─────────────────────────────────────────────────────────────────────

class TestLambdaEstimation:
    def test_known_monthly_amount_with_ms_to_s_conversion(self) -> None:
        # gb_seconds = 1,000,000 × 0.2 s × 0.5 GB = 100,000;
        # compute = 100,000 × 0.0000166667 = 1.66667; requests = 1 × 0.20;
        # recurring = 1.86667 → 1.87
        result, recurring, _ = estimator_service.estimate_lambda(lambda_input())
        assert result["monthly_recurring_usd"] == 1.87
        assert result["annual_recurring_usd"] == round(1.86667 * 12, 2)
        assert float(recurring) == pytest.approx(1.86667, abs=1e-4)

    def test_breakdown_documents_units(self) -> None:
        result, _, _ = estimator_service.estimate_lambda(lambda_input())
        items = {entry["item"]: entry for entry in result["cost_breakdown"]}
        assert items["Compute"]["monthly_usd"] == 1.67
        assert items["Requests"]["monthly_usd"] == 0.20
        assert "GB-seconds" in items["Compute"]["detail"]

    def test_unsupported_memory_configuration_raises(self) -> None:
        with pytest.raises(ValueError, match="Unsupported Lambda memory configuration"):
            estimator_service.estimate_lambda(lambda_input(memory_mb=300))

    def test_input_validation_rejects_invalid_durations_and_counts(self) -> None:
        with pytest.raises(ValidationError):
            lambda_input(average_duration_ms=0)
        with pytest.raises(ValidationError):
            lambda_input(average_duration_ms=1_000_000)  # above the 900,000 ms ceiling
        with pytest.raises(ValidationError):
            lambda_input(monthly_invocations=0)
        with pytest.raises(ValidationError):
            lambda_input(memory_mb=0)


# ── S3 ─────────────────────────────────────────────────────────────────────────

class TestS3Estimation:
    def test_standard_storage_cost(self) -> None:
        result, recurring, _ = estimator_service.estimate_s3(s3_input())
        assert result["monthly_recurring_usd"] == 2.50  # 100 GB × 0.025
        assert result["annual_recurring_usd"] == 30.00
        assert float(recurring) == pytest.approx(2.50, abs=1e-9)

    def test_deep_archive_is_cheaper_than_standard(self) -> None:
        archive = estimator_service.estimate_s3(
            s3_input(storage_class="glacier_deep_archive", storage_gb=1000.0)
        )[0]
        assert archive["monthly_recurring_usd"] == 2.00  # 1000 GB × 0.002
        standard = estimator_service.estimate_s3(
            s3_input(storage_class="standard", storage_gb=1000.0)
        )[0]
        assert standard["monthly_recurring_usd"] == 25.00

    def test_unsupported_storage_class_raises_with_supported_ids(self) -> None:
        with pytest.raises(ValueError, match="Unsupported S3 storage class 'glacier_deep'"):
            estimator_service.estimate_s3(s3_input(storage_class="glacier_deep"))

    def test_assumptions_document_excluded_charges(self) -> None:
        result, _, _ = estimator_service.estimate_s3(s3_input())
        joined = " ".join(result["assumptions"]).lower()
        assert "request charges" in joined
        assert "retrieval fees" in joined
        assert "excluded" in joined

    def test_input_validation_rejects_negative_storage(self) -> None:
        with pytest.raises(ValidationError):
            s3_input(storage_gb=-5.0)


# ── RDS ────────────────────────────────────────────────────────────────────────

class TestRdsEstimation:
    def test_known_monthly_amount(self) -> None:
        # compute 730 × 0.0785 = 57.305; storage 50 × 0.138 = 6.90;
        # recurring = 64.205 → 64.21
        result, recurring, _ = estimator_service.estimate_rds(rds_input())
        assert result["monthly_recurring_usd"] == 64.21
        assert result["annual_recurring_usd"] == round(64.205 * 12, 2)
        assert float(recurring) == pytest.approx(64.205, abs=1e-6)

    def test_unsupported_instance_class_raises(self) -> None:
        with pytest.raises(ValueError, match="Unsupported RDS instance class"):
            estimator_service.estimate_rds(rds_input(instance_class="db.r6g.xlarge"))

    def test_assumptions_document_single_az_and_exclusions(self) -> None:
        result, _, _ = estimator_service.estimate_rds(rds_input())
        joined = " ".join(result["assumptions"]).lower()
        assert "single-az" in joined
        assert "multi-az" in joined
        assert "excluded" in joined

    def test_input_validation_rejects_invalid_hours(self) -> None:
        with pytest.raises(ValidationError):
            rds_input(monthly_running_hours=1000.0)


# ── Dispatch ────────────────────────────────────────────────────────────────────

class TestEstimateDispatch:
    @pytest.mark.parametrize(
        ("model", "kind"),
        [
            (ec2_input(), "ec2"),
            (lambda_input(), "lambda"),
            (s3_input(), "s3"),
            (rds_input(), "rds"),
        ],
    )
    def test_dispatch_returns_matching_kind_and_name(self, model, kind) -> None:
        result = estimator_service.estimate_any(model)
        assert result["kind"] == kind
        assert result["name"]
        assert result["label"]
        assert result["disclaimer"]


# ── Comparison ─────────────────────────────────────────────────────────────────

def compare_request(baseline, target, migration=0.0):
    return CompareRequest(
        alternatives=[baseline, target],
        migration_one_time_usd=migration,
    )


class TestComparison:
    def test_baseline_ec2_vs_target_lambda_with_migration(self) -> None:
        baseline = ec2_input(
            instance_count=1,
            storage_gb=0.0,
            data_transfer_out_gb=0.0,
            name="EC2 baseline",
        )
        target = lambda_input(name="Lambda target")
        payload = estimator_service.compare_alternatives(
            [baseline, target], migration_one_time_usd=500.0
        )
        # EC2 recurring = 730 × 0.0464 = 33.872; Lambda recurring = 1.86667.
        assert payload["baseline_name"] == "EC2 baseline"
        assert payload["target_name"] == "Lambda target"
        assert payload["monthly_difference_usd"] == round(1.86667 - 33.872, 2)  # −32.01
        assert payload["monthly_savings_usd"] == round(33.872 - 1.86667, 2)  # 32.01
        assert payload["annual_savings_usd"] == round((33.872 - 1.86667) * 12, 2)
        assert payload["lower_cost_alternative"] == "Lambda target"
        assert payload["migration_one_time_usd"] == 500.0
        assert payload["break_even_status"] == "achieves_savings"
        assert payload["break_even_months"] == round(500 / (33.872 - 1.86667), 2)
        assert payload["target_first_year_with_migration_usd"] == round(
            1.86667 * 12 + 500.0, 2
        )
        assert len(payload["alternatives"]) == 2
        assert {a["kind"] for a in payload["alternatives"]} == {"ec2", "lambda"}
        assert payload["percent_difference"] == round(
            (1.86667 - 33.872) / 33.872 * 100, 2
        )
        assert payload["pricing_sources"] == sorted(
            {
                "ec2_pricing v1.0.0 — illustrative demo values",
                "lambda_pricing v1.0.0 — illustrative demo values",
            }
        )

    def test_zero_savings_returns_null_break_even(self) -> None:
        payload = estimator_service.compare_alternatives(
            [ec2_input(name="A"), ec2_input(name="B")], migration_one_time_usd=100.0
        )
        assert payload["monthly_difference_usd"] == 0.0
        assert payload["monthly_savings_usd"] == 0.0
        assert payload["annual_savings_usd"] == 0.0
        assert payload["break_even_months"] is None
        assert payload["break_even_status"] == "no_recurring_savings"
        assert payload["break_even_note"]
        assert payload["lower_cost_alternative"] == "A"

    def test_negative_savings_returns_null_break_even(self) -> None:
        # Cheap Lambda baseline vs expensive EC2 target: the target costs more.
        payload = estimator_service.compare_alternatives(
            [lambda_input(name="Lambda baseline"), ec2_input(name="EC2 target")],
            migration_one_time_usd=250.0,
        )
        assert payload["monthly_savings_usd"] < 0
        assert payload["monthly_difference_usd"] > 0
        assert payload["break_even_months"] is None
        assert payload["break_even_status"] == "no_recurring_savings"
        assert "increases the recurring monthly cost" in payload["break_even_note"]
        assert payload["lower_cost_alternative"] == "Lambda baseline"

    def test_zero_migration_cost_with_savings_reports_immediate_break_even(self) -> None:
        payload = estimator_service.compare_alternatives(
            [ec2_input(name="EC2"), lambda_input(name="Lambda")],
            migration_one_time_usd=0.0,
        )
        assert payload["break_even_months"] == 0.0
        assert payload["break_even_status"] == "achieves_savings"
        assert "immediately" in payload["break_even_note"]

    def test_comparison_requires_exactly_two_alternatives(self) -> None:
        with pytest.raises(ValidationError):
            CompareRequest(alternatives=[ec2_input()], migration_one_time_usd=0.0)
        with pytest.raises(ValidationError):
            CompareRequest(
                alternatives=[ec2_input(), lambda_input(), s3_input()],
                migration_one_time_usd=0.0,
            )

    def test_negative_migration_cost_is_rejected(self) -> None:
        with pytest.raises(ValidationError):
            compare_request(ec2_input(), lambda_input(), migration=-10.0)


# ── Architecture options ────────────────────────────────────────────────────────

class TestArchitectureOptions:
    def test_lists_all_supported_configurations_from_catalogs(self) -> None:
        payload = estimator_service.get_architecture_options()
        options = payload["options"]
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

    def test_includes_rates_sources_and_disclaimer(self) -> None:
        payload = estimator_service.get_architecture_options()
        assert payload["currency"] == "USD"
        assert payload["region"] == "ap-south-1"
        assert len(payload["pricing_sources"]) == 4
        assert "not official AWS prices" in payload["disclaimer"]
        assert payload["options"]["ec2"]["storage_per_gb_month_usd"] == 0.0928
