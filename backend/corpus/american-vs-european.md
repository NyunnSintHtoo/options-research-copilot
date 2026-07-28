# American versus European Options

## Exercise Styles Compared

A European option can be exercised only at expiry; an American option can be exercised at any time up to and including expiry. The names are historical conventions and say nothing about where the options trade — most US equity options are American style, while major index options such as SPX are European style. The extra flexibility of American exercise can never hurt, so an American option is always worth at least as much as its European counterpart; the difference is called the early exercise premium. For calls on non-dividend-paying stocks that premium is zero, while for puts and for calls on dividend payers it can be economically significant.

## The Early Exercise Premium

The early exercise premium is the value of the right to exercise before expiry: American price minus European price. It grows with the depth in the money, with the level of interest rates (for puts), with dividend size (for calls), and shrinks with volatility, because high volatility raises the time value that exercise forfeits. Numerically the premium is computed by pricing the same contract twice — once with a European method such as Black-Scholes and once with a lattice, PDE, or least-squares Monte Carlo method that allows exercise — and differencing. For short-dated at-the-money options the premium is usually pennies; for deep in-the-money puts near expiry it approaches the interest on the strike.

## Why American Calls on Non-Dividend Stocks Are Never Exercised Early

Exercising an American call early on a stock that pays no dividends is never optimal: the call's market value always exceeds its intrinsic value before expiry. Exercising surrenders the remaining time value and pays the strike now rather than later, giving up interest on K, while holding the call preserves downside protection — if the stock collapses, the holder loses only the premium, not the full stock exposure. A holder who wants out should sell the call rather than exercise it. Merton formalised this: C ≥ S − K·e^(−rT) > S − K for r > 0 and T > 0, so the call is always worth more alive than exercised.

## Dividends and the Early Exercise Decision for Calls

Dividends break the never-exercise rule. A stock's price drops by roughly the dividend on the ex-dividend date, and a call holder does not receive the dividend. Just before a large ex-dividend date it can be optimal to exercise an in-the-money American call to capture the dividend as a stockholder. The classic decision rule: exercise is worth considering only immediately before an ex-date, and only when the dividend exceeds the remaining time value of the call — often approximated by the price of the matching-strike put plus interest on the strike over the option's remaining life. Deep in-the-money calls with tiny time value ahead of large dividends are the textbook candidates.

## Early Exercise of American Puts

American puts, unlike calls, can be rationally exercised early even with no dividends. Exercising a deep in-the-money put delivers the strike price in cash now, which earns interest; waiting risks nothing more to gain if the stock has fallen toward zero (the payoff is bounded at K). When the interest earned on K outweighs the put's remaining time value plus the value of retaining optionality, exercise is optimal. Consequently the American put price always exceeds the European put price when rates are positive, and the American put never falls below its intrinsic value K − S, whereas a European put on a deep in-the-money stock can trade below intrinsic.

## The Optimal Exercise Boundary

American option pricing is a free-boundary problem: at each time before expiry there is a critical stock price — the exercise boundary — separating the "continue holding" region from the "exercise now" region. For an American put the boundary is a stock price S*(t) below which exercise is optimal; it rises toward the strike as expiry approaches. For a dividend-paying call the boundary is a high stock price above which exercise ahead of the ex-date pays. Lattice and finite-difference methods locate the boundary automatically by comparing continuation value with intrinsic value at every node; least-squares Monte Carlo estimates the continuation value by regression to make the same comparison along simulated paths.

## Bermudan Options

A Bermudan option permits exercise on a fixed schedule of dates — monthly, quarterly, or on coupon dates — placing it between European (one date) and American (every date) styles, much as Bermuda sits between Europe and America. Bermudan exercise is the norm in interest-rate markets: callable bonds and cancellable swaps embed Bermudan swaptions, exercisable on coupon anniversaries. Pricing uses the same backward-induction machinery as American options, but the continuation-versus-exercise comparison happens only on schedule dates. A Bermudan's value is bounded below by the most valuable single-date European and above by the full American; the gaps narrow as exercise dates become dense.

## Exercise versus Selling: Extracting Value

Retail holders often ask whether to exercise an in-the-money option or sell it. Selling almost always dominates, because the sale price includes remaining time value that exercise destroys. Exercise makes sense in narrow cases: capturing an imminent dividend that exceeds time value; deep in-the-money American puts whose interest-on-strike exceeds time value; avoiding the bid-ask spread and fees on an illiquid deep option quoting below parity; or when the holder actually wants the stock position. At expiry the question disappears — in-the-money options are typically exercised automatically by the clearinghouse (in the US, the OCC auto-exercises options in the money by $0.01 or more, absent contrary instructions).

## Cash Settlement versus Physical Delivery

Physical-delivery options exchange the underlying on exercise: an exercised equity call delivers 100 shares per contract at the strike. Cash-settled options pay the in-the-money amount in cash with no shares changing hands — the norm for index options such as SPX and VIX, where delivering a basket would be impractical. Cash settlement removes assignment risk and pin risk mechanics but introduces settlement-price risk: many index options settle to a special opening quotation (SOQ) computed from constituent opening prices, which can differ noticeably from the prior close. European style and cash settlement often travel together, but they are independent contract features.

## Style, Settlement, and Contract Choice: SPX versus SPY

The S&P 500 complex illustrates every distinction. SPX options are European, cash-settled, 100× multiplier on the index, with no early assignment risk and (in the US) favourable 1256 tax treatment. SPY options are American, physically settled into ETF shares, roughly one-tenth the notional, and carry dividend-driven early assignment risk around ex-dates. A trader hedging a portfolio without wanting share flows prefers SPX-style contracts; a trader wanting fine-grained sizing or the ability to run stock-plus-option structures uses SPY. Understanding style and settlement is not academic: an unnoticed early assignment on a short SPY call ahead of a dividend converts a defined spread into a short stock position overnight.
