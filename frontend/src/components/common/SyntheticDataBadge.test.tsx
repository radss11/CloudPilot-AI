import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { SyntheticDataBadge } from './SyntheticDataBadge';

describe('SyntheticDataBadge', () => {
  it('states that the app uses synthetic data', () => {
    render(<SyntheticDataBadge />);
    expect(screen.getByText(/synthetic data/i)).toBeInTheDocument();
  });

  it('states that the app is not connected to a real AWS account', () => {
    render(<SyntheticDataBadge />);
    expect(screen.getByText(/not connected to a real aws account/i)).toBeInTheDocument();
  });
});
