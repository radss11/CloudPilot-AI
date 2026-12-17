/**
 * Estimator form draft state, validation, and request building.
 *
 * Mirrors the backend constraints exactly (hours 0 < h ≤ 744, counts 1–100,
 * non-negative storage/transfer, positive invocations, duration 0 < ms ≤ 900000,
 * catalog-backed instance/memory/class selections) so invalid requests are caught
 * before submission and unsupported values surface the backend's own message when
 * they still slip through.
 */

import type {
  ArchitectureOptions,
  EstimateRequest,
  EstimatorKind,
} from '../../types/api';

export interface KindFields {
  ec2: { instance_type: string; hours: string; count: string; storage: string; transfer: string };
  lambda: { invocations: string; memory: string; duration: string };
  s3: { classId: string; storage: string };
  rds: { class: string; hours: string; count: string; storage: string };
}

export interface ConfigDraft {
  kind: EstimatorKind;
  name: string;
  extraMonthly: string;
  extraOneTime: string;
  fields: KindFields;
}

export const KIND_LABELS: Record<EstimatorKind, string> = {
  ec2: 'Amazon EC2',
  lambda: 'AWS Lambda',
  s3: 'Amazon S3',
  rds: 'Amazon RDS',
};

function defaultFields(): KindFields {
  return {
    ec2: { instance_type: '', hours: '730', count: '1', storage: '0', transfer: '0' },
    lambda: { invocations: '1000000', memory: '', duration: '200' },
    s3: { classId: '', storage: '100' },
    rds: { class: '', hours: '730', count: '1', storage: '50' },
  };
}

/** Create a fresh draft for a kind. Switching kinds resets incompatible fields. */
export function createDraft(kind: EstimatorKind = 'ec2'): ConfigDraft {
  return {
    kind,
    name: '',
    extraMonthly: '0',
    extraOneTime: '0',
    fields: defaultFields(),
  };
}

function parsed(value: string): number {
  return Number(value.trim());
}

function requireNumber(errors: Record<string, string>, key: string, raw: string, predicate: (n: number) => boolean, message: string): number | undefined {
  const text = raw.trim();
  if (text === '' || Number.isNaN(Number(text))) {
    errors[key] = 'Enter a valid number.';
    return undefined;
  }
  const value = Number(text);
  if (!predicate(value)) {
    errors[key] = message;
    return undefined;
  }
  return value;
}

/**
 * Validate a draft against the catalog-backed architecture options.
 * Returns field errors keyed by input name; an empty object means the draft is valid.
 */
export function validateDraft(draft: ConfigDraft, options: ArchitectureOptions): Record<string, string> {
  const errors: Record<string, string> = {};
  const f = draft.fields;

  if (draft.extraMonthly.trim() !== '' && !(parsed(draft.extraMonthly) >= 0)) {
    errors.extraMonthly = 'Additional recurring cost must be zero or greater.';
  }
  if (draft.extraOneTime.trim() !== '' && !(parsed(draft.extraOneTime) >= 0)) {
    errors.extraOneTime = 'Additional one-time cost must be zero or greater.';
  }

  switch (draft.kind) {
    case 'ec2': {
      if (!options.options.ec2.instance_types.includes(f.ec2.instance_type)) {
        errors.instance_type = 'Select a supported instance type.';
      }
      requireNumber(errors, 'hours', f.ec2.hours, (n) => n > 0 && n <= 744, 'Hours must be greater than 0 and at most 744 per month.');
      requireNumber(errors, 'count', f.ec2.count, (n) => Number.isInteger(n) && n >= 1 && n <= 100, 'Instance count must be a whole number between 1 and 100.');
      requireNumber(errors, 'storage', f.ec2.storage, (n) => n >= 0, 'Storage must be zero or greater (GB).');
      requireNumber(errors, 'transfer', f.ec2.transfer, (n) => n >= 0, 'Data transfer must be zero or greater (GB).');
      break;
    }
    case 'lambda': {
      const memory = requireNumber(errors, 'memory', f.lambda.memory, () => true, '');
      if (memory === undefined) {
        errors.memory = 'Select a memory configuration.';
      } else if (!options.options.lambda.memory_options.some((m) => m.memory_mb === memory)) {
        errors.memory = 'Select a supported memory configuration.';
      }
      requireNumber(
        errors,
        'invocations',
        f.lambda.invocations,
        (n) => Number.isInteger(n) && n > 0 && n <= 10_000_000_000,
        'Invocations must be a positive whole number up to 10,000,000,000.',
      );
      requireNumber(errors, 'duration', f.lambda.duration, (n) => n > 0 && n <= 900000, 'Duration must be greater than 0 and at most 900000 ms.');
      break;
    }
    case 's3': {
      if (!options.options.s3.storage_classes.some((c) => c.class_id === f.s3.classId)) {
        errors.classId = 'Select a supported storage class.';
      }
      requireNumber(errors, 'storage', f.s3.storage, (n) => n >= 0, 'Storage must be zero or greater (GB).');
      break;
    }
    case 'rds': {
      if (!options.options.rds.instance_classes.includes(f.rds.class)) {
        errors.class = 'Select a supported database instance class.';
      }
      requireNumber(errors, 'hours', f.rds.hours, (n) => n > 0 && n <= 744, 'Hours must be greater than 0 and at most 744 per month.');
      requireNumber(errors, 'count', f.rds.count, (n) => Number.isInteger(n) && n >= 1 && n <= 100, 'Instance count must be a whole number between 1 and 100.');
      requireNumber(errors, 'storage', f.rds.storage, (n) => n >= 0, 'Storage must be zero or greater (GB).');
      break;
    }
  }
  return errors;
}

/** Build the backend request from a validated draft; returns null when invalid. */
export function buildEstimateRequest(draft: ConfigDraft, options: ArchitectureOptions): EstimateRequest | null {
  if (Object.keys(validateDraft(draft, options)).length > 0) return null;
  const f = draft.fields;
  const extraMonthly = parsed(draft.extraMonthly.trim() === '' ? '0' : draft.extraMonthly);
  const extraOneTime = parsed(draft.extraOneTime.trim() === '' ? '0' : draft.extraOneTime);
  const name = draft.name.trim() === '' ? undefined : draft.name.trim();
  const base = { name, extra_monthly_usd: extraMonthly, extra_one_time_usd: extraOneTime };

  switch (draft.kind) {
    case 'ec2':
      return {
        ...base,
        kind: 'ec2',
        instance_type: f.ec2.instance_type,
        monthly_running_hours: parsed(f.ec2.hours),
        instance_count: parsed(f.ec2.count),
        storage_gb: parsed(f.ec2.storage),
        data_transfer_out_gb: parsed(f.ec2.transfer),
      };
    case 'lambda':
      return {
        ...base,
        kind: 'lambda',
        monthly_invocations: parsed(f.lambda.invocations),
        memory_mb: parsed(f.lambda.memory),
        average_duration_ms: parsed(f.lambda.duration),
      };
    case 's3':
      return {
        ...base,
        kind: 's3',
        storage_class: f.s3.classId,
        storage_gb: parsed(f.s3.storage),
      };
    case 'rds':
      return {
        ...base,
        kind: 'rds',
        instance_class: f.rds.class,
        monthly_running_hours: parsed(f.rds.hours),
        instance_count: parsed(f.rds.count),
        storage_gb: parsed(f.rds.storage),
      };
  }
}
