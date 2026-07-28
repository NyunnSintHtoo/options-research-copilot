"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useRef, useState } from "react";
import Nav from "@/components/Nav";
import PricingCard from "@/components/PricingCard";
import {
  ApiError,
  chat,
  clearSession,
  getToken,
  PricingResult,
  SourceChunk,
} from "@/lib/api";

interface Message {
  role: "user" | "assistant";
  text?: string;
  model?: string | null;
  pricing?: PricingResult | null;
  sources?: SourceChunk[];
  error?: boolean;
}

const SUGGESTIONS = [
  "Why are out-of-the-money index puts so expensive?",
  "Price a 6-month call, spot 100, strike 105, vol 25%, rate 4%",
  "Use Monte Carlo to price a 3-month put, spot 50, strike 45, vol 30%",
  "When is early exercise of an American put optimal?",
];

export default function ChatPage() {
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [activeSources, setActiveSources] = useState<SourceChunk[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!getToken()) router.replace("/login");
    else setReady(true);
  }, [router]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  async function send(query: string) {
    if (!query.trim() || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text: query }]);
    setBusy(true);
    try {
      const res = await chat(query);
      if (res.kind === "pricing" && res.pricing) {
        setMessages((m) => [...m, { role: "assistant", pricing: res.pricing }]);
      } else {
        setMessages((m) => [
          ...m,
          {
            role: "assistant",
            text: res.answer ?? "",
            model: res.model,
            sources: res.sources,
          },
        ]);
        setActiveSources(res.sources);
      }
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        clearSession();
        router.replace("/login");
        return;
      }
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          text:
            err instanceof ApiError
              ? err.message
              : "Could not reach the API. Is the backend running on port 8000?",
          error: true,
        },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send(input);
  }

  if (!ready) return <div className="min-h-screen bg-paper" />;

  return (
    <div className="flex h-screen flex-col bg-paper">
      <Nav />
      <div className="mx-auto flex w-full max-w-6xl flex-1 gap-6 overflow-hidden px-6 py-6">
        {/* ------- chat canvas ------- */}
        <section className="flex min-w-0 flex-1 flex-col rounded-lg border hairline bg-white shadow-sm">
          <div className="flex-1 space-y-5 overflow-y-auto p-6">
            {messages.length === 0 && (
              <div className="flex h-full flex-col items-center justify-center text-center">
                <p className="font-display text-2xl font-semibold text-ink">
                  Ask the desk.
                </p>
                <p className="mt-2 max-w-md text-sm text-ink-secondary">
                  Research questions get cited answers from the corpus. Pricing
                  questions get routed to the quantitative engines.
                </p>
                <div className="mt-6 grid gap-2 sm:grid-cols-2">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      onClick={() => send(s)}
                      className="rounded-lg border hairline bg-paper px-3.5 py-2 text-left text-xs text-ink-secondary transition-colors hover:border-accent hover:text-accent"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m, i) =>
              m.role === "user" ? (
                <div key={i} className="flex justify-end">
                  <div className="max-w-[80%] rounded-lg bg-wash px-4 py-2.5 text-sm leading-relaxed text-indigo-900">
                    {m.text}
                  </div>
                </div>
              ) : m.pricing ? (
                <div key={i} className="max-w-[95%]">
                  <PricingCard result={m.pricing} />
                </div>
              ) : (
                <div
                  key={i}
                  className={`max-w-[85%] rounded-lg border-l-2 py-1 pl-4 ${
                    m.error ? "border-error" : "border-accent"
                  }`}
                >
                  <p
                    className={`text-sm leading-relaxed ${
                      m.error ? "text-error" : "text-ink"
                    }`}
                  >
                    {m.text}
                  </p>
                  {m.model && (
                    <p className="mt-1.5 text-[11px] text-ink-muted">
                      {m.model === "extractive-fallback"
                        ? "extractive answerer (no API key) · citations refer to the sources panel"
                        : `generated by ${m.model} · citations refer to the sources panel`}
                    </p>
                  )}
                </div>
              ),
            )}

            {busy && (
              <div className="max-w-[85%] rounded-lg border-l-2 border-accent py-1 pl-4">
                <p className="animate-pulse text-sm text-ink-muted">Thinking…</p>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          <form onSubmit={onSubmit} className="border-t hairline p-4">
            <div className="flex gap-3">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about parity, skew, Greeks — or ask for a price…"
                className="flex-1 rounded-lg border hairline bg-paper px-4 py-2.5 text-sm text-ink outline-none placeholder:text-ink-muted focus:border-accent"
              />
              <button
                type="submit"
                disabled={busy || !input.trim()}
                className="rounded-lg bg-accent px-5 py-2.5 text-sm font-medium text-white shadow-sm transition-colors hover:bg-accent-hover disabled:opacity-50"
              >
                Send
              </button>
            </div>
          </form>
        </section>

        {/* ------- sources panel ------- */}
        <aside className="hidden w-80 shrink-0 flex-col overflow-hidden lg:flex">
          <p className="section-label mb-3">Sources</p>
          <div className="flex-1 space-y-3 overflow-y-auto pb-2">
            {activeSources.length === 0 ? (
              <div className="rounded-lg border hairline bg-white p-4 text-xs leading-relaxed text-ink-muted shadow-sm">
                Retrieved passages appear here with their fusion scores after
                each research answer.
              </div>
            ) : (
              activeSources.map((s, i) => (
                <div
                  key={s.id}
                  className="rounded-lg border hairline bg-white p-4 shadow-sm"
                >
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="text-xs font-medium text-ink">
                      [{i + 1}] {s.section}
                    </span>
                    <span className="shrink-0 rounded-full bg-wash px-2 py-0.5 text-[11px] font-medium text-accent tabular-nums">
                      {s.score.toFixed(3)}
                    </span>
                  </div>
                  <p className="text-[11px] text-ink-muted">{s.doc}</p>
                  <p className="mt-2 line-clamp-4 text-xs leading-relaxed text-ink-secondary">
                    {s.text}
                  </p>
                  <p className="mt-2 text-[10px] text-ink-muted tabular-nums">
                    {s.bm25_rank != null && `bm25 #${s.bm25_rank}`}
                    {s.bm25_rank != null && s.dense_rank != null && " · "}
                    {s.dense_rank != null && `dense #${s.dense_rank}`}
                  </p>
                </div>
              ))
            )}
          </div>
        </aside>
      </div>
    </div>
  );
}
