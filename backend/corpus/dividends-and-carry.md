# Dividends, Carry, and Forwards

## How Dividends Affect Option Prices

Dividends transfer value from the stock price to shareholders on the ex-dividend date, and option holders receive nothing. Expected dividends therefore lower call prices and raise put prices: the forward price of the stock — what the market expects to pay at expiry — is reduced by the dividends paid along the way. Pricing models incorporate dividends either as a continuous yield q (Merton's extension, replacing S with S·e^(−qT)) or as discrete cash amounts whose present value is subtracted from spot. Getting dividends wrong produces systematic mispricing: overestimating the dividend undervalues calls, and dividend forecasts for the option's whole life are a genuine input risk for long-dated contracts.

## Ex-Dividend Mechanics

To receive a declared dividend a shareholder must own the stock before the ex-dividend date; on the ex-date the share price opens lower by approximately the dividend amount, all else equal. Option markets anticipate this fully — the drop is priced into calls and puts long before it happens, so there is no free trade in buying puts before an ex-date. What the ex-date does create is an early-exercise decision: deep in-the-money American calls with time value below the dividend should be exercised the day before the ex-date to capture the dividend. Market makers run "dividend plays" around large ex-dates, exercising enormous offsetting call positions to harvest value from open interest left unexercised by inattentive holders.

## Discrete Dividends versus Continuous Yield

The continuous-yield model suits indices, where hundreds of constituents pay on staggered dates and the aggregate resembles a smooth stream. Single stocks pay lumpy quarterly cash dividends, and treating them as a smooth yield misprices options whose expiry lands near an ex-date — the option's distribution of terminal prices depends on whether the drop falls inside or outside its life. The common discrete treatment is the escrowed model: subtract the present value of dividends paid before expiry from spot, then apply Black-Scholes to the adjusted spot. This is adequate for pricing but subtly distorts implied volatilities across strikes, and more careful models (piecewise lognormal, dividend-adjusted trees) fix the inconsistencies for dividend-heavy names.

## Cost of Carry

Cost of carry is the net cost of holding the underlying to a future date: financing at the risk-free (or repo) rate, minus income received such as dividends or coupons, plus storage costs for commodities. For an equity, carry is r − q: you pay interest to fund the position and collect the dividend yield. Carry links spot and forward prices — the forward is spot compounded at the carry rate — and flows directly into option pricing through the drift term in d1 and the put-call parity relation. Positive carry (r > q) pushes forwards above spot, favouring calls; negative carry (high dividends or negative rates) pulls forwards below spot, favouring puts. Commodity carry adds storage and convenience yield, producing contango and backwardation.

## The Forward Price and Options

The forward price F = S·e^((r−q)T) is the arbitrage-enforced price for delivery at T, and it — not spot — is the natural centre of the option market. At-the-money-forward (ATMF) is the strike equal to F, where call and put prices are exactly equal by put-call parity. Volatility surfaces are quoted around the forward, and Black-76 prices options directly off F, absorbing rates and dividends into a single observable. Practitioners often extract the market-implied forward from option prices themselves — via the strike where call minus put equals zero after discounting — which reveals the market's embedded dividend and financing assumptions, sometimes differing from official forecasts, especially for hard-to-borrow stocks.

## Interest Rates and Option Prices: Rho in Context

Higher interest rates raise call prices and lower put prices, holding all else fixed: the strike is paid (received) at expiry, so its present value falls as rates rise, helping calls and hurting puts; equivalently, higher rates raise the forward. Rho measures this sensitivity and is largest for long-dated deep in-the-money options. For decades of near-zero rates rho was ignored; rate-hiking cycles revived it — a two-year LEAP's value moves materially with a 200-basis-point rate change. Rates enter twice in practice: as the discounting rate and inside the forward, and desks fund at rates (SOFR plus a spread, or securities-lending rates) that differ from textbook risk-free rates.

## Hard-to-Borrow Stocks and Negative Carry

Shorting a stock requires borrowing shares and paying a borrow fee; for hard-to-borrow names that fee can reach tens of percent annualised. Borrow cost acts exactly like a dividend yield in option pricing: it lowers the effective forward, cheapening calls and enriching puts. Market makers hedging with short stock must pay the fee, and option prices adjust until the implied borrow embedded in put-call parity matches the stock-loan market. This is why deep put-call parity "violations" in meme stocks or IPO lockups are not free money — reversal/conversion arbitrage requires shorting the stock at precisely the punitive borrow rate the option prices already reflect. Extracting the implied borrow from parity is a standard desk diagnostic.

## Dividend Risk in Short Call Positions

A short in-the-money call over an ex-dividend date carries assignment risk with a precise economic trigger: if the call's remaining time value is less than the dividend, rational holders exercise, and the short is assigned — waking up short the stock and owing the dividend. Covered-call writers are insulated (their shares deliver, and they merely forgo the dividend and the position), but spread traders are not: early assignment on the short leg of a call spread converts a defined-risk position into short stock plus a long option, changing margin and risk overnight. Desks screen short call books before every ex-date, buying back or rolling short calls whose time value has decayed below the coming dividend.

## Put-Call Parity with Carry: The General Relation

The general parity relation for European options is C − P = S·e^(−qT) − K·e^(−rT): a call minus a put equals a dividend-discounted stock minus the discounted strike, i.e. a forward contract struck at K. Every carry effect flows through this identity — dividends shrink the first term, rates shrink the second, and borrow fees behave as extra q. Parity is model-free: it assumes only no arbitrage and European exercise, not lognormality or constant volatility, which is why parity violations are hard arbitrage while "mispricings" against Black-Scholes are merely model disagreements. Desks monitor parity across the strike grid continuously; persistent gaps encode financing frictions rather than opportunity.

## Repo, Funding Spreads, and the Real Cost of Hedging

Textbook models assume borrowing and lending at one risk-free rate, but desks fund long positions at repo or margin rates and earn less on cash than they pay to borrow. These funding spreads shift the effective forward and show up as basis between related instruments: futures rich or cheap to fair value, box spreads trading at implied rates away from Treasury yields, and index options embedding a funding level that moves with dealer balance-sheet costs. Box spreads — long a call spread, short the matching put spread — replicate a zero-coupon bond and reveal the option market's implied financing rate directly; institutions increasingly use listed box spreads as a source or use of secured funding at competitive rates.
