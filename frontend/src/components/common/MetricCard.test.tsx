/** Tests for the MetricCard component: rendering and delta colouring. */

import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MetricCard } from './MetricCard';

describe('MetricCard', () => {
  it('renders label, value, and sublabel', () => {
    render(
      <MetricCard label="Total spend" value="$455.28" sublabel="2 finding(s)" />,
    );
    expect(screen.getByText('Total spend')).toBeInTheDocument();
    expect(screen.getByText('$455.28')).toBeInTheDocument();
    expect(screen.getByText('2 finding(s)')).toBeInTheDocument();
  });

  it('colours a favourable delta green', () => {
    render(
      <MetricCard
        label="Spend change"
        value="$455.28"
        delta={{ text: '-4.59% vs previous month', favourable: true }}
      />,
    );
    const delta = screen.getByText('-4.59% vs previous month');
    expect(delta.className).toContain('text-green-400');
  });

  it('colours an unfavourable delta red', () => {
    render(
      <MetricCard
        label="Spend change"
        value="$455.28"
        delta={{ text: '+4.59% vs previous month', favourable: false }}
      />,
    );
    const delta = screen.getByText('+4.59% vs previous month');
    expect(delta.className).toContain('text-red-400');
  });

  it('renders no delta element when delta is omitted', () => {
    render(<MetricCard label="Savings" value="$16.70" />);
    expect(screen.queryByText(/vs previous month/)).not.toBeInTheDocument();
  });
});
