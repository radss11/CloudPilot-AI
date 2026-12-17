/**
 * Amber banner stating that the application runs on synthetic demo data and is not
 * connected to a real AWS account. Rendered in the header on every page.
 */
export function SyntheticDataBadge() {
  return (
    <div
      role="status"
      className="rounded-md border border-amber-500/40 bg-amber-500/10 px-3 py-2 text-sm text-amber-400"
    >
      ⚠ Synthetic data — demo values only. Not connected to a real AWS account.
    </div>
  );
}
