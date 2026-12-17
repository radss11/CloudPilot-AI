/** Region/currency chips, pricing sources, assumptions, and the pricing disclaimer. */

interface PricingDisclaimerProps {
  currency: string;
  region: string;
  pricingSources: string[];
  disclaimer: string;
  assumptions?: string[];
}

export function PricingDisclaimer({
  currency,
  region,
  pricingSources,
  disclaimer,
  assumptions,
}: PricingDisclaimerProps) {
  return (
    <section className="rounded-lg border border-slate-700 bg-slate-800 p-4">
      <p className="text-xs font-medium text-slate-400">
        Region {region} · Currency {currency} · Illustrative demo pricing — not official AWS prices.
      </p>
      <p className="mt-2 text-xs italic text-slate-400">{disclaimer}</p>
      <details className="mt-2">
        <summary className="cursor-pointer text-xs font-medium text-blue-300">
          Pricing sources and assumptions
        </summary>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-slate-400">
          {pricingSources.map((source) => (
            <li key={source}>{source}</li>
          ))}
          {assumptions?.map((assumption) => (
            <li key={assumption}>{assumption}</li>
          ))}
        </ul>
      </details>
    </section>
  );
}
