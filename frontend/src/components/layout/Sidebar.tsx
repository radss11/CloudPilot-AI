import { NavLink } from 'react-router-dom';
import { ROUTES } from '../../constants/routes';

/** Primary navigation. Highlights the route that is currently active. */
export function Sidebar() {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `block rounded-md px-3 py-2 text-sm font-medium ${
      isActive ? 'bg-blue-500 text-white' : 'text-slate-300 hover:bg-slate-800'
    }`;

  return (
    <aside className="flex w-56 shrink-0 flex-col gap-1 border-r border-slate-700 bg-slate-800 p-4">
      <span className="mb-4 text-lg font-semibold text-blue-400">CloudPilot AI</span>
      <NavLink to={ROUTES.overview} end className={linkClass}>
        Overview
      </NavLink>
      <NavLink to={ROUTES.optimization} className={linkClass}>
        Optimization
      </NavLink>
      <NavLink to={ROUTES.estimator} className={linkClass}>
        Estimator
      </NavLink>
    </aside>
  );
}
