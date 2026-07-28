import { PricingResult } from "@/lib/api";

function fmt(x: number, dp = 4): string {
  return x.toLocaleString("en-US", {
    minimumFractionDigits: dp,
    maximumFractionDigits: dp,
  });
}

export default function PricingCard({ result }: { result: PricingResult }) {
  const p = result.params;
  const engineLabel =
    result.engine === "black_scholes" ? "Black-Scholes" : "Monte Carlo";

  return (
    <div className="overflow-hidden rounded-lg border hairline bg-white shadow-sm">
      {/* indigo header row */}
      <div className="flex items-center justify-between bg-accent px-4 py-2.5">
        <span className="text-sm font-medium text-white">
          {engineLabel} · {p.option_type === "call" ? "Call" : "Put"}
        </span>
        <span className="rounded-full bg-white/15 px-2.5 py-0.5 text-xs text-white">
          extraction: {result.extraction.replace("_", " ")}
        </span>
      </div>

      <div className="p-4">
        <div className="flex items-baseline gap-3">
          <span className="section-label">Fair value</span>
          <span className="font-display text-3xl font-semibold text-ink tabular-nums">
            {fmt(result.price)}
          </span>
          {result.mc && (
            <span className="text-xs text-ink-muted tabular-nums">
              ± {fmt(1.96 * result.mc.std_error)} (95% CI)
            </span>
          )}
        </div>

        {/* parameters */}
        <div className="mt-4 grid grid-cols-3 gap-x-6 gap-y-2 text-sm sm:grid-cols-6">
          {[
            ["Spot", fmt(p.spot, 2)],
            ["Strike", fmt(p.strike, 2)],
            ["Expiry (y)", fmt(p.time_to_expiry, 3)],
            ["Vol", `${fmt(p.volatility * 100, 1)}%`],
            ["Rate", `${fmt(p.rate * 100, 2)}%`],
            ["Div yield", `${fmt(p.dividend_yield * 100, 2)}%`],
          ].map(([label, value]) => (
            <div key={label}>
              <p className="section-label">{label}</p>
              <p className="text-ink tabular-nums">{value}</p>
            </div>
          ))}
        </div>

        {/* Greeks table */}
        {result.greeks && (
          <div className="mt-4 overflow-x-auto rounded-lg border hairline">
            <table className="w-full text-sm tabular-nums">
              <thead>
                <tr className="border-b hairline bg-paper text-left">
                  {["Delta", "Gamma", "Theta/day", "Vega", "Rho"].map((h) => (
                    <th key={h} className="section-label px-3 py-2 font-semibold">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td className="px-3 py-2 text-ink">{fmt(result.greeks.delta)}</td>
                  <td className="px-3 py-2 text-ink">{fmt(result.greeks.gamma)}</td>
                  <td className="px-3 py-2 text-ink">{fmt(result.greeks.theta)}</td>
                  <td className="px-3 py-2 text-ink">{fmt(result.greeks.vega)}</td>
                  <td className="px-3 py-2 text-ink">{fmt(result.greeks.rho)}</td>
                </tr>
              </tbody>
            </table>
          </div>
        )}

        {/* Monte Carlo stats */}
        {result.mc && (
          <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-1 text-xs text-ink-secondary tabular-nums">
            <span>{result.mc.paths.toLocaleString()} paths</span>
            <span>{result.mc.antithetic ? "antithetic variates" : "plain sampling"}</span>
            <span>SE {fmt(result.mc.std_error, 5)}</span>
            <span>
              95% CI [{fmt(result.mc.ci_low)}, {fmt(result.mc.ci_high)}]
            </span>
          </div>
        )}

        {result.notes.length > 0 && (
          <ul className="mt-3 space-y-1 border-t hairline pt-3 text-xs text-ink-muted">
            {result.notes.map((n, i) => (
              <li key={i}>{n}</li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
