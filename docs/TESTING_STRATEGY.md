# TESTING_STRATEGY.md — CloudPilot AI

**Version:** 1.0.0

---

## 1. Testing Philosophy

- Test behavior, not implementation details.
- Each test has one clear assertion about one behavior.
- Tests must be deterministic (use fixed seeds, mock time).
- Tests run without network access, AWS credentials, or external services.
- A failing test is a blocker — no task is complete while tests are red.

---

## 2. Backend Testing

### Framework and Tools

| Tool | Role |
|---|---|
| `pytest` | Test runner |
| `pytest-cov` | Coverage reporting |
| `httpx` | Async HTTP client for FastAPI test client |
| `pytest-asyncio` | Async test support |
| Standard `unittest.mock` | Mocking dependencies |

### Test Organization

```
backend/tests/
├── conftest.py                   # Shared fixtures: app client, sample data, mock repos
├── test_cost_aggregation.py
├── test_idle_resource_detector.py
├── test_underutilization_detector.py
├── test_spike_detector.py
├── test_savings_calculator.py
├── test_pricing_engine.py
├── test_lambda_estimator.py
├── test_ec2_estimator.py
├── test_comparison_engine.py
├── test_anomaly_detection.py
├── test_forecasting.py
├── test_synthetic_generator.py
├── test_repositories.py
└── test_api/
    ├── test_dashboard_routes.py
    ├── test_optimizer_routes.py
    ├── test_estimator_routes.py
    ├── test_anomaly_routes.py
    └── test_forecast_routes.py
```

### Coverage Targets

| Module Category | Target Coverage |
|---|---|
| Engines (cost, resource, ML) | 90% |
| Services | 85% |
| Repositories | 80% |
| API routes | 80% |
| Utilities | 70% |
| Configuration | 60% |
| **Overall** | **80%** |

---

## 3. Engine Unit Tests (Examples)

### `test_idle_resource_detector.py`

```
test_identifies_idle_resource_below_cpu_threshold
  Given: resource with 14 days of metrics, avg CPU = 0.3%, avg network = 0.5 MB/s
  When: IdleResourceDetector.detect() is called
  Then: Returns one finding with finding_type = "idle"

test_does_not_flag_resource_above_cpu_threshold
  Given: resource with avg CPU = 2.5%
  When: IdleResourceDetector.detect() is called
  Then: Returns empty list

test_requires_minimum_data_coverage
  Given: resource with only 5 days of metrics (threshold: 70% of 14 days = ~10 days)
  When: detect() is called
  Then: Returns empty list (insufficient data, not a finding)

test_evidence_contains_correct_metric_values
  Given: known metric values
  When: detect() returns a finding
  Then: finding.evidence.avg_cpu_14d_percent matches computed average

test_uses_configurable_threshold
  Given: threshold changed to 5.0%
  When: resource with avg CPU = 3.0% is evaluated
  Then: Returns idle finding (was not idle under default 1.0% threshold)
```

### `test_lambda_estimator.py`

```
test_basic_compute_cost_calculation
  Given: 1M requests, 200ms duration, 512MB memory, no API Gateway
  When: LambdaEstimator.estimate() is called
  Then: monthly_cost equals expected calculated value within $0.01

test_request_charge_calculation
  Given: 5M requests (above free tier)
  When: estimate() is called
  Then: request_charge = (5M - 1M) / 1M × $0.20 = $0.80

test_free_tier_not_applied_by_default
  Given: 500K requests (within free tier)
  When: estimate(apply_free_tier=False) is called
  Then: request_charge = 500K / 1M × $0.20 = $0.10 (no free tier deduction)

test_api_gateway_cost_added_when_enabled
  Given: 10M requests, include_api_gateway=True
  When: estimate() is called
  Then: api_gateway_cost = 10 × $3.50 = $35.00

test_formula_strings_present_in_output
  When: estimate() is called
  Then: result.formulas_applied is not empty

test_pricing_catalog_version_in_output
  When: estimate() is called
  Then: result.catalog_version is not null
```

### `test_comparison_engine.py`

```
test_identifies_cheaper_option_correctly
  Given: lambda_cost = $200, ec2_cost = $150
  When: ComparisonEngine.compare() is called
  Then: comparison.cheaper_option = "ec2"

test_break_even_calculation
  Given: monthly_savings = $50, transition_cost = $500
  When: compare() is called
  Then: break_even_months = 10.0

test_break_even_null_when_same_cost
  Given: lambda_cost = ec2_cost = $200
  When: compare() is called
  Then: break_even_months = null

test_annual_costs_are_monthly_times_twelve
  Given: lambda monthly = $200
  When: compare() is called
  Then: lambda annual = $2400
```

---

## 4. API Route Tests

### Strategy
Use FastAPI's `TestClient` (wraps httpx). Inject mock repositories via dependency override.

```python
# conftest.py
from fastapi.testclient import TestClient
from app.main import app
from app.data.repositories.base import BillingRepositoryBase

class MockBillingRepository(BillingRepositoryBase):
    def get_billing_records(self, ...): return SAMPLE_BILLING_RECORDS

app.dependency_overrides[get_billing_repository] = lambda: MockBillingRepository()
client = TestClient(app)
```

### Key Route Tests

```
test_dashboard_summary_returns_200
test_dashboard_summary_response_has_data_source_synthetic
test_dashboard_summary_contains_required_fields

test_findings_returns_200_with_valid_params
test_findings_filters_by_type
test_findings_returns_422_for_invalid_finding_type
test_findings_returns_422_for_negative_min_savings

test_estimator_compare_returns_200_valid_request
test_estimator_compare_disclaimer_present_in_response
test_estimator_compare_returns_422_invalid_instance_type
test_estimator_compare_returns_422_invalid_memory_mb
test_estimator_compare_formulas_present_in_response
test_estimator_pricing_catalog_version_in_response

test_health_returns_200_all_datasets_loaded
test_forecast_returns_422_for_horizon_below_minimum
test_anomalies_filters_by_service
```

---

## 5. ML Tests

### Anomaly Detection

```
test_isolation_forest_trains_without_error
  Given: 200 feature vectors from synthetic data
  When: trainer.train() is called
  Then: model.pkl is created, no exception raised

test_known_spike_scores_above_threshold
  Given: synthetic data with a known 8× spike on a specific date
  When: detector.predict() is called on that record
  Then: anomaly_score >= ANOMALY_SCORE_THRESHOLD

test_normal_weekend_dip_scores_below_threshold
  Given: synthetic data with weekend dips
  When: detector.predict() is called on a weekend record
  Then: anomaly_score < ANOMALY_SCORE_THRESHOLD

test_model_serialization_round_trip
  Given: trained model
  When: saved and reloaded
  Then: predictions are identical before and after
```

### Forecasting

```
test_prophet_produces_forecast_for_90_days
  Given: 365 days of synthetic history
  When: forecaster.forecast(horizon=90) is called
  Then: len(forecast) == 90, all dates are in the future

test_linear_fallback_triggered_below_90_records
  Given: 60 days of history
  When: forecaster.forecast() is called
  Then: result.method == "linear_fallback"

test_forecast_intervals_are_ordered
  When: forecast() is called
  Then: for every record, lower_bound <= predicted <= upper_bound

test_mape_calculation_correctness
  Given: known actual=[100,200] and predicted=[110,180]
  When: evaluator.mape() is called
  Then: result == mean([10/100, 20/200]) × 100 = 10.0
```

---

## 6. Synthetic Data Generator Tests

```
test_generator_is_deterministic
  Given: seed=42
  When: generator.generate() is called twice
  Then: both outputs are identical (same billing records, same resource IDs)

test_generates_correct_resource_count
  When: generator.generate() is called
  Then: len(resources) == 20

test_idle_resources_are_present
  When: generator.generate() is called
  Then: at least 2 resources have avg_cpu < 1.0% over 14 days

test_underutilized_resources_are_present
  When: generator.generate() is called
  Then: at least 4 resources have avg_cpu between 1–10% over 7 days

test_billing_spike_days_are_present
  When: generator.generate() is called
  Then: at least 3 billing records have amount > 4× the service's rolling mean

test_all_resource_ids_referenced_in_billing_exist_in_resources
  When: generator.generate() is called
  Then: every billing_record.resource_id (where not null) exists in resources

test_no_negative_amounts
  When: generator.generate() is called
  Then: all billing_record.amount_usd >= 0
```

---

## 7. Frontend Testing

### Framework

| Tool | Role |
|---|---|
| `vitest` | Test runner (Vite-native) |
| `@testing-library/react` | Component rendering and interaction |
| `@testing-library/user-event` | Realistic user event simulation |
| `msw` (Mock Service Worker) | API mocking at network level |

### Test Organization

```
frontend/src/
├── components/
│   ├── common/
│   │   └── __tests__/
│   │       ├── MetricCard.test.tsx
│   │       └── SyntheticDataBadge.test.tsx
│   ├── charts/
│   │   └── __tests__/
│   │       └── MonthlySpendChart.test.tsx
│   ├── optimizer/
│   │   └── __tests__/
│   │       └── RecommendationCard.test.tsx
│   └── estimator/
│       └── __tests__/
│           └── WorkloadForm.test.tsx
└── pages/
    ├── Overview/__tests__/
    └── Estimator/__tests__/
```

### Key Component Tests

```
MetricCard renders value and label correctly
MetricCard applies green color class when change is positive
MetricCard applies red color class when change is negative

SyntheticDataBadge is always visible
SyntheticDataBadge contains the word "SYNTHETIC"

WorkloadForm shows validation error for empty monthly_requests
WorkloadForm shows validation error for negative duration
WorkloadForm calls onSubmit with correct values when form is valid
WorkloadForm disables submit button while loading

RecommendationCard renders title, severity, and estimated savings
RecommendationCard expands to show action steps on click
```

### API Integration Tests (using MSW)

```
OverviewPage fetches /dashboard/summary on mount
OverviewPage displays loading state during fetch
OverviewPage displays error state on API failure
OverviewPage renders metric cards with correct values from mock response
```

---

## 8. Running Tests

### Backend

```bash
cd backend
pytest                              # Run all tests
pytest --cov=app --cov-report=html  # With coverage
pytest tests/test_lambda_estimator.py -v  # Single file
pytest -k "test_idle"               # By keyword
```

### Frontend

```bash
cd frontend
npm run test            # Run all tests (watch mode)
npm run test:run        # Run once (CI mode)
npm run test:coverage   # With coverage
```

---

## 9. CI Test Requirements

Before any task is marked COMPLETE:
1. `pytest` exits with code 0.
2. `npm run test:run` exits with code 0.
3. Coverage for the modified module is at or above the target.
4. No new warnings in test output (warnings are treated as errors in CI config).
