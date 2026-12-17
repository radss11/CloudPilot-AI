/** Radio group selecting which infrastructure service to estimate. */

import type { EstimatorKind } from '../../types/api';
import { KIND_LABELS } from './config';

const KIND_ORDER: EstimatorKind[] = ['ec2', 'lambda', 's3', 'rds'];

interface ServiceSelectorProps {
  value: EstimatorKind;
  onChange: (kind: EstimatorKind) => void;
  idPrefix: string;
}

export function ServiceSelector({ value, onChange, idPrefix }: ServiceSelectorProps) {
  return (
    <fieldset>
      <legend className="mb-2 text-sm font-medium text-slate-300">Service</legend>
      <div className="flex flex-wrap gap-3">
        {KIND_ORDER.map((kind) => {
          const id = `${idPrefix}-kind-${kind}`;
          return (
            <label key={kind} htmlFor={id} className="flex cursor-pointer items-center gap-2 text-sm text-slate-300">
              <input
                id={id}
                type="radio"
                name={`${idPrefix}-kind`}
                value={kind}
                checked={value === kind}
                onChange={() => onChange(kind)}
                className="h-4 w-4 accent-blue-500"
              />
              {KIND_LABELS[kind]}
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
