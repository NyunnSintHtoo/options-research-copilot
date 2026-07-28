export const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// --- identity --------------------------------------------------------------
// Anonymous-first: a per-browser UUID generated once, stored in localStorage,
// and sent as X-Anon-Id on every request. No login needed to use the app.
// The full JWT flow remains available through the /auth API endpoints; if a
// token is present in localStorage it is attached and wins on the backend.
const TOKEN_KEY = "orc_token";
const ANON_KEY = "orc_anon_id";

export function getAnonId(): string | null {
  if (typeof window === "undefined") return null;
  let id = window.localStorage.getItem(ANON_KEY);
  if (!id) {
    id =
      typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID()
        : `anon-${Date.now()}-${Math.random().toString(36).slice(2, 12)}`;
    window.localStorage.setItem(ANON_KEY, id);
  }
  return id;
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

// --- types (mirror backend Pydantic models) --------------------------------
export interface SourceChunk {
  id: string;
  doc: string;
  section: string;
  text: string;
  score: number;
  bm25_rank: number | null;
  dense_rank: number | null;
}

export interface Greeks {
  delta: number;
  gamma: number;
  theta: number;
  vega: number;
  rho: number;
}

export interface MonteCarloStats {
  paths: number;
  antithetic: boolean;
  std_error: number;
  ci_low: number;
  ci_high: number;
}

export interface OptionParams {
  spot: number;
  strike: number;
  time_to_expiry: number;
  rate: number;
  volatility: number;
  option_type: "call" | "put";
  dividend_yield: number;
}

export interface PricingResult {
  engine: "black_scholes" | "monte_carlo";
  params: OptionParams;
  price: number;
  greeks: Greeks | null;
  mc: MonteCarloStats | null;
  extraction: string;
  extraction_attempts: number;
  notes: string[];
}

export interface ChatResponse {
  kind: "answer" | "pricing";
  answer: string | null;
  sources: SourceChunk[];
  pricing: PricingResult | null;
  model: string | null;
}

export interface EvalConfigMetrics {
  recall_at_5: number;
  mrr: number;
  hits: number;
  n: number;
  seconds: number;
}

export interface EvalResults {
  available: boolean;
  date?: string;
  k?: number;
  n_questions?: number;
  n_chunks?: number;
  configs?: Record<string, EvalConfigMetrics>;
  hint?: string;
}

export interface HealthInfo {
  status: string;
  chunks_indexed: number;
  storage: string;
  rate_limit_backend: string;
  llm: string;
}

// --- request helper --------------------------------------------------------
export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(
  path: string,
  options: { method?: string; body?: unknown } = {},
): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const anonId = getAnonId();
  if (anonId) headers["X-Anon-Id"] = anonId;
  const resp = await fetch(`${API_URL}${path}`, {
    method: options.method || "GET",
    headers,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
  });
  if (!resp.ok) {
    let detail = `Request failed (${resp.status})`;
    try {
      const data = await resp.json();
      if (typeof data.detail === "string") detail = data.detail;
      else if (data.detail) detail = JSON.stringify(data.detail);
    } catch {
      /* keep default */
    }
    throw new ApiError(resp.status, detail);
  }
  return resp.json() as Promise<T>;
}

// --- endpoints -------------------------------------------------------------
export function chat(query: string) {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: { query },
  });
}

export function fetchEval() {
  return request<EvalResults>("/metrics/eval");
}

export function fetchHealth() {
  return request<HealthInfo>("/health");
}
