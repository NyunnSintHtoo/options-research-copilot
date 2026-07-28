import Link from "next/link";
import Nav from "@/components/Nav";

const features = [
  {
    title: "Hybrid retrieval",
    body: "BM25 and dense retrieval fused with reciprocal rank fusion, then re-ranked. Every answer cites the exact corpus passages it drew from.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="#4f46e5" strokeWidth="1.8" className="h-6 w-6">
        <circle cx="10.5" cy="10.5" r="6.5" />
        <path d="M15.5 15.5 21 21" strokeLinecap="round" />
        <path d="M8 10.5h5M10.5 8v5" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    title: "Agentic pricing",
    body: "Pricing questions are routed to a quantitative agent: schema-validated parameter extraction, Black-Scholes or Monte Carlo engines, retries, and a deterministic fallback.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="#4f46e5" strokeWidth="1.8" className="h-6 w-6">
        <path d="M3 20 9 13l4 3.5L21 8" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M15.5 8H21v5.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    title: "Grounded answers",
    body: "Claude-generated answers when an API key is configured; a deterministic extractive answerer with the same citation format when running fully offline.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="#4f46e5" strokeWidth="1.8" className="h-6 w-6">
        <path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 0-3 3V4Z" strokeLinejoin="round" />
        <path d="M9 9h6M9 13h4" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    title: "Measured retrieval",
    body: "A hand-labeled 150-question benchmark scores every retrieval mode on Recall@5 and MRR, so the hybrid pipeline's gains are demonstrated, not asserted.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="#4f46e5" strokeWidth="1.8" className="h-6 w-6">
        <path d="M4 20V10M10 20V4M16 20v-8M22 20H2" strokeLinecap="round" />
      </svg>
    ),
  },
];

export default function Home() {
  return (
    <div className="min-h-screen bg-paper">
      <Nav />
      <main className="mx-auto max-w-6xl px-6">
        <section className="py-20 sm:py-28">
          <p className="section-label mb-5">Full-stack RAG · FastAPI · Next.js</p>
          <h1 className="font-display max-w-3xl text-5xl font-semibold leading-[1.08] tracking-tight text-ink sm:text-6xl">
            A research desk for options &amp; derivatives.
          </h1>
          <p className="mt-6 max-w-2xl text-lg leading-relaxed text-ink-secondary">
            Ask about parity, skew, Greeks, or market mechanics and get answers
            grounded in a curated corpus with inline citations. Ask for a price
            and an agent extracts the parameters, validates them, and runs
            Black-Scholes or Monte Carlo — with standard errors to prove it.
          </p>
          <div className="mt-9 flex items-center gap-4">
            <Link
              href="/chat"
              className="rounded-lg bg-accent px-5 py-2.5 text-sm font-medium text-white shadow-sm transition-colors hover:bg-accent-hover"
            >
              Open the workspace
            </Link>
            <Link
              href="/eval"
              className="rounded-lg border hairline bg-white px-5 py-2.5 text-sm font-medium text-ink-secondary shadow-sm transition-colors hover:text-ink"
            >
              See the evaluation
            </Link>
          </div>
        </section>

        <div className="border-t hairline" />

        <section className="py-16">
          <p className="section-label mb-8">What&apos;s inside</p>
          <div className="grid gap-5 sm:grid-cols-2">
            {features.map((f) => (
              <div
                key={f.title}
                className="rounded-lg border hairline bg-white p-6 shadow-sm"
              >
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-lg bg-wash">
                  {f.icon}
                </div>
                <h2 className="font-display text-xl font-semibold text-ink">
                  {f.title}
                </h2>
                <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
                  {f.body}
                </p>
              </div>
            ))}
          </div>
        </section>

        <div className="border-t hairline" />

        <section className="grid gap-8 py-16 sm:grid-cols-3">
          <div>
            <p className="font-display text-3xl font-semibold text-accent tabular-nums">101</p>
            <p className="mt-1 text-sm text-ink-secondary">
              chunked corpus passages across ten curated finance documents
            </p>
          </div>
          <div>
            <p className="font-display text-3xl font-semibold text-accent tabular-nums">150</p>
            <p className="mt-1 text-sm text-ink-secondary">
              hand-labeled benchmark questions scoring Recall@5 and MRR
            </p>
          </div>
          <div>
            <p className="font-display text-3xl font-semibold text-accent tabular-nums">2</p>
            <p className="mt-1 text-sm text-ink-secondary">
              pricing engines — closed-form Black-Scholes and antithetic Monte Carlo
            </p>
          </div>
        </section>
      </main>
      <footer className="border-t hairline">
        <div className="mx-auto max-w-6xl px-6 py-8 text-xs text-ink-muted">
          Educational demo — not investment advice. FastAPI · Next.js · pgvector ·
          deterministic local mode with no external services.
        </div>
      </footer>
    </div>
  );
}
