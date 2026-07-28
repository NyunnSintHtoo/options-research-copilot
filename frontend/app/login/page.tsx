"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { ApiError, login, register, setSession } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const fn = mode === "login" ? login : register;
      const res = await fn(email, password);
      setSession(res.access_token, res.email);
      router.push("/chat");
    } catch (err) {
      if (err instanceof ApiError) setError(err.message);
      else setError("Could not reach the API. Is the backend running on port 8000?");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-paper px-6">
      <div className="w-full max-w-md">
        <Link href="/" className="mb-8 block text-center">
          <span className="font-display text-2xl font-semibold tracking-tight text-ink">
            Options Research Copilot
          </span>
        </Link>

        <div className="rounded-lg border hairline bg-white p-8 shadow-sm">
          <div className="mb-6 flex rounded-lg bg-paper p-1 text-sm">
            {(["login", "register"] as const).map((m) => (
              <button
                key={m}
                onClick={() => {
                  setMode(m);
                  setError(null);
                }}
                className={`flex-1 rounded-md py-1.5 font-medium transition-colors ${
                  mode === m
                    ? "bg-white text-accent shadow-sm"
                    : "text-ink-secondary hover:text-ink"
                }`}
                type="button"
              >
                {m === "login" ? "Sign in" : "Create account"}
              </button>
            ))}
          </div>

          <h1 className="font-display text-xl font-semibold text-ink">
            {mode === "login" ? "Welcome back" : "Join the research desk"}
          </h1>
          <p className="mt-1 text-sm text-ink-secondary">
            {mode === "login"
              ? "Sign in to open the chat workspace."
              : "Register with any email — this is a self-contained demo."}
          </p>

          <form onSubmit={submit} className="mt-6 space-y-4">
            <div>
              <label className="section-label mb-1.5 block" htmlFor="email">
                Email
              </label>
              <input
                id="email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border hairline bg-white px-3.5 py-2 text-sm text-ink outline-none placeholder:text-ink-muted focus:border-accent"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="section-label mb-1.5 block" htmlFor="password">
                Password
              </label>
              <input
                id="password"
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-lg border hairline bg-white px-3.5 py-2 text-sm text-ink outline-none placeholder:text-ink-muted focus:border-accent"
                placeholder="At least 8 characters"
              />
            </div>

            {error && (
              <p className="rounded-lg bg-red-50 px-3.5 py-2 text-sm text-error">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-lg bg-accent py-2.5 text-sm font-medium text-white shadow-sm transition-colors hover:bg-accent-hover disabled:opacity-60"
            >
              {busy
                ? "Working…"
                : mode === "login"
                  ? "Sign in"
                  : "Create account"}
            </button>
          </form>
        </div>

        <p className="mt-6 text-center text-xs text-ink-muted">
          JWT-authenticated · rate limited · runs fully offline without an API key
        </p>
      </div>
    </div>
  );
}
