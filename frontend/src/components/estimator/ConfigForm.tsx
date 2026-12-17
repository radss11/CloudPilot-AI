/** Configuration form for one infrastructure alternative (per-kind fields + extras). */

import type { ArchitectureOptions } from '../../types/api';
import type { ConfigDraft } from './config';
import { KIND_LABELS } from './config';

interface ConfigFormProps {
  draft: ConfigDraft;
  onChange: (next: ConfigDraft) => void;
  options: ArchitectureOptions;
  errors: Record<string, string>;
  idPrefix: string;
}

interface FieldProps {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  hint?: string;
  error?: string;
  type?: string;
}

function Field({ id, label, value, onChange, hint, error, type = 'number' }: FieldProps) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-slate-300">
        {label}
      </label>
      <input
        id={id}
        type={type}
        inputMode={type === 'number' ? 'decimal' : undefined}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        aria-invalid={error ? true : undefined}
        className="mt-1 w-full rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-blue-500 focus:outline-none"
      />
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
      {error && <p className="mt-1 text-xs text-red-400">{error}</p>}
    </div>
  );
}

function SelectField({
  id,
  label,
  value,
  onChange,
  options,
  error,
  placeholder,
}: FieldProps & { options: { value: string; label: string }[]; placeholder: string }) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-slate-300">
        {label}
      </label>
      <select
        id={id}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        aria-invalid={error ? true : undefined}
        className="mt-1 w-full rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-blue-500 focus:outline-none"
      >
        <option value="">{placeholder}</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      {error && <p className="mt-1 text-xs text-red-400">{error}</p>}
    </div>
  );
}

export function ConfigForm({ draft, onChange, options, errors, idPrefix }: ConfigFormProps) {
  const f = draft.fields;
  const set = (patch: Partial<ConfigDraft>) => onChange({ ...draft, ...patch });
  const setFields = (patch: Partial<ConfigDraft['fields']>) =>
    onChange({ ...draft, fields: { ...draft.fields, ...patch } });

  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <Field
          id={`${idPrefix}-name`}
          label="Name (optional)"
          type="text"
          value={draft.name}
          onChange={(name) => set({ name })}
          hint="Used as the label in comparison results."
        />
        <Field
          id={`${idPrefix}-extra-monthly`}
          label="Additional recurring cost (USD/month)"
          value={draft.extraMonthly}
          onChange={(extraMonthly) => set({ extraMonthly })}
          hint="Incremental supporting cost not covered by the fields above."
          error={errors.extraMonthly}
        />
      </div>

      {draft.kind === 'ec2' && (
        <div className="grid gap-4 sm:grid-cols-2">
          <SelectField
            id={`${idPrefix}-instance-type`}
            label="Instance type"
            value={f.ec2.instance_type}
            onChange={(instance_type) => setFields({ ec2: { ...f.ec2, instance_type } })}
            options={options.options.ec2.instance_types.map((t) => ({ value: t, label: t }))}
            placeholder="Select an instance type"
            error={errors.instance_type}
          />
          <Field
            id={`${idPrefix}-hours`}
            label="Monthly running hours"
            value={f.ec2.hours}
            onChange={(hours) => setFields({ ec2: { ...f.ec2, hours } })}
            hint="Per instance; maximum 744 (31-day month)."
            error={errors.hours}
          />
          <Field
            id={`${idPrefix}-count`}
            label="Instance count"
            value={f.ec2.count}
            onChange={(count) => setFields({ ec2: { ...f.ec2, count } })}
            hint="Whole number between 1 and 100."
            error={errors.count}
          />
          <Field
            id={`${idPrefix}-storage`}
            label="Storage (GB)"
            value={f.ec2.storage}
            onChange={(storage) => setFields({ ec2: { ...f.ec2, storage } })}
            hint="Total gp3 volume provisioned across instances."
            error={errors.storage}
          />
          <Field
            id={`${idPrefix}-transfer`}
            label="Data transfer out (GB)"
            value={f.ec2.transfer}
            onChange={(transfer) => setFields({ ec2: { ...f.ec2, transfer } })}
            hint="Monthly egress volume."
            error={errors.transfer}
          />
        </div>
      )}

      {draft.kind === 'lambda' && (
        <div className="grid gap-4 sm:grid-cols-2">
          <Field
            id={`${idPrefix}-invocations`}
            label="Monthly invocations"
            value={f.lambda.invocations}
            onChange={(invocations) => setFields({ lambda: { ...f.lambda, invocations } })}
            hint="Whole number of function calls per month."
            error={errors.invocations}
          />
          <SelectField
            id={`${idPrefix}-memory`}
            label="Memory configuration"
            value={f.lambda.memory}
            onChange={(memory) => setFields({ lambda: { ...f.lambda, memory } })}
            options={options.options.lambda.memory_options.map((m) => ({
              value: String(m.memory_mb),
              label: `${m.memory_mb} MB`,
            }))}
            placeholder="Select a memory size"
            error={errors.memory}
          />
          <Field
            id={`${idPrefix}-duration`}
            label="Average execution duration (ms)"
            value={f.lambda.duration}
            onChange={(duration) => setFields({ lambda: { ...f.lambda, duration } })}
            hint="Milliseconds; maximum 900000 ms per invocation."
            error={errors.duration}
          />
        </div>
      )}

      {draft.kind === 's3' && (
        <div className="grid gap-4 sm:grid-cols-2">
          <SelectField
            id={`${idPrefix}-class`}
            label="Storage class"
            value={f.s3.classId}
            onChange={(classId) => setFields({ s3: { ...f.s3, classId } })}
            options={options.options.s3.storage_classes.map((c) => ({
              value: c.class_id,
              label: c.storage_class,
            }))}
            placeholder="Select a storage class"
            error={errors.classId}
          />
          <Field
            id={`${idPrefix}-storage`}
            label="Storage volume (GB)"
            value={f.s3.storage}
            onChange={(storage) => setFields({ s3: { ...f.s3, storage } })}
            hint="Stored volume assumed constant through the month."
            error={errors.storage}
          />
          <p className="text-xs text-slate-500 sm:col-span-2">
            Estimate covers storage cost only; request, retrieval, monitoring, and
            minimum-duration charges are excluded.
          </p>
        </div>
      )}

      {draft.kind === 'rds' && (
        <div className="grid gap-4 sm:grid-cols-2">
          <SelectField
            id={`${idPrefix}-rds-class`}
            label="Database instance class"
            value={f.rds.class}
            onChange={(value) => setFields({ rds: { ...f.rds, class: value } })}
            options={options.options.rds.instance_classes.map((c) => ({ value: c, label: c }))}
            placeholder="Select an instance class"
            error={errors.class}
          />
          <Field
            id={`${idPrefix}-rds-hours`}
            label="Monthly running hours"
            value={f.rds.hours}
            onChange={(hours) => setFields({ rds: { ...f.rds, hours } })}
            hint="Per instance; maximum 744 (31-day month)."
            error={errors.hours}
          />
          <Field
            id={`${idPrefix}-rds-count`}
            label="Instance count"
            value={f.rds.count}
            onChange={(count) => setFields({ rds: { ...f.rds, count } })}
            hint="Whole number between 1 and 100."
            error={errors.count}
          />
          <Field
            id={`${idPrefix}-rds-storage`}
            label="Storage (GB)"
            value={f.rds.storage}
            onChange={(storage) => setFields({ rds: { ...f.rds, storage } })}
            hint="Total gp2 storage allocated."
            error={errors.storage}
          />
        </div>
      )}

      <Field
        id={`${idPrefix}-extra-onetime`}
        label="Additional one-time cost (USD)"
        value={draft.extraOneTime}
        onChange={(extraOneTime) => set({ extraOneTime })}
        hint="Reported separately from recurring monthly costs."
        error={errors.extraOneTime}
      />

      <p className="text-xs text-slate-500">
        Configuring {KIND_LABELS[draft.kind]} — options come from the current pricing catalog.
      </p>
    </div>
  );
}
