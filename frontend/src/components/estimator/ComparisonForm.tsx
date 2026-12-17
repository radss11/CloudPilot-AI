/** Baseline/proposed alternative configuration plus migration cost input. */

import type { ArchitectureOptions } from '../../types/api';
import type { ConfigDraft } from './config';
import { ConfigForm } from './ConfigForm';
import { ServiceSelector } from './ServiceSelector';

interface ComparisonFormProps {
  baselineDraft: ConfigDraft;
  targetDraft: ConfigDraft;
  onBaselineChange: (next: ConfigDraft) => void;
  onTargetChange: (next: ConfigDraft) => void;
  onBaselineKindChange: (kind: ConfigDraft['kind']) => void;
  onTargetKindChange: (kind: ConfigDraft['kind']) => void;
  baselineErrors: Record<string, string>;
  targetErrors: Record<string, string>;
  migrationCost: string;
  onMigrationCostChange: (value: string) => void;
  migrationError?: string;
  options: ArchitectureOptions;
}

function AlternativeBlock({
  title,
  hint,
  draft,
  onChange,
  onKindChange,
  errors,
  options,
  idPrefix,
}: {
  title: string;
  hint: string;
  draft: ConfigDraft;
  onChange: (next: ConfigDraft) => void;
  onKindChange: (kind: ConfigDraft['kind']) => void;
  errors: Record<string, string>;
  options: ArchitectureOptions;
  idPrefix: string;
}) {
  return (
    <section
      aria-label={`${title} configuration`}
      className="rounded-lg border border-slate-700 bg-slate-800 p-4"
    >
      <h3 className="text-base font-semibold text-slate-100">{title}</h3>
      <p className="mt-1 text-xs text-slate-500">{hint}</p>
      <div className="mt-4 space-y-4">
        <ServiceSelector value={draft.kind} onChange={onKindChange} idPrefix={idPrefix} />
        <ConfigForm draft={draft} onChange={onChange} options={options} errors={errors} idPrefix={idPrefix} />
      </div>
    </section>
  );
}

export function ComparisonForm({
  baselineDraft,
  targetDraft,
  onBaselineChange,
  onTargetChange,
  onBaselineKindChange,
  onTargetKindChange,
  baselineErrors,
  targetErrors,
  migrationCost,
  onMigrationCostChange,
  migrationError,
  options,
}: ComparisonFormProps) {
  return (
    <div className="space-y-4">
      <div className="grid gap-4 lg:grid-cols-2">
        <AlternativeBlock
          title="Baseline"
          hint="Current infrastructure being replaced."
          draft={baselineDraft}
          onChange={onBaselineChange}
          onKindChange={onBaselineKindChange}
          errors={baselineErrors}
          options={options}
          idPrefix="baseline"
        />
        <AlternativeBlock
          title="Proposed alternative"
          hint="Option being evaluated against the baseline."
          draft={targetDraft}
          onChange={onTargetChange}
          onKindChange={onTargetKindChange}
          errors={targetErrors}
          options={options}
          idPrefix="target"
        />
      </div>
      <div className="rounded-lg border border-slate-700 bg-slate-800 p-4">
        <label htmlFor="migration-cost" className="block text-sm font-medium text-slate-300">
          Migration cost (USD, one-time)
        </label>
        <input
          id="migration-cost"
          type="number"
          value={migrationCost}
          onChange={(event) => onMigrationCostChange(event.target.value)}
          aria-invalid={migrationError ? true : undefined}
          className="mt-1 w-full rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-blue-500 focus:outline-none"
        />
        {migrationError && <p className="mt-1 text-xs text-red-400">{migrationError}</p>}
        <p className="mt-1 text-xs text-slate-500">
          One-time transition expense; kept separate from recurring savings.
        </p>
      </div>
    </div>
  );
}
