"use client";

import { useEffect, useState } from "react";
import Nav from "@/components/Nav";
import { EvalResults, fetchEval, fetchHealth, HealthInfo } from "@/lib/api";

const CONFIG_ORDER = ["bm25", "dense", "hybrid", "hybrid+rerank"];
const CONFIG_LABELS: Record<string, string> = {
  bm25: "BM25 only",
  dense: "Dense only",
  hybrid: "Hybrid (RRF)",
  "hybrid+rerank": "Hybrid + re-rank",
};

function Bar({
  label,
  value,
  highlight,
}: {
  label: string;
  value: number;
  highlight: boolean;
}) {
  return (
    <div className="flex items-center gap-3">
      <span className="w-36 shrink-0 text-sm text-ink-secondary">{label}</span>
      <div className="h-5 flex-1 overflow-hidden rounded bg-paper">
        <div
          className={`h-full rounded transition-all ${
            highlight ? "bg-accent" : "bg-slate-300"
          }`}
          style={{ width: `${Math.max(value * 100, 2)}%` }}
        />
      </div>
      <span
        className={`w-16 shrink-0 text-right text-sm tabular-nums ${
          highlight ? "font-semibold text-accent" : "text-ink-secondary"
        }`}
      >
        {value.toFixed(4)}
      </span>
    </div>
  );
}

export default function EvalPage() {
  const [data, setData] = useState<EvalResults | null>(null);
  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchEval()
      .then(setData)
      .catch(() =>
        setError("Could not reach the API. Is the backend running on port 8000?"),
      );
    fetchHealth().then(setHealth).catch(() => {});
  }, []);

  const configs = data?.configs ?? {};
  const names = CONFIG_ORDER.filter((n) => n in configs);

  return (
    <div className="min-h-screen bg-paper">
      <Nav />
      <main className="mx-auto max-w-4xl px-6 py-12">
        <p className="section-label mb-3">Retrieval evaluation</p>
        <h1 className="font-display text-4xl font-semibold tracking-tight text-ink">
          Measured, not asserted.
        </h1>
        <p className="mt-4 max-w-2xl text-ink-secondary">
          Every retrieval configuration is scored against a hand-labeled
          benchmark of {data?.n_questions ?? 150} questions over the{" "}
          {data?.n_chunks ?? "~100"}-chunk corpus. Recall@5 asks whether a
          relevant passage made the top five; MRR rewards putting it first.
        </p>

        {error && (
          <p className="mt-8 rounded-lg border hairline bg-white p-4 text-sm text-error shadow-sm">
            {error}
          </p>
        )}

        {data && !data.available && (
          <p className="mt-8 rounded-lg border hairline bg-white p-4 text-sm text-ink-secondary shadow-sm">
            No results yet — run <code className="text-accent">python eval/run_eval.py</code>{" "}
            in the backend.
          </p>
        )}

        {names.length > 0 && (
          <>
            <div className="mt-10 rounded-lg border hairline bg-white p-6 shadow-sm">
              <div className="mb-5 flex items-baseline justify-between">
                <h2 className="font-display text-xl font-semibold text-ink">
                  Recall@{data?.k ?? 5}
                </h2>
                <span className="text-xs text-ink-muted">
                  share of questions with a relevant passage in the top {data?.k ?? 5}
                </span>
              </div>
              <div className="space-y-3">
                {names.map((n) => (
                  <Bar
                    key={n}
                    label={CONFIG_LABELS[n] ?? n}
                    value={configs[n].recall_at_5}
                    highlight={n === "hybrid+rerank"}
                  />
                ))}
              </div>
            </div>

            <div className="mt-6 rounded-lg border hairline bg-white p-6 shadow-sm">
              <div className="mb-5 flex items-baseline justify-between">
                <h2 className="font-display text-xl font-semibold text-ink">
                  Mean Reciprocal Rank
                </h2>
                <span className="text-xs text-ink-muted">
                  1 / rank of the first relevant passage, averaged
                </span>
              </div>
              <div className="space-y-3">
                {names.map((n) => (
                  <Bar
                    key={n}
                    label={CONFIG_LABELS[n] ?? n}
                    value={configs[n].mrr}
                    highlight={n === "hybrid+rerank"}
                  />
                ))}
              </div>
            </div>

            <div className="mt-6 overflow-x-auto rounded-lg border hairline bg-white shadow-sm">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b hairline bg-paper text-left">
                    <th className="section-label px-4 py-2.5 font-semibold">Configuration</th>
                    <th className="section-label px-4 py-2.5 font-semibold">Recall@5</th>
                    <th className="section-label px-4 py-2.5 font-semibold">MRR</th>
                    <th className="section-label px-4 py-2.5 font-semibold">Hits</th>
                  </tr>
                </thead>
                <tbody className="tabular-nums">
                  {names.map((n) => (
                    <tr key={n} className="border-b hairline last:border-0">
                      <td className="px-4 py-2.5 text-ink">
                        {CONFIG_LABELS[n] ?? n}
                        {n === "hybrid+rerank" && (
                          <span className="ml-2 rounded-full bg-wash px-2 py-0.5 text-[11px] font-medium text-accent">
                            production path
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-2.5 text-ink">{configs[n].recall_at_5.toFixed(4)}</td>
                      <td className="px-4 py-2.5 text-ink">{configs[n].mrr.toFixed(4)}</td>
                      <td className="px-4 py-2.5 text-ink-secondary">
                        {configs[n].hits}/{configs[n].n}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <p className="mt-4 text-xs text-ink-muted">
              Evaluated {data?.date} over {data?.n_chunks} indexed chunks
              {health &&
                ` · live index: ${health.chunks_indexed} chunks (${health.storage}, ${health.llm})`}
              . Reproduce with <code>python ingest.py &amp;&amp; python eval/run_eval.py</code>.
            </p>
          </>
        )}
      </main>
    </div>
  );
}
