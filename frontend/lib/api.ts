export const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// --- token storage --------------------------------------------------------
const TOKEN_KEY = "orc_token";
const EMAIL_KEY = "orc_email";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

export function getEmail(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(EMAIL_KEY);
}

export function setSession(token: string, email: string) {
  window.localStorage.setItem(TOKEN_KEY, token);
  window.localStorage.setItem(EMAIL_KEY, email);
}

export function clearSession() {
  window.localStorage.removeItem(TOKEN_KEY);
  window.localStorage.removeItem(EMAIL_KEY);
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
  options: { method?: string; body?: unknown; auth?: boolean } = {},
): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (options.auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }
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
export function register(email: string, password: string) {
  return request<{ access_token: string; email: string }>("/auth/register", {
    method: "POST",
    body: { email, password },
  });
}

export function login(email: string, password: string) {
  return request<{ access_token: string; email: string }>("/auth/login", {
    method: "POST",
    body: { email, password },
  });
}

export function chat(query: string) {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: { query },
    auth: true,
  });
}

export function fetchEval() {
  return request<EvalResults>("/metrics/eval");
}

export function fetchHealth() {
  return request<HealthInfo>("/health");
}
