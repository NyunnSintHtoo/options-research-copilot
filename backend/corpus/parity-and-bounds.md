# Put-Call Parity and Arbitrage Bounds

## Put-Call Parity

Put-call parity links European call and put prices at the same strike and expiry: C − P = S − K·e^(−rT) (on a non-dividend stock). Equivalently, a call plus a bond paying K at expiry replicates a put plus the stock — both portfolios pay max(S_T, K). Parity is model-free: it needs no assumption about volatility or distribution, only the ability to short and the absence of arbitrage. It means calls and puts carry identical implied volatility at the same strike, that pricing a call prices the put for free, and that any European position has a synthetic equivalent constructed from the other three instruments.

## Parity Arbitrage: Conversions and Reversals

When parity is violated, an arbitrage exists. If C − P > S − K·e^(−rT), the call is rich: sell the call, buy the put, buy the stock, and borrow the strike's present value — a conversion — locking in the discrepancy risk-free at expiry. The mirror trade (buy call, sell put, short stock, lend) is a reversal, executed when the call is cheap. In practice conversions and reversals are the bread-and-butter of options market makers, and observed deviations from parity mostly reflect frictions: borrow fees on hard-to-short stock, dividend uncertainty, and financing spreads. Persistent apparent violations usually price one of these frictions, not free money.

## Parity with Dividends

Dividends modify parity to C − P = S − PV(D) − K·e^(−rT) for discrete dividends with present value PV(D), or C − P = S·e^(−qT) − K·e^(−rT) for a continuous yield q. Dividends shift value from calls to puts because the stock is expected to drop on ex-dividend dates. The dividend input is a genuine forecast — future dividends are uncertain — so long-dated parity relationships embed dividend risk, and desks trade that risk explicitly through dividend futures and swaps. Getting expected dividends wrong is one of the classic ways to mis-mark an equity options book, particularly around irregular special dividends.

## Synthetic Positions

Parity rearranged manufactures any position synthetically. Long call = long put + long stock (financed); long put = long call + short stock; long stock = long call + short put at the same strike (a "combo" or synthetic long). Synthetics matter operationally: when stock is hard to borrow, a synthetic short via options replaces the stock loan; when options are illiquid at some strike, a market maker quotes them off the synthetic. The synthetic-stock relationship also defines the options-implied forward price — the strike at which call and put values are equal — which desks read as the market's true forward including financing and dividend expectations.

## Lower and Upper Bounds for Calls

Model-free bounds discipline any call price. Upper bound: an American or European call can never exceed the stock price, C ≤ S — the right to buy cannot be worth more than owning outright. Lower bound: a European call on a non-dividend stock satisfies C ≥ max(S − K·e^(−rT), 0), because the call plus riskless strike-financing dominates holding the stock at expiry. Note the bound uses the discounted strike, so it exceeds intrinsic value S − K whenever r > 0 — a European call on a non-dividend stock is always worth more alive than exercised, which is the seed of the no-early-exercise theorem.

## Lower and Upper Bounds for Puts

A European put is bounded above by the discounted strike, P ≤ K·e^(−rT) (its best possible payoff is K, received at expiry), while an American put is bounded by K since it can be exercised immediately. The European lower bound is P ≥ max(K·e^(−rT) − S, 0). Because the European upper bound sits below intrinsic value K − S for deep in-the-money puts, a European put can trade below intrinsic — it cannot be exercised now, and the interest lost waiting for the strike is real. This wedge between European value and intrinsic value is precisely why early exercise of American puts can be optimal.

## Early Exercise of American Calls

On a non-dividend-paying stock, an American call should never be exercised early, so it is worth exactly the European call. Exercising early pays intrinsic S − K, but the live call is worth at least S − K·e^(−rT), which is strictly greater when r > 0 and T > 0; selling the option always dominates exercising it. Intuitively, early exercise throws away the remaining time value and pays the strike sooner than necessary. Dividends break the theorem: just before an ex-dividend date, exercising captures the dividend, and it is optimal when the dividend exceeds the interest saved plus the time value forfeited — so American call exercise clusters on ex-dividend eves.

## Early Exercise of American Puts

American puts are genuinely worth more than European puts on the same terms. When a put is deep in the money, exercising now collects K immediately and earns interest on it, while the upside from waiting is limited — the stock cannot fall below zero. There is a critical stock price S* (the exercise boundary) below which immediate exercise is optimal; the boundary rises toward K as expiry approaches. High interest rates and low volatility encourage early exercise; dividends discourage it (waiting captures the stock drop). Because of this early-exercise premium, American puts require numerical methods — binomial trees, finite differences, or Longstaff-Schwartz Monte Carlo — rather than a closed form.

## Box Spreads

A box spread combines a bull call spread and a bear put spread at the same two strikes K1 < K2: long call K1, short call K2, long put K2, short put K1. Its payoff at expiry is exactly K2 − K1 in every state, so its price must equal the discounted strike difference, (K2 − K1)·e^(−rT). A European box is therefore a pure zero-coupon bond built from options, and boxes on European index options (SPX) are used to lend or borrow at implied rates competitive with money markets. American-style boxes are dangerous — early assignment can dismantle the structure — famously illustrated by retail traders discovering "free money" that wasn't.

## American Options and Parity Inequalities

Exact parity fails for American options because either leg may be exercised early; it is replaced by the two-sided bound S − K ≤ C_A − P_A ≤ S − K·e^(−rT) for a non-dividend stock. The lower bound tightens intuition: the call-put spread cannot fall below intrinsic parity because the American put's early-exercise right is worth something. With dividends the left side loosens to S − PV(D) − K. These inequalities are enforced by the same conversion/reversal machinery as European parity, adapted for assignment risk. Deviations outside the band are true arbitrages; inside the band, prices reflect the market's assessment of early-exercise optionality on each leg.
