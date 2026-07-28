# Monte Carlo Methods for Option Pricing

## Monte Carlo Pricing Fundamentals

Monte Carlo pricing implements risk-neutral valuation directly: simulate many paths of the underlying under the risk-neutral measure, compute the discounted payoff on each, and average. For a European option under geometric Brownian motion, terminal prices are drawn as S_T = S·exp((r − q − σ²/2)T + σ√T·Z) with Z standard normal, and the price estimate is e^(−rT) times the mean payoff. The estimator is unbiased and converges by the law of large numbers at rate O(1/√N) — to halve the error you need four times the paths. Monte Carlo shines where trees and PDEs struggle: high dimensions, path-dependent payoffs, and multiple underlyings.

## Simulating Geometric Brownian Motion

GBM has an exact solution, so European payoffs need only the terminal draw — no time-stepping error. Path-dependent payoffs (Asians, barriers, lookbacks) require the full path: divide [0, T] into steps and apply S_{t+Δt} = S_t·exp((r − q − σ²/2)Δt + σ√Δt·Z) at each step, drawing independent normals. Because this log-Euler scheme uses the exact GBM transition density, it introduces no discretisation bias at the monitoring dates; discretisation only matters for models without exact transitions (e.g. Heston, local vol), where Euler or Milstein schemes and their step-size bias come into play. Common bugs: forgetting the −σ²/2 drift correction and reusing random draws across paths.

## Standard Error and Confidence Intervals

A Monte Carlo price is a statistical estimate and must be reported with uncertainty. Compute the sample standard deviation s of the discounted payoffs; the standard error is SE = s/√N, and a 95% confidence interval is the estimate ± 1.96·SE. The CI communicates simulation noise, not model risk — it says nothing about whether GBM is the right model. Practical discipline: choose N to meet a target SE (e.g. price the option to a tenth of a cent), report the CI alongside the price, and when variance-reduction techniques are used, compute the SE on the transformed estimator (for antithetic variates, over pair averages) or the interval will be falsely narrow.

## Antithetic Variates

Antithetic variates cut variance almost for free: for every draw Z, also evaluate the path driven by −Z, and average the pair. The two payoffs are negatively correlated for monotone payoffs (a call along Z is high exactly when along −Z it is low), so the pair average has lower variance than two independent draws — often 40–60% lower for vanilla calls. Implementation is one line: simulate N/2 normals and concatenate with their negation. The estimator remains unbiased, and the correct standard error treats each antithetic pair mean as one observation. Antithetics also enforce a perfectly symmetric sampling of the normal distribution, removing odd-moment sampling error entirely.

## Control Variates

The control-variate technique adjusts a Monte Carlo estimate using a correlated quantity whose true expectation is known. To price an arithmetic Asian option, also compute on each path the geometric Asian payoff, which has a closed-form price under GBM: the corrected estimator is arithmetic estimate + β·(geometric closed form − geometric estimate). With β chosen as cov/var (estimated from the same paths), variance drops by a factor of 1/(1−ρ²), and the arithmetic-geometric correlation is typically above 0.99 — variance reductions of 100x are routine. Other classic controls: the underlying itself (E[S_T] = S·e^{(r−q)T}) and a vanilla option against an exotic. The technique costs one extra payoff evaluation per path.

## Quasi-Monte Carlo and Sobol Sequences

Quasi-Monte Carlo replaces pseudo-random draws with low-discrepancy sequences — Sobol or Halton points — that fill the unit hypercube far more evenly than chance. Convergence improves from O(1/√N) toward O(1/N) for smooth integrands of moderate effective dimension, often delivering the accuracy of a million pseudo-random paths from fifty thousand Sobol points. Care is required: dimensions must be assigned so the most important factors (e.g. the terminal value via a Brownian bridge construction) consume the best-distributed early coordinates, and error estimation needs randomised QMC (scrambling) since the points are deterministic. QMC is standard in production pricing of Asians, autocallables, and CVA.

## Pricing Path-Dependent Options

Path-dependent payoffs are where Monte Carlo earns its keep. Arithmetic Asian options average the price over monitoring dates — simulate the path, average, apply the payoff. Barrier options knock in or out when the path crosses a level; naive discrete monitoring overstates survival, so continuity corrections (Broadie-Glasserman-Kou shift of the barrier by e^{±0.5826σ√Δt}) or Brownian-bridge crossing probabilities between monitoring dates are applied. Lookbacks pay off the path maximum or minimum with similar corrections. In each case the simulation grid should include every contractual monitoring date exactly, and variance reduction (controls, QMC) is close to mandatory for tight confidence intervals.

## American Options: Least-Squares Monte Carlo

Standard Monte Carlo cannot natively handle early exercise — on a single forward path you cannot see whether continuing beats exercising. Longstaff-Schwartz least-squares Monte Carlo (LSM) solves this by backward induction: at each exercise date, regress realised discounted continuation values on basis functions of the current state (polynomials in S, typically) using only in-the-money paths, and exercise where intrinsic value exceeds the fitted continuation value. The result is a slightly low-biased price (the regression policy is suboptimal); pairing it with a duality-based upper bound brackets the true value. LSM scales to multi-asset and path-dependent American products where trees and PDEs are infeasible.

## Variance Reduction: Choosing a Technique

The techniques compose, and choosing well is an engineering decision. Antithetic variates: trivial to add, moderate gains on monotone payoffs, near-useless for straddle-like payoffs whose value is symmetric in Z. Control variates: the biggest wins when a highly correlated closed-form relative exists (geometric vs arithmetic Asian is the canonical 100x case). Importance sampling: essential for deep out-of-the-money options and rare-event (knock-in) pricing, shifting the sampling drift toward the region that matters. Stratification and QMC: systematic space-filling gains, best on smooth low-effective-dimension problems. A sensible default stack for an exotic desk is QMC + control variate, with importance sampling reserved for tail-sensitive payoffs.

## Convergence Diagnostics and Reproducibility

Production Monte Carlo needs statistical hygiene. Track the running estimate and standard error versus path count and confirm the SE shrinks like 1/√N; a plateau signals a bug or heavy-tailed payoff. Batch means (grouping paths into independent batches) give robust CIs and detect non-convergence. Fix seeds for reproducibility and regression testing, but validate with multiple seeds so a lucky seed cannot hide bias; when comparing two engine versions, use common random numbers so differences reflect code, not noise. Finally, validate the whole engine against closed forms wherever they exist — a Monte Carlo that cannot reproduce Black-Scholes for a vanilla within its own confidence interval is broken by definition.
