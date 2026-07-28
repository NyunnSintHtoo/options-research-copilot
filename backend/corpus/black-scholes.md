# Black-Scholes Model

## Model Overview

The Black-Scholes-Merton model, published in 1973, gives a closed-form price for European options on a non-dividend-paying stock. Its central insight is that an option's payoff can be replicated by continuously rebalancing a portfolio of the underlying stock and a risk-free bond, so the option price is the cost of running that replicating portfolio. Because the replication argument eliminates risk, the expected return of the stock drops out of the formula entirely: two investors who disagree about the stock's drift must still agree on the option's fair value. The model prices a European call as C = S·N(d1) − K·e^(−rT)·N(d2), where N is the standard normal CDF.

## Model Assumptions

Black-Scholes rests on idealised assumptions: the underlying follows geometric Brownian motion with constant volatility and constant risk-free rate; markets are frictionless with no transaction costs, taxes, or bid-ask spreads; trading is continuous and any fraction of a share can be bought or shorted; there are no dividends over the option's life (relaxed in the Merton extension); no arbitrage opportunities exist; and the option is European, exercisable only at expiry. Every assumption is violated in practice to some degree — volatility is stochastic, prices jump, hedging is discrete — and the pattern of violations explains phenomena like the volatility smile.

## The Formula and d1, d2

For a European call: C = S·N(d1) − K·e^(−rT)·N(d2), with d1 = [ln(S/K) + (r + σ²/2)T] / (σ√T) and d2 = d1 − σ√T. The put price is P = K·e^(−rT)·N(−d2) − S·N(−d1). Here S is spot, K strike, T time to expiry in years, r the continuously compounded risk-free rate, and σ the annualised volatility. N(d2) is the risk-neutral probability that the option finishes in the money, while S·N(d1) captures the expected value of the stock conditional on exercise, discounted appropriately. The difference between d1 and d2 is exactly one standard deviation of the terminal log-price distribution.

## Risk-Neutral Valuation

Risk-neutral valuation restates Black-Scholes probabilistically: the option price equals the expected payoff under the risk-neutral measure Q, discounted at the risk-free rate: C = e^(−rT)·E_Q[max(S_T − K, 0)]. Under Q the stock's drift is replaced by r (or r − q with dividend yield q); real-world risk preferences are absorbed into the change of measure. This is not a claim that investors are indifferent to risk — it is a computational device justified by the no-arbitrage replication argument. Risk-neutral valuation is the foundation of Monte Carlo pricing: simulate paths with drift r, average discounted payoffs, and you recover the arbitrage-free price.

## Interpreting N(d1) and N(d2)

N(d2) has a clean interpretation: it is the risk-neutral probability that S_T > K, i.e. that a call expires in the money. N(d1) is the call's delta with respect to the spot price, and it also equals the probability of exercise under the "stock measure" that uses the stock itself as numeraire. N(d1) is always greater than N(d2) for a call, and the gap widens with volatility and time. Traders loosely read delta as "probability of finishing in the money," which is only approximately right — the correct exercise probability is N(d2), and the approximation degrades for long-dated or high-volatility options.

## Dividends and the Merton Extension

Merton extended Black-Scholes to a continuous dividend yield q: replace S with S·e^(−qT) throughout, giving C = S·e^(−qT)·N(d1) − K·e^(−rT)·N(d2) with d1 = [ln(S/K) + (r − q + σ²/2)T] / (σ√T). Dividends lower call values and raise put values because the holder of an option does not receive the dividend but the stock price drops on the ex-dividend date. For discrete dividends, practitioners either subtract the present value of dividends from spot before applying the formula or use an escrowed-dividend model. Index options are commonly priced with a continuous yield; single-stock options usually need discrete treatment.

## Black-76 for Futures and Forwards

The Black-76 model prices options on futures and forwards: C = e^(−rT)·[F·N(d1) − K·N(d2)] with d1 = [ln(F/K) + σ²T/2] / (σ√T), where F is the futures price. Because a futures position requires no upfront investment, the futures price has zero drift under the risk-neutral measure, which removes the interest-rate term from d1. Black-76 is the standard quoting model for options on commodity futures, bond futures, interest-rate caps and floors, and swaptions. It is equivalent to Merton's dividend model with q = r, reflecting that a futures price is a forward, not a cash asset.

## Delta from the Formula

Differentiating the Black-Scholes call price with respect to spot gives delta = N(d1) for a call and N(d1) − 1 for a put (equivalently −N(−d1)). A common student error is to forget that S appears inside d1 and d2 as well; the extra terms cancel exactly, leaving the clean N(d1) result. With a continuous dividend yield the call delta becomes e^(−qT)·N(d1). Delta ranges from 0 to 1 for calls and −1 to 0 for puts; an at-the-money call has delta near 0.5, slightly above because of the lognormal drift term in d1.

## Known Limitations

Empirically, Black-Scholes mis-prices options in systematic ways. Implied volatilities differ by strike and maturity (the smile and term structure), contradicting the constant-σ assumption. Returns exhibit fat tails and jumps that GBM cannot produce, so the model underprices far out-of-the-money options. Volatility clusters and is itself stochastic, motivating models like Heston. Discrete hedging, transaction costs, and funding spreads make replication imperfect, so realised hedging P&L deviates from theory. Despite this, Black-Scholes survives as the market's quoting convention: traders quote implied volatility rather than price, using the formula as a translation device rather than a literal description of dynamics.

## Practical Uses Despite Limitations

Even though its assumptions fail, Black-Scholes remains the backbone of options practice. It provides the vocabulary of Greeks used for hedging and risk limits; it converts prices into implied volatilities that are comparable across strikes and expiries; and it serves as the kernel inside more complex machinery, from volatility-surface interpolation to XVA systems. For liquid, near-dated, close-to-the-money European options, its prices are usually within the bid-ask spread of more sophisticated models. The professional stance is to treat Black-Scholes as a robust interpolation and communication tool while layering corrections — smile models, jump adjustments, discrete-dividend handling — where its idealisations bite hardest.

## Deriving the PDE

The Black-Scholes partial differential equation, ∂V/∂t + ½σ²S²·∂²V/∂S² + rS·∂V/∂S − rV = 0, follows from constructing a locally riskless portfolio: long the option, short delta units of stock. Applying Itô's lemma to V(S,t) and choosing the hedge ratio ∂V/∂S kills the random dW term; absence of arbitrage then forces the portfolio to earn the risk-free rate, which yields the PDE. Different derivative contracts are distinguished only by their boundary and terminal conditions — a call uses V(S,T) = max(S−K, 0). Solving the PDE with this terminal condition (via a heat-equation transformation) reproduces the closed-form Black-Scholes price.
