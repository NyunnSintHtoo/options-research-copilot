# Volatility

## Historical Volatility

Historical (realised) volatility measures how much the underlying actually moved: the annualised standard deviation of log returns over a lookback window, σ = stdev(ln(S_t/S_{t−1}))·√252 for daily data. Choices matter: window length (20-day vol reacts fast but is noisy; 252-day is stable but stale), close-to-close versus range-based estimators (Parkinson and Garman-Klass use high/low data for efficiency), and whether to demean returns. Realised vol is backward-looking by construction. Its main uses are benchmarking implied volatility — is the option market pricing more or less movement than recent history? — and feeding the realised leg of variance swaps and gamma-scalping P&L calculations.

## Implied Volatility

Implied volatility is the σ that, plugged into Black-Scholes, reproduces an option's market price. It is a forward-looking, market-consensus quantity: the price of future movement, embedded with risk premia and supply-demand effects. There is no closed-form inversion, so implied vol is solved numerically (Newton-Raphson using vega as the derivative, with bisection as a robust fallback). Implied vol is the industry's universal quoting convention because it normalises prices across strike, maturity, and underlying level — a 3-month 25% vol means something comparable on any stock, while raw option prices do not. On average, index implied vol trades above subsequently realised vol; that gap is the volatility risk premium.

## The Volatility Smile

If Black-Scholes were literally true, implied volatility would be flat across strikes. Instead, plotting implied vol against strike for a fixed expiry produces a smile or smirk: out-of-the-money options carry higher implied vols than at-the-money options. The smile appeared prominently in equity index markets after the October 1987 crash and has persisted since. Mechanically it means the market prices fatter tails than the lognormal distribution — deep out-of-the-money puts and calls are worth more than GBM says. The smile is the market's correction of Black-Scholes' constant-volatility assumption, and any pricing or hedging system must interpolate it carefully to avoid arbitrage.

## Skew: Why Puts Are Expensive

Equity markets show a pronounced skew rather than a symmetric smile: implied vol rises as strikes fall, making downside puts expensive relative to upside calls. Three forces drive this. First, the leverage effect — falling prices raise a firm's debt-to-equity ratio and hence its volatility. Second, crash risk: returns exhibit negative jumps, so the left tail is genuinely fatter. Third, flows: institutions systematically buy index puts for protection and sell calls (overwriting), pressuring both wings in the same direction. Skew is quoted as the vol spread between 25-delta put and 25-delta call, or as risk reversals in FX. Steep skew signals expensive crash insurance.

## Volatility Term Structure

Implied volatility varies with expiry as well as strike. In calm markets the term structure slopes upward (contango): long-dated vols exceed short-dated, reflecting uncertainty accumulating over horizons and mean reversion from a low current level. Under stress it inverts (backwardation): front-month vol spikes above the back as the market prices immediate turmoil that is expected to subside. Scheduled events — earnings, central-bank meetings, elections — create local bumps in the affected expiries; the "event vol" can be extracted by comparing an expiry that spans the event with one that does not. Calendar-spread traders trade the term structure directly, buying cheap months against rich ones.

## The Volatility Surface

The volatility surface σ(K, T) assembles the smile at every expiry into one object — the market's full picture of the risk-neutral distribution across time. Desks fit parametric forms (e.g. SVI — stochastic volatility inspired — per expiry) or interpolation schemes that must respect no-arbitrage: total variance non-decreasing in maturity (no calendar arbitrage) and call prices convex in strike (no butterfly arbitrage). The fitted surface is the pricing input for everything: marking books, computing smile-consistent Greeks, extracting local volatility via Dupire's formula, and calibrating stochastic-volatility models. A poorly fitted surface leaks arbitrage and mishedges the wings, so surface construction is a core quant responsibility.

## VIX and Variance Pricing

The VIX index measures the market's expectation of 30-day S&P 500 volatility, computed model-free from a strip of out-of-the-money option prices across all strikes — it is essentially the square root of a replicated variance swap rate, not a Black-Scholes implied vol at a single strike. VIX typically sits in the mid-teens, spikes above 40 in crises, and is strongly negatively correlated with equity returns, earning it the "fear gauge" label. VIX itself is not tradable, but futures and options on VIX are, and their term structure (usually in contango) drives the persistent negative carry of long-volatility ETPs.

## Sticky Strike versus Sticky Delta

When spot moves, how does the smile move with it? Under sticky strike, the implied vol at each fixed strike stays put — appropriate for short horizons and range-bound markets. Under sticky delta (sticky moneyness), vol attaches to moneyness: the at-the-money vol follows spot, which better describes trending markets and is the FX convention. The regimes imply different smile-adjusted deltas: with equity skew, sticky-delta dynamics add a correction to the Black-Scholes delta because a spot move drags the whole smile. Local-volatility models imply a third, more extreme dynamic where the smile moves opposite to spot. Choosing the wrong regime systematically mishedges a book.

## Realised versus Implied: the Volatility Risk Premium

Systematically, index implied volatility exceeds subsequently realised volatility — the volatility risk premium. Sellers of options harvest it: short strangles, covered calls, and variance-swap shorts all monetise the gap, collecting theta that on average outruns realised movement. The premium exists because option buyers pay for insurance against exactly the states (crashes) in which marginal utility is highest, and because short-vol strategies suffer rare but severe drawdowns — the premium is compensation for negatively skewed returns. Estimates for the S&P 500 put the average gap around 2–4 vol points. Harvesting it responsibly requires position sizing that survives the occasional vol explosion.

## Trading Volatility

Expressing a volatility view requires isolating vol from direction. Delta-hedged straddles convert an option position into a realised-versus-implied bet, but the exposure decays and drifts with spot. Variance swaps pay the difference between realised variance and a fixed strike with constant dollar-gamma, giving the cleanest exposure. VIX futures trade the implied level itself but carry roll-down along the term structure. Relative-value vol trades include calendars (term structure), risk reversals (skew), and butterflies (convexity of the smile), and dispersion — short index vol against long single-name vol — monetises the correlation premium between them. Each expression has distinct path-dependency, carry, and tail behaviour.
