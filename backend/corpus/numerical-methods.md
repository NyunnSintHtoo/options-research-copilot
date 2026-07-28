# Numerical Methods for Options

## Binomial Trees

The binomial model discretises time into steps in which the stock either rises by factor u or falls by d. Risk-neutral pricing on the tree uses probability p = (e^{(r−q)Δt} − d)/(u − d); option values are computed at the terminal nodes and rolled backward by discounted expectation, V = e^{−rΔt}[pV_up + (1−p)V_down]. Trees converge to Black-Scholes as steps increase (with a characteristic oscillation for options, damped by averaging adjacent step counts or Richardson extrapolation). Their great virtue is transparency and easy handling of early exercise: at each node compare continuation value with intrinsic value and take the maximum — which is why trees remain the workhorse for American equity options.

## Cox-Ross-Rubinstein Parameterisation

The CRR tree sets u = e^{σ√Δt} and d = 1/u = e^{−σ√Δt}, so the tree recombines around the initial price and log-price steps are symmetric. Matching the first two moments of GBM fixes p = (e^{(r−q)Δt} − d)/(u − d). Alternatives exist: Jarrow-Rudd centres the tree on the risk-neutral drift with p = 1/2; Tian matches a third moment; Leisen-Reimer places the strike exactly between terminal nodes, achieving dramatically smoother convergence for vanillas. CRR's requirement that Δt be small enough that d < e^{(r−q)Δt} < u (else p leaves [0,1]) is a classic implementation trap at high drift or coarse steps.

## Trinomial Trees and Their Advantages

Trinomial trees add a middle branch — up, flat, down — giving three transition probabilities and more parametric freedom. They converge more smoothly than binomial trees (the extra branch reduces the oscillation of the price in step count) and their stencil is equivalent to an explicit finite-difference scheme, which clarifies stability conditions. The extra flexibility is essential for models with state-dependent dynamics: the Hull-White trinomial tree for mean-reverting interest rates adapts branch geometry near the boundaries where standard branching would produce negative probabilities. The cost is roughly 50% more nodes per step than a binomial tree, usually repaid by needing fewer steps for the same accuracy.

## Finite Difference Methods

Finite difference methods solve the Black-Scholes PDE on a grid in (S, t). The explicit scheme steps backward with values from the previous layer only — simple, but stable only when Δt is small relative to ΔS² (a CFL-type condition). The implicit scheme solves a tridiagonal system per step and is unconditionally stable. Crank-Nicolson averages the two, achieving second-order accuracy in both time and space, though it can produce oscillations near payoff kinks unless smoothed (Rannacher start-up steps). American exercise is handled by taking max with intrinsic value each step, or more rigorously via PSOR or penalty methods for the linear complementarity problem. FD methods dominate for one- and two-factor problems needing accurate Greeks along the whole grid.

## Solving Implied Volatility: Newton-Raphson

Implied volatility inverts the pricing formula numerically. Newton-Raphson iterates σ_{n+1} = σ_n − (BS(σ_n) − market price)/vega(σ_n), converging quadratically from a decent initial guess (e.g. the Brenner-Subrahmanyam approximation σ ≈ price·√(2π/T)/S for at-the-money options). The method stumbles where vega is tiny — deep in- or out-of-the-money, short-dated options — because the denominator vanishes and the iteration overshoots. Robust production solvers therefore check that the price lies within no-arbitrage bounds before starting, clamp the step, and switch to a bracketing method on failure; the Jäckel "Let's be rational" algorithm achieves near-machine-precision inversion in two iterations and is the de facto standard.

## Bisection and Robust Root Finding

Bisection brackets the implied vol between σ_low and σ_high (option prices are strictly increasing in volatility, guaranteeing a unique root) and halves the interval by sign of the pricing error, gaining one bit of accuracy per iteration. It is slow — linear convergence, roughly 30 iterations for six decimal places — but it cannot diverge, needs no vega, and is insensitive to the pathologies that break Newton near zero vega. Practical solvers combine the two: Brent's method or a Newton-with-bisection-fallback hybrid gets quadratic speed when safe and bracketing robustness when not. Always validate inputs first: a market price below intrinsic or above the model's upper bound has no implied vol at all.

## Greeks by Finite Difference

When closed-form Greeks are unavailable, differentiate numerically. Central differences — delta ≈ (V(S+h) − V(S−h))/2h, gamma ≈ (V(S+h) − 2V(S) + V(S−h))/h² — are second-order accurate; the bump size h trades truncation error against roundoff (h around S·10⁻⁴ works for smooth values). In Monte Carlo, naive bump-and-reprice with fresh random numbers drowns Greeks in noise: reuse common random numbers across bumped valuations, or better, use pathwise differentiation or the likelihood-ratio method for unbiased single-run Greeks. On trees and grids, read delta and gamma from adjacent nodes at the first time step rather than re-running. Discontinuous payoffs (digitals, barriers) need smoothing before finite differences can be trusted.

## Stability and Convergence Considerations

Numerical option pricing balances three error sources: discretisation error (step sizes in time and space), statistical error (Monte Carlo noise), and floating-point roundoff. Verify convergence empirically: reprice on refined grids and confirm the answer settles at the theoretical order — binomial O(1/N), Crank-Nicolson O(Δt², ΔS²), Monte Carlo O(1/√N). Instability shows up as oscillating or exploding values (explicit FD with too-large time steps), negative probabilities (badly parameterised trees), or non-monotone prices in maturity. Payoff kinks and barriers degrade formal convergence orders unless nodes align with strikes and barriers, or the payoff is smoothed. Robust engines assert no-arbitrage sanity (bounds, monotonicity, parity) on every output.

## Pricing American Options on Trees

American options are the standard use case for lattice methods. Roll back as usual, but at each node set V = max(continuation, intrinsic): the tree computes the optimal exercise policy and the price simultaneously. The set of nodes where intrinsic wins traces the early-exercise boundary — for puts, a critical stock price rising toward the strike as expiry nears; for calls with discrete dividends, exercise concentrates at nodes just before ex-dividend dates (handled by adjusting the stock process for the escrowed dividend and checking exercise on the cum-dividend value). Convergence is slower than for Europeans because the boundary itself must be resolved; Leisen-Reimer trees plus Richardson extrapolation over exercise dates markedly accelerate it.

## Choosing a Method: Lattice, PDE, or Monte Carlo

Method selection follows the product's dimensionality and exercise features. One underlying, early exercise, need for Greeks: trees or finite differences — they give the whole value surface and clean early-exercise handling. Many underlyings or path-dependence: Monte Carlo — its O(1/√N) convergence is dimension-independent, and LSM handles Bermudan exercise. Smooth low-dimensional exotics with heavy repricing demands (calibration loops): PDEs, often with operator splitting for two factors. Hybrid reality: desks calibrate with closed forms and FFT methods (Heston via characteristic functions), price exotics with QMC Monte Carlo, and risk-manage American vanillas on Leisen-Reimer trees. The unifying discipline is validating every engine against the others on overlapping cases.
