"""
Service-level tests for T2.1 (app/services/cost_service.py).

Covers aggregation, month-over-month comparison with the day-window rule,
service breakdown, underutilization detection, spike detection, recommendations,
and the dashboard summary. Assertions against the real synthetic dataset are
deterministic because the dataset is static.
"""

import statistics

import pytest

from app.config import thresholds
from app.services import cost_service
from data.loader import load_billing, load_resources, load_utilization

BILLING = load_billing()
RESOURCES = load_resources()
UTILIZATION = load_utilization()


# ── Aggregation ─────────────────────────────────────────────────────────────────

class TestAggregation:
    def test_monthly_totals_are_chronological_and_complete(self) -> None:
        totals = cost_service.get_monthly_totals(BILLING)
        months = [entry["month"] for entry in totals]
        assert months == ["2024-07", "2024-08", "2024-09"]
        for entry in totals:
            assert entry["total_spend_usd"] >= 0

    def test_monthly_totals_match_manual_sum(self) -> None:
        totals = cost_service.get_monthly_totals(BILLING)
        by_month = {entry["month"]: entry["total_spend_usd"] for entry in totals}
        manual = sum(
            r["amount_usd"] for r in BILLING if r["date"].startswith("2024-09")
        )
        assert by_month["2024-09"] == round(manual, 2)

    def test_daily_totals_cover_ninety_days(self) -> None:
        daily = cost_service.get_daily_totals(BILLING)
        assert len(daily) == 90
        dates = [entry["date"] for entry in daily]
        assert dates[0] == "2024-07-01"
        assert dates[-1] == "2024-09-28"

    def test_daily_totals_sum_equals_total_spend(self) -> None:
        daily = cost_service.get_daily_totals(BILLING)
        total = round(sum(entry["amount_usd"] for entry in daily), 2)
        manual = round(sum(r["amount_usd"] for r in BILLING), 2)
        assert abs(total - manual) < 0.05

    def test_latest_month_is_september(self) -> None:
        assert cost_service.get_latest_month(BILLING) == "2024-09"


# ── Month-over-month comparison ────────────────────────────────────────────────

class TestMonthWindowComparison:
    def test_day_window_is_limited_to_days_present(self) -> None:
        window = cost_service.month_window_comparison(BILLING)
        assert window["month"] == "2024-09"
        assert window["day_window"] == 28
        assert window["previous_month"] == "2024-08"

    def test_previous_total_uses_same_day_window(self) -> None:
        window = cost_service.month_window_comparison(BILLING)
        manual_previous = sum(
            r["amount_usd"]
            for r in BILLING
            if r["date"].startswith("2024-08") and int(r["date"][8:10]) <= 28
        )
        assert window["previous_window_total_usd"] == round(manual_previous, 2)

    def test_current_total_uses_full_latest_month(self) -> None:
        window = cost_service.month_window_comparison(BILLING)
        manual_current = sum(
            r["amount_usd"] for r in BILLING if r["date"].startswith("2024-09")
        )
        assert window["current_total_usd"] == round(manual_current, 2)

    def test_change_fields_are_consistent_with_totals(self) -> None:
        window = cost_service.month_window_comparison(BILLING)
        expected_change = round(
            window["current_total_usd"] - window["previous_window_total_usd"], 2
        )
        assert window["change_usd"] == expected_change
        assert window["change_percent"] == round(
            (window["current_total_usd"] - window["previous_window_total_usd"])
            / window["previous_window_total_usd"]
            * 100,
            2,
        )

    def test_month_without_data_returns_empty_comparison(self) -> None:
        window = cost_service.month_window_comparison(BILLING, month="2024-01")
        assert window["day_window"] == 0
        assert window["current_total_usd"] == 0.0
        assert window["change_usd"] is None
        assert window["change_percent"] is None


# ── Service breakdown ──────────────────────────────────────────────────────────

class TestServiceBreakdown:
    def test_breakdown_for_august_lists_all_services(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING, month="2024-08")
        assert {entry["service"] for entry in breakdown["services"]} == {
            "ec2", "rds", "s3", "lambda",
        }
        assert breakdown["total_spend_usd"] > 0

    def test_breakdown_ec2_spend_matches_manual_sum(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING, month="2024-08")
        manual = sum(
            r["amount_usd"]
            for r in BILLING
            if r["date"].startswith("2024-08") and r["service"] == "ec2"
        )
        entry = next(e for e in breakdown["services"] if e["service"] == "ec2")
        assert entry["spend_usd"] == round(manual, 2)

    def test_breakdown_percentages_sum_to_about_one_hundred(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING, month="2024-08")
        total_percent = sum(e["percent_of_total"] for e in breakdown["services"])
        assert abs(total_percent - 100.0) < 0.5

    def test_breakdown_services_sorted_by_spend_descending(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING)
        spends = [e["spend_usd"] for e in breakdown["services"]]
        assert spends == sorted(spends, reverse=True)

    def test_breakdown_for_month_without_data_is_empty(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING, month="2024-01")
        assert breakdown["total_spend_usd"] == 0.0
        assert breakdown["services"] == []

    def test_breakdown_defaults_to_latest_month(self) -> None:
        breakdown = cost_service.get_service_breakdown(BILLING)
        assert breakdown["month"] == "2024-09"


# ── Underutilization detection ─────────────────────────────────────────────────

class TestUnderutilizationOnRealData:
    def test_exactly_one_underutilized_finding(self) -> None:
        findings = cost_service.detect_underutilized(RESOURCES, UTILIZATION)
        assert len(findings) == 1
        assert findings[0]["resource_id"] == "res_ec2_web_staging"
        assert findings[0]["finding_type"] == "underutilized"
        assert findings[0]["savings_type"] == "monthly"

    def test_staging_savings_use_downsize_factor(self) -> None:
        findings = cost_service.detect_underutilized(RESOURCES, UTILIZATION)
        expected = round(
            33.41 * thresholds.DOWNSIZE_SAVINGS_FACTOR, 2
        )
        assert findings[0]["estimated_savings_usd"] == expected

    def test_staging_avg_cpu_below_threshold(self) -> None:
        findings = cost_service.detect_underutilized(RESOURCES, UTILIZATION)
        avg = findings[0]["evidence"]["avg_cpu_percent"]
        assert 0 < avg < thresholds.UNDERUTIL_CPU_THRESHOLD

    def test_evidence_documents_threshold_and_formula(self) -> None:
        findings = cost_service.detect_underutilized(RESOURCES, UTILIZATION)
        evidence = findings[0]["evidence"]
        assert evidence["threshold_percent"] == thresholds.UNDERUTIL_CPU_THRESHOLD
        assert "DOWNSIZE_SAVINGS_FACTOR" in evidence["formula"]
        assert evidence["sample_days"] == 90


class TestUnderutilizationOnFixtures:
    @staticmethod
    def _fixtures():
        resources = [
            {
                "resource_id": "res_low", "account_id": "a", "name": "low",
                "service": "ec2", "type": "t3.small", "region": "ap-south-1",
                "monthly_cost_usd": 20.0, "notes": "", "is_synthetic": True,
            },
            {
                "resource_id": "res_high", "account_id": "a", "name": "high",
                "service": "ec2", "type": "t3.small", "region": "ap-south-1",
                "monthly_cost_usd": 20.0, "notes": "", "is_synthetic": True,
            },
            {
                "resource_id": "res_nocpu", "account_id": "a", "name": "bucket",
                "service": "s3", "type": "Standard", "region": "ap-south-1",
                "monthly_cost_usd": 20.0, "notes": "", "is_synthetic": True,
            },
        ]
        utilization = [
            {"util_id": "u1", "account_id": "a", "resource_id": "res_low",
             "service": "ec2", "date": "2024-08-01", "is_synthetic": True,
             "cpu_percent": 3.0},
            {"util_id": "u2", "account_id": "a", "resource_id": "res_low",
             "service": "ec2", "date": "2024-08-02", "is_synthetic": True,
             "cpu_percent": 5.0},
            {"util_id": "u3", "account_id": "a", "resource_id": "res_high",
             "service": "ec2", "date": "2024-08-01", "is_synthetic": True,
             "cpu_percent": 60.0},
        ]
        return resources, utilization

    def test_flags_only_low_cpu_resource(self) -> None:
        resources, utilization = self._fixtures()
        findings = cost_service.detect_underutilized(resources, utilization)
        assert [f["resource_id"] for f in findings] == ["res_low"]
        assert findings[0]["evidence"]["avg_cpu_percent"] == 4.0

    def test_skips_resources_without_cpu_samples(self) -> None:
        resources, utilization = self._fixtures()
        findings = cost_service.detect_underutilized(resources, utilization)
        assert all(f["resource_id"] != "res_nocpu" for f in findings)

    def test_boundary_cpu_equal_to_threshold_is_not_flagged(self) -> None:
        resources, utilization = self._fixtures()
        utilization = [
            {"util_id": "u1", "account_id": "a", "resource_id": "res_low",
             "service": "ec2", "date": "2024-08-01", "is_synthetic": True,
             "cpu_percent": thresholds.UNDERUTIL_CPU_THRESHOLD},
        ]
        assert cost_service.detect_underutilized(resources, utilization) == []


# ── Spike detection ────────────────────────────────────────────────────────────

def _spike_billing(service: str, daily_totals: list[float]) -> list[dict]:
    """Build daily billing records for one service with the given per-day totals."""
    from datetime import date, timedelta

    start = date(2024, 8, 1)
    records = []
    for index, amount in enumerate(daily_totals):
        records.append({
            "billing_id": f"bill_fix_{index:04d}",
            "account_id": "acc_demo_001",
            "resource_id": "res_fixture",
            "service": service,
            "date": (start + timedelta(days=index)).isoformat(),
            "amount_usd": amount,
            "is_synthetic": True,
        })
    return records


class TestSpikeDetectionOnFixtures:
    @staticmethod
    def _ramp(days: int, start: float = 10.0, step: float = 0.01) -> list[float]:
        """Gently increasing baseline so the window has non-zero variance."""
        return [round(start + step * i, 4) for i in range(days)]

    def test_flags_spike_day_with_expected_values(self) -> None:
        baseline = self._ramp(30)
        spiked = baseline + [40.0] + self._ramp(1, start=10.3)
        findings = cost_service.detect_spikes(_spike_billing("ec2", spiked))
        assert len(findings) == 1
        finding = findings[0]
        assert finding["finding_type"] == "spike"
        assert finding["savings_type"] == "one_time"
        assert finding["service"] == "ec2"
        assert len(finding["evidence"]["days"]) == 1
        day = finding["evidence"]["days"][0]
        assert day["date"] == "2024-08-31"
        assert day["actual_usd"] == 40.0
        expected_mean = statistics.fmean(baseline)
        assert day["expected_usd"] == round(expected_mean, 4)
        assert day["deviation_usd"] == round(40.0 - expected_mean, 4)
        assert day["z_score"] > thresholds.SPIKE_STDDEV_MULTIPLIER
        # Rounding half-way values differs in the last cent depending on binary
        # representation, so compare with a one-cent tolerance.
        assert finding["estimated_savings_usd"] == pytest.approx(40.0 - expected_mean, abs=0.01)

    def test_flat_series_produces_no_findings(self) -> None:
        flat = [10.0] * 40
        assert cost_service.detect_spikes(_spike_billing("ec2", flat)) == []

    def test_days_without_full_lookback_window_are_skipped(self) -> None:
        short = self._ramp(thresholds.SPIKE_LOOKBACK_DAYS - 1) + [100.0]
        assert cost_service.detect_spikes(_spike_billing("ec2", short)) == []

    def test_consecutive_spike_days_group_into_one_event(self) -> None:
        baseline = self._ramp(30)
        spiked = baseline + [40.0, 45.0, 50.0] + self._ramp(1, start=10.3)
        findings = cost_service.detect_spikes(_spike_billing("ec2", spiked))
        assert len(findings) == 1
        assert len(findings[0]["evidence"]["days"]) == 3
        excess = round(
            sum(d["deviation_usd"] for d in findings[0]["evidence"]["days"]), 2
        )
        assert findings[0]["estimated_savings_usd"] == excess

    def test_spike_day_date_is_reported_correctly(self) -> None:
        baseline = TestSpikeDetectionOnFixtures._ramp(30)
        spiked = baseline + [40.0]
        findings = cost_service.detect_spikes(_spike_billing("ec2", spiked))
        assert findings[0]["evidence"]["days"][0]["date"] == "2024-08-31"

    def test_zero_stddev_baseline_is_skipped(self) -> None:
        # A constant baseline has zero standard deviation, so no day can exceed
        # mean + multiplier × std; the jump day must therefore not be flagged.
        jumped = [10.0] * 30 + [30.0]
        assert cost_service.detect_spikes(_spike_billing("rds", jumped)) == []


class TestSpikeDetectionOnRealData:
    def test_exactly_one_spike_event_on_ec2(self) -> None:
        findings = cost_service.detect_spikes(BILLING)
        assert len(findings) == 1
        assert findings[0]["service"] == "ec2"
        assert findings[0]["savings_type"] == "one_time"

    def test_spike_days_fall_in_planted_window(self) -> None:
        findings = cost_service.detect_spikes(BILLING)
        flagged_dates = {d["date"] for d in findings[0]["evidence"]["days"]}
        assert flagged_dates <= {"2024-08-19", "2024-08-20", "2024-08-21"}
        assert flagged_dates  # at least one planted day is flagged

    def test_spike_savings_equal_summed_excess(self) -> None:
        findings = cost_service.detect_spikes(BILLING)
        excess = round(
            sum(d["deviation_usd"] for d in findings[0]["evidence"]["days"]), 2
        )
        assert findings[0]["estimated_savings_usd"] == excess


# ── Findings, recommendations, summary ─────────────────────────────────────────

class TestAllFindings:
    def test_real_data_yields_one_of_each_type(self) -> None:
        findings = cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        types = sorted(f["finding_type"] for f in findings)
        assert types == ["spike", "underutilized"]

    def test_detected_at_is_latest_billing_date(self) -> None:
        findings = cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        assert all(f["detected_at"] == "2024-09-28" for f in findings)


class TestRecommendations:
    def test_all_recommendations_meet_minimum_savings(self) -> None:
        recommendations = cost_service.build_recommendations(
            cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        )
        assert recommendations, "expected at least the downsizing recommendation"
        for recommendation in recommendations:
            assert (
                recommendation["estimated_savings_usd"]
                >= thresholds.SAVINGS_RECOMMENDATION_MIN_USD
            )

    def test_recommendations_sorted_by_savings_descending(self) -> None:
        recommendations = cost_service.build_recommendations(
            cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        )
        savings = [r["estimated_savings_usd"] for r in recommendations]
        assert savings == sorted(savings, reverse=True)

    def test_underutilized_recommendation_carries_basis_and_steps(self) -> None:
        recommendations = cost_service.build_recommendations(
            cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        )
        downsizing = next(
            r for r in recommendations if r["finding_type"] == "underutilized"
        )
        assert downsizing["savings_type"] == "monthly"
        assert downsizing["resource_id"] == "res_ec2_web_staging"
        assert downsizing["action_steps"]
        assert "DOWNSIZE_SAVINGS_FACTOR" in downsizing["calculation_basis"]

    def test_below_threshold_finding_is_excluded(self) -> None:
        findings = [{
            "finding_id": "find_underutil_tiny",
            "finding_type": "underutilized",
            "resource_id": "res_tiny",
            "resource_name": "tiny",
            "service": "ec2",
            "resource_type": "t3.micro",
            "region": "ap-south-1",
            "savings_type": "monthly",
            "estimated_savings_usd": 5.0,
            "detected_at": "2024-09-28",
            "evidence": {
                "avg_cpu_percent": 2.0,
                "sample_days": 10,
                "threshold_percent": thresholds.UNDERUTIL_CPU_THRESHOLD,
                "lookback_days": thresholds.UNDERUTIL_LOOKBACK_DAYS,
                "formula": "estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)",
            },
        }]
        assert cost_service.build_recommendations(findings) == []

    def test_recommendation_ids_are_sequential_and_unique(self) -> None:
        recommendations = cost_service.build_recommendations(
            cost_service.get_all_findings(BILLING, RESOURCES, UTILIZATION)
        )
        ids = [r["recommendation_id"] for r in recommendations]
        assert len(ids) == len(set(ids))
        assert ids == [f"rec_{i:03d}" for i in range(1, len(ids) + 1)]


class TestSummary:
    def test_summary_uses_latest_month_and_window(self) -> None:
        summary = cost_service.get_summary()
        assert summary["current_month"]["month"] == "2024-09"
        assert summary["previous_month"]["month"] == "2024-08"
        assert summary["comparison_day_window"] == 28

    def test_summary_current_total_matches_september_spend(self) -> None:
        summary = cost_service.get_summary()
        manual = sum(
            r["amount_usd"] for r in BILLING if r["date"].startswith("2024-09")
        )
        assert summary["current_month"]["total_spend_usd"] == round(manual, 2)

    def test_summary_reports_finding_counts_and_separate_totals(self) -> None:
        summary = cost_service.get_summary()
        findings_summary = summary["findings_summary"]
        assert findings_summary["underutilized_count"] == 1
        assert findings_summary["spike_count"] == 1
        assert findings_summary["total_monthly_savings_usd"] == round(
            33.41 * thresholds.DOWNSIZE_SAVINGS_FACTOR, 2
        )
        assert findings_summary["total_one_time_savings_usd"] > 0
