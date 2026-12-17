/** Estimator page (route `/estimator`): single estimates and two-alternative comparison. */

import { useState } from 'react';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { ComparisonForm } from '../components/estimator/ComparisonForm';
import { ComparisonResults } from '../components/estimator/ComparisonResults';
import { EstimateResults } from '../components/estimator/EstimateResults';
import { ConfigForm } from '../components/estimator/ConfigForm';
import { ServiceSelector } from '../components/estimator/ServiceSelector';
import {
  buildEstimateRequest,
  createDraft,
  validateDraft,
  type ConfigDraft,
} from '../components/estimator/config';
import { getArchitectures, postCompare, postEstimate } from '../api/estimator';
import { useApi } from '../hooks/useApi';
import type {
  ArchitectureOptions,
  ComparisonResponse,
  EstimateRequest,
  EstimateResponse,
} from '../types/api';

type Mode = 'estimate' | 'compare';

interface ModeState<T> {
  submitting: boolean;
  error: string | null;
  result: T | null;
  stale: boolean;
}

function initialModeState<T>(): ModeState<T> {
  return { submitting: false, error: null, result: null, stale: false };
}

function submitLabel(base: string, submitting: boolean): string {
  return submitting ? 'Calculating…' : base;
}

export function EstimatorPage() {
  const architectures = useApi(getArchitectures);
  const options: ArchitectureOptions | null = architectures.data;

  const [mode, setMode] = useState<Mode>('estimate');

  const [draft, setDraft] = useState<ConfigDraft>(() => createDraft('ec2'));
  const [estimateState, setEstimateState] = useState<ModeState<EstimateResponse>>(initialModeState);
  const [estimateErrors, setEstimateErrors] = useState<Record<string, string>>({});

  const [baselineDraft, setBaselineDraft] = useState<ConfigDraft>(() => createDraft('ec2'));
  const [targetDraft, setTargetDraft] = useState<ConfigDraft>(() => createDraft('lambda'));
  const [migrationCost, setMigrationCost] = useState('0');
  const [migrationError, setMigrationError] = useState<string | undefined>(undefined);
  const [compareState, setCompareState] = useState<ModeState<ComparisonResponse>>(initialModeState);
  const [baselineErrors, setBaselineErrors] = useState<Record<string, string>>({});
  const [targetErrors, setTargetErrors] = useState<Record<string, string>>({});

  function markEstimateStale(next: ConfigDraft) {
    setDraft(next);
    setEstimateErrors({});
    if (estimateState.result) setEstimateState((state) => ({ ...state, stale: true }));
  }

  function markCompareStale() {
    setBaselineErrors({});
    setTargetErrors({});
    setMigrationError(undefined);
    if (compareState.result) setCompareState((state) => ({ ...state, stale: true }));
  }

  async function runEstimate() {
    if (!options || estimateState.submitting) return;
    const errors = validateDraft(draft, options);
    setEstimateErrors(errors);
    if (Object.keys(errors).length > 0) return;

    const request = buildEstimateRequest(draft, options) as EstimateRequest;
    setEstimateState({ submitting: true, error: null, result: estimateState.result, stale: false });
    try {
      const result = await postEstimate(request);
      setEstimateState({ submitting: false, error: null, result, stale: false });
    } catch (cause) {
      setEstimateState({
        submitting: false,
        error: cause instanceof Error ? cause.message : 'Unexpected error.',
        result: null,
        stale: false,
      });
    }
  }

  async function runComparison() {
    if (!options || compareState.submitting) return;
    const baseline = validateDraft(baselineDraft, options);
    const target = validateDraft(targetDraft, options);
    setBaselineErrors(baseline);
    setTargetErrors(target);
    const rawMigration = migrationCost.trim();
    const migration = rawMigration === '' ? NaN : Number(rawMigration);
    const migrationInvalid = !Number.isFinite(migration) || migration < 0;
    setMigrationError(
      migrationInvalid ? 'Migration cost must be a valid number zero or greater.' : undefined,
    );
    if (
      Object.keys(baseline).length > 0 ||
      Object.keys(target).length > 0 ||
      migrationInvalid
    ) {
      return;
    }

    const baselineRequest = buildEstimateRequest(baselineDraft, options) as EstimateRequest;
    const targetRequest = buildEstimateRequest(targetDraft, options) as EstimateRequest;
    setCompareState({ submitting: true, error: null, result: compareState.result, stale: false });
    try {
      const result = await postCompare({
        alternatives: [baselineRequest, targetRequest],
        migration_one_time_usd: migration,
      });
      setCompareState({ submitting: false, error: null, result, stale: false });
    } catch (cause) {
      setCompareState({
        submitting: false,
        error: cause instanceof Error ? cause.message : 'Unexpected error.',
        result: null,
        stale: false,
      });
    }
  }

  return (
    <section className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Infrastructure Cost Estimator</h1>
        <p className="mt-1 text-sm text-slate-400">
          Estimate infrastructure costs for EC2, Lambda, S3, and RDS, or compare two
          alternatives including migration break-even.
        </p>
      </header>

      <div role="tablist" aria-label="Estimator modes" className="flex gap-2">
        {(
          [
            ['estimate', 'Individual estimate'],
            ['compare', 'Compare alternatives'],
          ] as [Mode, string][]
        ).map(([value, label]) => (
          <button
            key={value}
            type="button"
            role="tab"
            aria-selected={mode === value}
            onClick={() => setMode(value)}
            className={`rounded-md px-3 py-1.5 text-sm font-medium ${
              mode === value
                ? 'bg-blue-500 text-white'
                : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {architectures.loading && <LoadingSpinner />}
      {architectures.error && (
        <ErrorState message={architectures.error} onRetry={architectures.retry} />
      )}

      {options && mode === 'estimate' && (
        <div role="tabpanel" className="space-y-4">
          <section className="rounded-lg border border-slate-700 bg-slate-800 p-4">
            <ServiceSelector
              value={draft.kind}
              onChange={(kind) => markEstimateStale({ ...createDraft(kind), name: draft.name })}
              idPrefix="estimate"
            />
            <div className="mt-4">
              <ConfigForm
                draft={draft}
                onChange={markEstimateStale}
                options={options}
                errors={estimateErrors}
                idPrefix="estimate"
              />
            </div>
            <button
              type="button"
              onClick={runEstimate}
              disabled={estimateState.submitting}
              className="mt-4 rounded-md bg-blue-500 px-4 py-2 text-sm font-medium text-white hover:bg-blue-600 disabled:opacity-50"
            >
              {submitLabel('Calculate estimate', estimateState.submitting)}
            </button>
          </section>

          {estimateState.submitting && <LoadingSpinner />}
          {estimateState.error && (
            <ErrorState message={estimateState.error} onRetry={runEstimate} />
          )}
          {estimateState.stale && estimateState.result && (
            <p className="text-sm text-slate-300">
              Configuration changed — recalculate to refresh the results below.
            </p>
          )}
          {estimateState.result && <EstimateResults result={estimateState.result} />}
        </div>
      )}

      {options && mode === 'compare' && (
        <div role="tabpanel" className="space-y-4">
          <ComparisonForm
            baselineDraft={baselineDraft}
            targetDraft={targetDraft}
            onBaselineChange={(next) => {
              setBaselineDraft(next);
              markCompareStale();
            }}
            onTargetChange={(next) => {
              setTargetDraft(next);
              markCompareStale();
            }}
            onBaselineKindChange={(kind) => {
              setBaselineDraft((previous) => ({
                ...createDraft(kind),
                name: previous.name,
                extraMonthly: previous.extraMonthly,
                extraOneTime: previous.extraOneTime,
              }));
              markCompareStale();
            }}
            onTargetKindChange={(kind) => {
              setTargetDraft((previous) => ({
                ...createDraft(kind),
                name: previous.name,
                extraMonthly: previous.extraMonthly,
                extraOneTime: previous.extraOneTime,
              }));
              markCompareStale();
            }}
            baselineErrors={baselineErrors}
            targetErrors={targetErrors}
            migrationCost={migrationCost}
            onMigrationCostChange={(value) => {
              setMigrationCost(value);
              markCompareStale();
            }}
            migrationError={migrationError}
            options={options}
          />
          <button
            type="button"
            onClick={runComparison}
            disabled={compareState.submitting}
            className="rounded-md bg-blue-500 px-4 py-2 text-sm font-medium text-white hover:bg-blue-600 disabled:opacity-50"
          >
            {submitLabel('Compare alternatives', compareState.submitting)}
          </button>

          {compareState.submitting && <LoadingSpinner />}
          {compareState.error && (
            <ErrorState message={compareState.error} onRetry={runComparison} />
          )}
          {compareState.stale && compareState.result && (
            <p className="text-sm text-slate-300">
              Configuration changed — run the comparison again to refresh the results below.
            </p>
          )}
          {compareState.result && <ComparisonResults result={compareState.result} />}
        </div>
      )}
    </section>
  );
}
