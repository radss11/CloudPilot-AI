"""
Tests for the pricing catalog JSON files (T1.2).

Validates that all four catalog files:
  - Parse as valid JSON.
  - Contain the required envelope fields.
  - Use consistent region and currency.
  - Have non-negative numeric pricing values.
  - Contain the expected number and types of configurations.
"""

import json
from pathlib import Path

import pytest

# Path to the pricing directory, relative to the backend root.
PRICING_DIR = Path(__file__).parent.parent / "data" / "pricing"

CATALOG_FILES = ["ec2_pricing.json", "lambda_pricing.json", "s3_pricing.json", "rds_pricing.json"]

EXPECTED_REGION = "ap-south-1"
EXPECTED_CURRENCY = "USD"

REQUIRED_ENVELOPE_FIELDS = {"catalog_id", "version", "effective_date", "region", "currency", "disclaimer"}


# ── Helpers ────────────────────────────────────────────────────────────────────

def load_catalog(filename: str) -> dict:
    """Load and return a parsed pricing catalog file."""
    path = PRICING_DIR / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ── Parametrised envelope tests (apply to all four files) ─────────────────────

@pytest.mark.parametrize("filename", CATALOG_FILES)
class TestCatalogEnvelope:
    """Every catalog file must share a consistent envelope structure."""

    def test_file_parses_as_valid_json(self, filename: str) -> None:
        """File must parse without error."""
        catalog = load_catalog(filename)
        assert isinstance(catalog, dict)

    def test_required_envelope_fields_present(self, filename: str) -> None:
        """All required top-level fields must be present."""
        catalog = load_catalog(filename)
        missing = REQUIRED_ENVELOPE_FIELDS - catalog.keys()
        assert not missing, f"{filename} is missing fields: {missing}"

    def test_region_is_ap_south_1(self, filename: str) -> None:
        """Region must be ap-south-1 throughout."""
        catalog = load_catalog(filename)
        assert catalog["region"] == EXPECTED_REGION

    def test_currency_is_usd(self, filename: str) -> None:
        """Currency must be USD throughout."""
        catalog = load_catalog(filename)
        assert catalog["currency"] == EXPECTED_CURRENCY

    def test_version_is_a_string(self, filename: str) -> None:
        """Version must be a non-empty string."""
        catalog = load_catalog(filename)
        assert isinstance(catalog["version"], str)
        assert len(catalog["version"]) > 0

    def test_disclaimer_is_present_and_non_empty(self, filename: str) -> None:
        """Disclaimer must be a non-empty string warning about illustrative prices."""
        catalog = load_catalog(filename)
        assert isinstance(catalog["disclaimer"], str)
        assert len(catalog["disclaimer"]) > 10


# ── EC2 catalog ────────────────────────────────────────────────────────────────

class TestEC2Pricing:
    """EC2 pricing catalog content."""

    def setup_method(self) -> None:
        self.catalog = load_catalog("ec2_pricing.json")

    def test_has_exactly_5_configurations(self) -> None:
        assert len(self.catalog["configurations"]) == 5

    def test_each_configuration_has_required_fields(self) -> None:
        required = {"instance_type", "vcpu", "memory_gb", "hourly_rate_usd"}
        for config in self.catalog["configurations"]:
            missing = required - config.keys()
            assert not missing, f"Config {config.get('instance_type')} missing: {missing}"

    def test_all_hourly_rates_are_positive(self) -> None:
        for config in self.catalog["configurations"]:
            assert config["hourly_rate_usd"] > 0, f"{config['instance_type']} rate must be positive"

    def test_expected_instance_types_present(self) -> None:
        types = {c["instance_type"] for c in self.catalog["configurations"]}
        expected = {"t3.micro", "t3.small", "t3.medium", "t3.large", "m5.large"}
        assert expected == types

    def test_storage_rate_is_positive(self) -> None:
        assert self.catalog["storage_gp3_per_gb_month"] > 0

    def test_data_transfer_rate_is_non_negative(self) -> None:
        assert self.catalog["data_transfer_out_per_gb"] >= 0


# ── Lambda catalog ─────────────────────────────────────────────────────────────

class TestLambdaPricing:
    """Lambda pricing catalog content."""

    def setup_method(self) -> None:
        self.catalog = load_catalog("lambda_pricing.json")

    def test_has_3_to_4_configurations(self) -> None:
        count = len(self.catalog["configurations"])
        assert 3 <= count <= 4, f"Expected 3–4 Lambda configs, got {count}"

    def test_compute_rate_is_positive(self) -> None:
        assert self.catalog["compute_per_gb_second_usd"] > 0

    def test_request_rate_is_positive(self) -> None:
        assert self.catalog["requests_per_million_usd"] > 0

    def test_each_configuration_has_required_fields(self) -> None:
        required = {"memory_mb", "memory_gb"}
        for config in self.catalog["configurations"]:
            missing = required - config.keys()
            assert not missing, f"Config {config.get('memory_mb')}MB missing: {missing}"

    def test_memory_mb_values_are_positive(self) -> None:
        for config in self.catalog["configurations"]:
            assert config["memory_mb"] > 0

    def test_memory_gb_matches_memory_mb(self) -> None:
        """memory_gb must equal memory_mb / 1024."""
        for config in self.catalog["configurations"]:
            expected = config["memory_mb"] / 1024
            assert abs(config["memory_gb"] - expected) < 0.001, (
                f"{config['memory_mb']}MB: memory_gb should be {expected}, got {config['memory_gb']}"
            )

    def test_512mb_config_is_present(self) -> None:
        """512 MB is the standard API config and must be present."""
        mb_values = [c["memory_mb"] for c in self.catalog["configurations"]]
        assert 512 in mb_values


# ── S3 catalog ─────────────────────────────────────────────────────────────────

class TestS3Pricing:
    """S3 pricing catalog content."""

    def setup_method(self) -> None:
        self.catalog = load_catalog("s3_pricing.json")

    def test_has_exactly_6_storage_classes(self) -> None:
        assert len(self.catalog["storage_classes"]) == 6

    def test_each_storage_class_has_required_fields(self) -> None:
        required = {"storage_class", "class_id", "storage_per_gb_month_usd", "retrieval_per_gb_usd"}
        for sc in self.catalog["storage_classes"]:
            missing = required - sc.keys()
            assert not missing, f"Storage class {sc.get('class_id')} missing: {missing}"

    def test_all_storage_rates_are_positive(self) -> None:
        for sc in self.catalog["storage_classes"]:
            assert sc["storage_per_gb_month_usd"] > 0, f"{sc['class_id']} storage rate must be > 0"

    def test_all_retrieval_rates_are_non_negative(self) -> None:
        for sc in self.catalog["storage_classes"]:
            assert sc["retrieval_per_gb_usd"] >= 0, f"{sc['class_id']} retrieval rate must be >= 0"

    def test_expected_storage_class_ids_present(self) -> None:
        ids = {sc["class_id"] for sc in self.catalog["storage_classes"]}
        expected = {
            "standard",
            "intelligent_tiering",
            "standard_ia",
            "glacier_instant",
            "glacier_flexible",
            "glacier_deep_archive",
        }
        assert expected == ids

    def test_deep_archive_is_cheapest_storage(self) -> None:
        """Glacier Deep Archive must have the lowest per-GB storage rate."""
        rates = {sc["class_id"]: sc["storage_per_gb_month_usd"] for sc in self.catalog["storage_classes"]}
        assert rates["glacier_deep_archive"] == min(rates.values())

    def test_standard_has_zero_retrieval_fee(self) -> None:
        standard = next(sc for sc in self.catalog["storage_classes"] if sc["class_id"] == "standard")
        assert standard["retrieval_per_gb_usd"] == 0.0

    def test_glacier_tiers_have_positive_retrieval_fee(self) -> None:
        glacier_ids = {"glacier_instant", "glacier_flexible", "glacier_deep_archive"}
        for sc in self.catalog["storage_classes"]:
            if sc["class_id"] in glacier_ids:
                assert sc["retrieval_per_gb_usd"] > 0, f"{sc['class_id']} must have a retrieval fee"


# ── RDS catalog ────────────────────────────────────────────────────────────────

class TestRDSPricing:
    """RDS pricing catalog content."""

    def setup_method(self) -> None:
        self.catalog = load_catalog("rds_pricing.json")

    def test_has_exactly_3_configurations(self) -> None:
        assert len(self.catalog["configurations"]) == 3

    def test_each_configuration_has_required_fields(self) -> None:
        required = {"instance_class", "vcpu", "memory_gb", "hourly_rate_usd"}
        for config in self.catalog["configurations"]:
            missing = required - config.keys()
            assert not missing, f"Config {config.get('instance_class')} missing: {missing}"

    def test_all_hourly_rates_are_positive(self) -> None:
        for config in self.catalog["configurations"]:
            assert config["hourly_rate_usd"] > 0, f"{config['instance_class']} rate must be positive"

    def test_expected_instance_classes_present(self) -> None:
        classes = {c["instance_class"] for c in self.catalog["configurations"]}
        expected = {"db.t3.micro", "db.t3.medium", "db.m5.large"}
        assert expected == classes

    def test_storage_rate_is_positive(self) -> None:
        assert self.catalog["storage_gp2_per_gb_month"] > 0
