"""
Tests for T1.3 — Synthetic dataset files and data loader.

Validates:
- All dataset files contain valid JSON.
- The loader reads each file successfully.
- Missing files and invalid JSON produce clear errors.
- The demo account and resources are present and consistent.
- Resource IDs referenced in billing and utilization exist in resources.
- The billing history covers the expected 90-day period.
- Cost values are non-negative.
- The underutilized resource has consistently low CPU.
- The spike days have elevated billing.
- Repeated loading produces identical data.
"""

import json
import tempfile
from pathlib import Path

import pytest

from data.loader import (
    _read_json,
    load_account,
    load_billing,
    load_dataset,
    load_pricing,
    load_resources,
    load_utilization,
)

# ── Loader error handling ──────────────────────────────────────────────────────

class TestLoaderErrors:
    """Loader must raise clear errors for bad inputs."""

    def test_missing_file_raises_file_not_found(self) -> None:
        """FileNotFoundError for a file that does not exist."""
        with pytest.raises(FileNotFoundError, match="Data file not found"):
            load_dataset("does_not_exist.json")

    def test_invalid_json_raises_value_error(self) -> None:
        """ValueError for a file with malformed JSON."""
        with tempfile.NamedTemporaryFile(
            suffix=".json", mode="w", delete=False, encoding="utf-8"
        ) as f:
            f.write("{ this is not valid json }")
            tmp_path = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Invalid JSON"):
                _read_json(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_missing_pricing_file_raises_file_not_found(self) -> None:
        """FileNotFoundError for a missing pricing catalog file."""
        with pytest.raises(FileNotFoundError):
            load_pricing("nonexistent_pricing.json")


# ── account.json ──────────────────────────────────────────────────────────────

class TestAccountDataset:
    """account.json structure and content."""

    def test_loads_successfully(self) -> None:
        account = load_account()
        assert account is not None

    def test_is_a_dict(self) -> None:
        account = load_account()
        assert isinstance(account, dict)

    def test_required_fields_present(self) -> None:
        account = load_account()
        for field in ("account_id", "account_name", "provider", "region", "is_synthetic"):
            assert field in account, f"account.json missing field: {field}"

    def test_account_id_is_demo(self) -> None:
        account = load_account()
        assert account["account_id"] == "acc_demo_001"

    def test_provider_is_aws(self) -> None:
        account = load_account()
        assert account["provider"] == "aws"

    def test_region_is_ap_south_1(self) -> None:
        account = load_account()
        assert account["region"] == "ap-south-1"

    def test_is_synthetic_true(self) -> None:
        account = load_account()
        assert account["is_synthetic"] is True

    def test_repeated_load_returns_same_data(self) -> None:
        a1 = load_account()
        a2 = load_account()
        assert a1 == a2


# ── resources.json ────────────────────────────────────────────────────────────

class TestResourcesDataset:
    """resources.json structure and content."""

    def test_loads_successfully(self) -> None:
        resources = load_resources()
        assert resources is not None

    def test_is_a_list(self) -> None:
        assert isinstance(load_resources(), list)

    def test_has_between_5_and_10_resources(self) -> None:
        count = len(load_resources())
        assert 5 <= count <= 10, f"Expected 5–10 resources, got {count}"

    def test_each_resource_has_required_fields(self) -> None:
        required = {"resource_id", "account_id", "name", "service", "type",
                    "region", "monthly_cost_usd", "is_synthetic"}
        for r in load_resources():
            missing = required - r.keys()
            assert not missing, f"Resource {r.get('resource_id')} missing fields: {missing}"

    def test_all_resources_belong_to_demo_account(self) -> None:
        for r in load_resources():
            assert r["account_id"] == "acc_demo_001"

    def test_all_monthly_costs_are_positive(self) -> None:
        for r in load_resources():
            assert r["monthly_cost_usd"] > 0, f"{r['resource_id']} cost must be positive"

    def test_resource_ids_are_unique(self) -> None:
        ids = [r["resource_id"] for r in load_resources()]
        assert len(ids) == len(set(ids)), "Duplicate resource_ids found"

    def test_services_are_valid(self) -> None:
        valid = {"ec2", "rds", "s3", "lambda", "elasticache", "elb", "cloudfront"}
        for r in load_resources():
            assert r["service"] in valid, f"Unknown service: {r['service']}"

    def test_includes_ec2_resources(self) -> None:
        services = {r["service"] for r in load_resources()}
        assert "ec2" in services

    def test_includes_rds_resources(self) -> None:
        services = {r["service"] for r in load_resources()}
        assert "rds" in services

    def test_includes_s3_resources(self) -> None:
        services = {r["service"] for r in load_resources()}
        assert "s3" in services

    def test_all_is_synthetic_true(self) -> None:
        for r in load_resources():
            assert r["is_synthetic"] is True


# ── billing.json ──────────────────────────────────────────────────────────────

class TestBillingDataset:
    """billing.json structure, date range, and patterns."""

    def test_loads_successfully(self) -> None:
        assert load_billing() is not None

    def test_is_a_list(self) -> None:
        assert isinstance(load_billing(), list)

    def test_has_records(self) -> None:
        assert len(load_billing()) > 0

    def test_each_record_has_required_fields(self) -> None:
        required = {"billing_id", "account_id", "resource_id", "service",
                    "date", "amount_usd", "is_synthetic"}
        for rec in load_billing():
            missing = required - rec.keys()
            assert not missing, f"Billing record {rec.get('billing_id')} missing: {missing}"

    def test_all_amounts_are_non_negative(self) -> None:
        for rec in load_billing():
            assert rec["amount_usd"] >= 0, f"{rec['billing_id']} amount must be >= 0"

    def test_billing_ids_are_unique(self) -> None:
        ids = [r["billing_id"] for r in load_billing()]
        assert len(ids) == len(set(ids)), "Duplicate billing_ids found"

    def test_covers_at_least_60_days(self) -> None:
        """History must cover enough days for trend analysis."""
        dates = {rec["date"] for rec in load_billing()}
        assert len(dates) >= 60, f"Expected ≥60 distinct dates, got {len(dates)}"

    def test_dates_start_at_2024_07_01(self) -> None:
        dates = sorted({rec["date"] for rec in load_billing()})
        assert dates[0] == "2024-07-01"

    def test_dates_end_at_2024_09_28(self) -> None:
        dates = sorted({rec["date"] for rec in load_billing()})
        assert dates[-1] == "2024-09-28"

    def test_resource_ids_in_billing_exist_in_resources(self) -> None:
        """Every resource_id in billing must exist in resources.json."""
        resource_ids = {r["resource_id"] for r in load_resources()}
        for rec in load_billing():
            assert rec["resource_id"] in resource_ids, (
                f"billing record {rec['billing_id']} references unknown "
                f"resource_id: {rec['resource_id']}"
            )

    def test_account_ids_match_demo_account(self) -> None:
        for rec in load_billing():
            assert rec["account_id"] == "acc_demo_001"

    def test_spike_exists_on_ec2_prod(self) -> None:
        """EC2 prod must have at least one day with cost > 2× its own daily average."""
        ec2_prod = [
            r for r in load_billing()
            if r["resource_id"] == "res_ec2_web_prod"
        ]
        assert ec2_prod, "No billing records found for res_ec2_web_prod"
        avg = sum(r["amount_usd"] for r in ec2_prod) / len(ec2_prod)
        spikes = [r for r in ec2_prod if r["amount_usd"] > avg * 2]
        assert len(spikes) >= 1, (
            f"Expected at least one spike day for res_ec2_web_prod "
            f"(> 2× avg of ${avg:.4f}). Max found: "
            f"${max(r['amount_usd'] for r in ec2_prod):.4f}"
        )

    def test_all_is_synthetic_true(self) -> None:
        for rec in load_billing():
            assert rec["is_synthetic"] is True


# ── utilization.json ──────────────────────────────────────────────────────────

class TestUtilizationDataset:
    """utilization.json structure and patterns."""

    def test_loads_successfully(self) -> None:
        assert load_utilization() is not None

    def test_is_a_list(self) -> None:
        assert isinstance(load_utilization(), list)

    def test_has_records(self) -> None:
        assert len(load_utilization()) > 0

    def test_each_record_has_required_fields(self) -> None:
        required = {"util_id", "account_id", "resource_id", "service", "date", "is_synthetic"}
        for rec in load_utilization():
            missing = required - rec.keys()
            assert not missing, f"Util record {rec.get('util_id')} missing: {missing}"

    def test_resource_ids_in_utilization_exist_in_resources(self) -> None:
        """Every resource_id in utilization must exist in resources.json."""
        resource_ids = {r["resource_id"] for r in load_resources()}
        for rec in load_utilization():
            assert rec["resource_id"] in resource_ids, (
                f"utilization record {rec['util_id']} references unknown "
                f"resource_id: {rec['resource_id']}"
            )

    def test_cpu_values_are_valid_percentages(self) -> None:
        """cpu_percent, when present, must be 0–100."""
        for rec in load_utilization():
            if "cpu_percent" in rec:
                assert 0 <= rec["cpu_percent"] <= 100, (
                    f"{rec['util_id']} cpu_percent out of range: {rec['cpu_percent']}"
                )

    def test_network_values_are_non_negative(self) -> None:
        for rec in load_utilization():
            if "network_in_mbps" in rec:
                assert rec["network_in_mbps"] >= 0

    def test_staging_ec2_avg_cpu_is_below_threshold(self) -> None:
        """web-server-staging must have average CPU < 20% to trigger underutilization."""
        staging = [
            r for r in load_utilization()
            if r["resource_id"] == "res_ec2_web_staging" and "cpu_percent" in r
        ]
        assert staging, "No utilization records found for res_ec2_web_staging"
        avg_cpu = sum(r["cpu_percent"] for r in staging) / len(staging)
        assert avg_cpu < 20.0, (
            f"Staging EC2 avg CPU is {avg_cpu:.1f}% — expected < 20% "
            f"to demonstrate underutilization finding"
        )

    def test_prod_ec2_avg_cpu_is_above_threshold(self) -> None:
        """web-server-prod must have average CPU >= 20% (not flagged as underutilized)."""
        prod = [
            r for r in load_utilization()
            if r["resource_id"] == "res_ec2_web_prod" and "cpu_percent" in r
        ]
        assert prod, "No utilization records found for res_ec2_web_prod"
        avg_cpu = sum(r["cpu_percent"] for r in prod) / len(prod)
        assert avg_cpu >= 20.0, (
            f"Prod EC2 avg CPU is {avg_cpu:.1f}% — expected >= 20%"
        )

    def test_account_ids_match_demo_account(self) -> None:
        for rec in load_utilization():
            assert rec["account_id"] == "acc_demo_001"

    def test_all_is_synthetic_true(self) -> None:
        for rec in load_utilization():
            assert rec["is_synthetic"] is True

    def test_repeated_load_returns_same_data(self) -> None:
        u1 = load_utilization()
        u2 = load_utilization()
        assert u1 == u2


# ── Cross-file consistency ─────────────────────────────────────────────────────

class TestCrossFileConsistency:
    """Data must be internally consistent across files."""

    def test_billing_and_utilization_share_no_mismatched_resource_ids(self) -> None:
        """Every resource_id across both files must exist in resources.json."""
        resource_ids = {r["resource_id"] for r in load_resources()}
        billing_ids = {r["resource_id"] for r in load_billing()}
        util_ids = {r["resource_id"] for r in load_utilization()}

        all_referenced = billing_ids | util_ids
        unknown = all_referenced - resource_ids
        assert not unknown, f"Unknown resource_ids referenced in data: {unknown}"

    def test_all_account_ids_are_consistent(self) -> None:
        """All files must reference the same account_id."""
        account_id = load_account()["account_id"]
        for rec in load_billing():
            assert rec["account_id"] == account_id
        for rec in load_utilization():
            assert rec["account_id"] == account_id
        for r in load_resources():
            assert r["account_id"] == account_id
