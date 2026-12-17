"""
Configurable analysis thresholds for CloudPilot AI engines.

These are domain-logic constants, not deployment configuration.
They live here rather than in .env because they are not environment-specific —
they represent the analysis rules of the FinOps domain.

To tune them for a specific deployment, change these values and redeploy.
Do NOT hardcode these values anywhere else in the codebase.
Import from this module wherever a threshold is needed.
"""

# ── Idle Resource Detection ────────────────────────────────────────────────────

IDLE_CPU_THRESHOLD: float = 1.0
"""Average CPU utilisation percentage below which a resource is considered idle.

Rationale: 1% CPU on a modern instance is effectively zero — monitoring agents,
OS heartbeats, and kernel tasks consume more. This catches genuinely unused instances.
"""

IDLE_NETWORK_THRESHOLD: float = 1.0
"""Average combined network throughput (in MB/s) below which a resource is considered idle.

Applied as: (network_in_mbps + network_out_mbps) < IDLE_NETWORK_THRESHOLD
"""

IDLE_LOOKBACK_DAYS: int = 14
"""Number of days of utilisation history to evaluate for idle detection.

Longer windows reduce false positives from short maintenance windows.
"""

IDLE_MIN_DATA_COVERAGE: float = 0.70
"""Minimum fraction of lookback days that must have metric data.

A resource with data for fewer than (IDLE_LOOKBACK_DAYS × IDLE_MIN_DATA_COVERAGE)
days is skipped — insufficient data, not an idle finding.
"""


# ── Underutilisation Detection ─────────────────────────────────────────────────

UNDERUTIL_CPU_THRESHOLD: float = 10.0
"""Average CPU utilisation percentage below which a resource is considered underutilised.

Resources with average CPU >= IDLE_CPU_THRESHOLD but < UNDERUTIL_CPU_THRESHOLD
are flagged for rightsizing.
"""

UNDERUTIL_LOOKBACK_DAYS: int = 7
"""Number of days of history to evaluate for underutilisation detection."""

UNDERUTIL_MIN_DATA_COVERAGE: float = 0.70
"""Minimum fraction of lookback days that must have metric data."""

DOWNSIZE_SAVINGS_FACTOR: float = 0.50
"""Fraction of monthly cost assumed to be recoverable by downsizing one instance size.

Conservative estimate: one size down on most instance families costs roughly half.
This assumption is stated explicitly in every recommendation response.
"""


# ── Cost Spike Detection ───────────────────────────────────────────────────────

SPIKE_LOOKBACK_DAYS: int = 30
"""Rolling window (days) used to compute the baseline mean and standard deviation."""

SPIKE_STDDEV_MULTIPLIER: float = 2.0
"""Number of standard deviations above the rolling mean that defines a spike.

A value of 2.0 catches statistically significant outliers while tolerating
normal day-to-day variance. Increase to reduce sensitivity.
"""

SPIKE_MIN_BASELINE_DAYS: int = 7
"""Minimum number of prior data points required before spike detection runs.

Records with fewer than this many preceding records are skipped (no baseline).
"""


# ── ML Anomaly Detection ───────────────────────────────────────────────────────

ANOMALY_SCORE_THRESHOLD: float = 0.6
"""Normalised Isolation Forest anomaly score (0–1) above which a record is flagged.

Higher = more anomalous. 0.6 is a moderate threshold; reduce to increase sensitivity.
"""

ANOMALY_CONTAMINATION: float = 0.05
"""Expected proportion of anomalies in the training data.

Passed to IsolationForest(contamination=...). 0.05 means ~5% of records are expected
to be anomalous — appropriate for billing data with 3 planted spikes in a 365-day set.
"""


# ── Recommendations ────────────────────────────────────────────────────────────

SAVINGS_RECOMMENDATION_MIN_USD: float = 10.0
"""Minimum estimated monthly savings (USD) required to surface a recommendation.

Recommendations below this threshold are computed but excluded from the response
to avoid noise from trivially small savings opportunities.
"""

PRIORITY_SAVINGS_WEIGHT: float = 0.70
"""Weight applied to the normalised savings score in the priority formula.

priority_score = (severity_score × (1 - PRIORITY_SAVINGS_WEIGHT))
              + (normalised_savings_score × PRIORITY_SAVINGS_WEIGHT)
"""
