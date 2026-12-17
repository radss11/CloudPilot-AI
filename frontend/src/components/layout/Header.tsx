import { SyntheticDataBadge } from '../common/SyntheticDataBadge';

/** Page header. Shows the synthetic-data notice on every page. */
export function Header() {
  return (
    <header className="border-b border-slate-700 bg-slate-800 px-6 py-4">
      <SyntheticDataBadge />
    </header>
  );
}
