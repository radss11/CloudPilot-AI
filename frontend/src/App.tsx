import { Route, Routes } from 'react-router-dom';
import { AppShell } from './components/layout/AppShell';
import { EstimatorPage } from './pages/EstimatorPage';
import { OptimizationPage } from './pages/OptimizationPage';
import { OverviewPage } from './pages/OverviewPage';
import { ROUTES } from './constants/routes';

/**
 * Application routes. The router provider (BrowserRouter in main.tsx, MemoryRouter in
 * tests) lives outside this component so the route table stays testable.
 */
export default function App() {
  return (
    <Routes>
      <Route
        path={ROUTES.overview}
        element={
          <AppShell>
            <OverviewPage />
          </AppShell>
        }
      />
      <Route
        path={ROUTES.optimization}
        element={
          <AppShell>
            <OptimizationPage />
          </AppShell>
        }
      />
      <Route
        path={ROUTES.estimator}
        element={
          <AppShell>
            <EstimatorPage />
          </AppShell>
        }
      />
    </Routes>
  );
}
