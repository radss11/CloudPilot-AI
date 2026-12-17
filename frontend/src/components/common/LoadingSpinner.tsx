/** Centered spinner shown while API data is loading. */
export function LoadingSpinner() {
  return (
    <div role="status" aria-label="Loading" className="flex justify-center p-8">
      <span className="h-8 w-8 animate-spin rounded-full border-2 border-slate-600 border-t-blue-500" />
    </div>
  );
}
