/** Placeholder shown when an API call succeeds but returns no items. */

interface EmptyStateProps {
  message: string;
}

export function EmptyState({ message }: EmptyStateProps) {
  return (
    <p className="rounded-lg border border-slate-700 bg-slate-800 p-4 text-sm text-slate-400">
      {message}
    </p>
  );
}
