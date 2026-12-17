import '@testing-library/jest-dom';

// jsdom does not implement ResizeObserver, which Recharts' ResponsiveContainer
// relies on. Provide a minimal no-op mock so chart components mount in tests.
class ResizeObserverMock {
  observe(): void {
    /* no-op */
  }
  unobserve(): void {
    /* no-op */
  }
  disconnect(): void {
    /* no-op */
  }
}

globalThis.ResizeObserver = ResizeObserverMock as unknown as typeof ResizeObserver;
