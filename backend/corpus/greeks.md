# The Greeks

## Delta

Delta measures the sensitivity of an option's price to a small change in the underlying: delta = ∂V/∂S. Calls have delta between 0 and 1, puts between −1 and 0. An at-the-money option carries delta near ±0.5; deep in-the-money options approach ±1 and behave like stock; far out-of-the-money options approach 0. Delta is also the hedge ratio: a trader short 100 calls with delta 0.40 buys 40 shares per contract-equivalent to be locally market-neutral. Delta doubles as a rough moneyness coordinate — the market quotes skew at "25-delta" — and, loosely, as the probability the option expires in the money.

## Gamma

Gamma is the rate of change of delta with respect to the underlying: gamma = ∂²V/∂S² = ∂Δ/∂S. It is largest for at-the-money options near expiry and identical for a call and put at the same strike and expiry. Long options are long gamma: as spot rises their delta increases, so a delta-hedged long-gamma book buys low and sells high when rebalancing, earning money from realised movement. Short gamma positions bleed money when the market moves and must chase the market to stay hedged. Gamma is the reason delta hedging is a process, not a one-time trade, and it is the risk that explodes for pinned short options into expiration.

## Theta

Theta is the sensitivity of the option value to the passage of time, ∂V/∂t, usually quoted as value lost per calendar day. Long options generally have negative theta — they decay — while short option positions collect that decay. Theta and gamma are two sides of one trade: a delta-hedged position's expected P&L is roughly ½·Γ·S²·(σ_realised² − σ_implied²) per unit time, so the theta paid is the rent for the gamma owned. Decay is not linear: at-the-money theta accelerates sharply into expiry, while deep in- or out-of-the-money options decay slowly. European puts deep in the money can even show slightly positive theta due to interest on the strike.

## Vega

Vega measures sensitivity to implied volatility: vega = ∂V/∂σ, usually quoted per one volatility point (1%). Both calls and puts have positive vega; it peaks for at-the-money options and grows with time to expiry (proportional to √T in Black-Scholes), which is why long-dated options are the natural instrument for volatility views. Vega is not a true Greek under Black-Scholes' own logic — the model assumes σ constant — but it is indispensable in practice because implied volatility is the market's traded parameter. A vega-hedged book pairs options across strikes and maturities; residual exposures are described by vanna (∂vega/∂spot) and volga (∂vega/∂vol).

## Rho

Rho is the sensitivity of the option price to the risk-free interest rate: ∂V/∂r, typically quoted per 1% rate move. Calls have positive rho (higher rates raise the forward and reduce the present value of the strike you would pay), puts negative. Rho is the least-watched Greek for short-dated equity options because their rate sensitivity is small, but it matters for long-dated options, LEAPS, and any low-rate-to-high-rate regime shift. For options on futures (Black-76), rho behaves differently: the discounting applies to the whole payoff, so both calls and puts lose value as rates rise, all else equal.

## Higher-Order Greeks: Vanna and Volga

Vanna (∂²V/∂S∂σ, equivalently ∂Δ/∂σ or ∂vega/∂S) and volga (∂²V/∂σ², also called vomma) describe how the first-order hedges shift as spot and volatility move together. Vanna matters when spot and vol are correlated — the norm in equities, where selloffs raise implied vol — because a vanna position converts that correlation into P&L. Volga is the convexity of value in volatility; out-of-the-money options have the most volga, which is why smile traders describe the wings as "long volga." The vanna-volga method uses these two Greeks plus vega to back out smile-consistent prices for exotics from three quoted vanilla instruments.

## Delta Hedging in Practice

A delta-neutral book is rebalanced as spot moves, but each rebalance realises transaction costs, so traders hedge at discrete intervals or when delta drifts past a band. The variance of hedging error shrinks with rebalancing frequency (roughly proportional to 1/√N for N rebalances), while costs grow, producing an optimal hedging band that widens with cost and narrows with gamma. Dynamic hedging converts an option position into a bet on realised versus implied volatility: hedge a long call at implied 20% and realise 25%, and rebalancing profits exceed the theta paid. Hedged P&L is path-dependent — where the gamma is when the market moves matters, not just total variance.

## Gamma Scalping

Gamma scalping is the trading expression of long gamma: own options, delta-hedge, and monetise movement. When spot rises, the long-gamma book's delta grows positive, so the trader sells stock into strength; when spot falls, delta turns negative and the trader buys weakness. Each round trip locks in a profit proportional to ½·Γ·(ΔS)². The strategy wins when realised volatility exceeds the implied volatility paid in theta, and loses in quiet markets where decay outruns the scalps. Practical wrinkles include choosing hedge triggers (time-based versus move-based), concentrating gamma near expected event dates, and the asymmetry that overnight gaps cannot be scalped continuously.

## Portfolio Greeks and Risk Limits

Greeks aggregate linearly: a book's delta is the sum of position deltas, and desks manage net delta, gamma, vega, and theta against limits, often bucketed by expiry and underlying. Aggregation hides structure — a book can be vega-flat overall while long front-month and short back-month vol, exposed to term-structure twists — so risk reports slice vega by maturity bucket and skew exposure by strike region. Scenario grids (spot ± x% crossed with vol ± y points) capture cross-effects like vanna that single Greeks miss. Regulatory frameworks and internal VaR ultimately consume these sensitivities, making accurate Greeks the plumbing of derivatives risk management.

## Greeks Near Expiry

As expiry approaches, at-the-money Greeks become extreme: gamma and theta grow without bound for the pinned strike while vega shrinks toward zero (there is no time left for volatility to act). Delta approaches a step function — just in-the-money means delta near 1, just out means near 0 — so tiny spot moves swing hedge ratios violently, a regime traders call "gamma risk into the pin." Out-of-the-money options instead see all Greeks collapse to zero. This is why short option books flatten or roll positions in the final days, and why exchanges see elevated volume in the underlying around big open-interest strikes at expiration.
