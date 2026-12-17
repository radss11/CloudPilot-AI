import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import App from './App';

const routerFuture = { v7_startTransition: true, v7_relativeSplatPath: true } as const;

function renderAt(route: string) {
  return render(
    <MemoryRouter initialEntries={[route]} future={routerFuture}>
      <App />
    </MemoryRouter>,
  );
}

describe('App routing and layout', () => {
  it('renders the overview page at the root route', () => {
    renderAt('/');
    expect(screen.getByRole('heading', { name: 'Overview' })).toBeInTheDocument();
  });

  it('navigates to the optimization page via the sidebar', async () => {
    const user = userEvent.setup();
    renderAt('/');
    await user.click(screen.getByRole('link', { name: 'Optimization' }));
    expect(
      screen.getByRole('heading', { name: 'Optimization' }),
    ).toBeInTheDocument();
  });

  it('navigates to the estimator page via the sidebar', async () => {
    const user = userEvent.setup();
    renderAt('/');
    await user.click(screen.getByRole('link', { name: 'Estimator' }));
    expect(
      screen.getByRole('heading', { name: 'Infrastructure Cost Estimator' }),
    ).toBeInTheDocument();
  });

  it('shows the synthetic-data badge on every route', () => {
    for (const route of ['/', '/optimization', '/estimator']) {
      const { unmount } = renderAt(route);
      expect(screen.getByText(/synthetic data/i)).toBeInTheDocument();
      expect(screen.getByRole('heading', { level: 1 })).toBeInTheDocument();
      unmount();
    }
  });
});
