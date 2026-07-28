# Option Strategies

## Covered Calls

A covered call combines a long stock position with a short call on the same underlying, typically struck out of the money. The premium received cushions small declines and converts the position's upside into income: gains are capped at the strike plus the premium, while downside remains essentially that of the stock minus the premium. Covered calls are popular with income-oriented investors because assignment simply sells stock they already own at a price they accepted in advance. The strategy's delta is below 1.0 and its theta is positive, so it profits from time passing in a flat market. The main risk is opportunity cost in a strong rally and full equity risk in a crash.

## Protective Puts

A protective put pairs long stock with a long put, creating an insurance policy: below the strike the put's gains offset stock losses one-for-one, establishing a hard floor equal to the strike minus the premium paid. Above the strike the position behaves like stock, less the sunk cost of the premium. The combined payoff replicates a long call, an identity guaranteed by put-call parity. Protective puts are bought around events — earnings, elections, macro announcements — or to lock in unrealised gains without triggering a sale. Their cost is a persistent drag: rolling puts quarter after quarter can consume several percent of portfolio value annually, especially when index skew makes downside strikes expensive.

## Collars

A collar adds a short out-of-the-money call to a protective put, using call premium to finance the put. A "zero-cost collar" chooses strikes so the premiums exactly offset, bracketing the stock between a floor and a cap for no upfront outlay. Collars are common for concentrated single-stock positions — founders and executives hedge without selling — and around lockup expirations. The payoff between the strikes is stock-like; below the put strike losses stop; above the call strike gains stop. The economics depend on skew: because downside puts usually carry higher implied volatility than upside calls, the zero-cost cap sits closer to spot than the floor, an asymmetry hedgers must accept.

## Bull Call Spreads

A bull call spread buys a call at a lower strike and sells a call at a higher strike with the same expiry. The short call subsidises the long one, lowering cost and breakeven in exchange for capping profit at the difference between strikes minus the net debit. Maximum loss is the net premium paid; maximum gain is realised when the underlying finishes at or above the upper strike. Vertical spreads mute the volatility and time-decay exposure of an outright call because the two legs' vega and theta partially offset. Traders choose spreads over outright calls when they have a bounded price target or when implied volatility is expensive and they want to sell some of it back.

## Bear Put Spreads

A bear put spread buys a put at a higher strike and sells a put at a lower strike, expressing a moderately bearish view for a net debit. Profit is capped at the strike difference minus the premium, reached when the underlying settles at or below the lower strike; the loss is limited to the premium if the underlying stays above the upper strike. Compared with an outright put, the spread is cheaper and less exposed to implied-volatility crush after an anticipated event. The short lower-strike leg also monetises the steep put skew — the wing being sold typically trades at a higher implied volatility than the strike being bought, improving the spread's pricing.

## Straddles

A long straddle buys a call and a put at the same strike and expiry, usually at the money. The position profits from a large move in either direction; the underlying must travel beyond the strike by more than the combined premium before expiry to win. Straddles are pure volatility trades: delta starts near zero, gamma and vega are large, and theta decay is punishing when nothing happens. Buyers position ahead of binary events — earnings, drug trials, court rulings — betting realised movement exceeds what implied volatility already prices. Sellers of straddles collect rich premium but face unlimited risk, so they typically hedge delta dynamically or convert the position into an iron butterfly by buying wings.

## Strangles

A strangle buys (or sells) an out-of-the-money call and an out-of-the-money put with the same expiry but different strikes. Long strangles are cheaper than straddles and need a bigger move to pay off, since both options start out of the money. Short strangles are a staple of premium-selling strategies: the seller wins if the underlying stays between the strikes, keeping both premiums. The short strangle's risk profile is the classic "picking up nickels in front of a steamroller" — high win rate, occasional catastrophic loss when the underlying gaps through a wing. Professional sellers size them small, diversify across underlyings, and often define risk by buying further-out wings, turning the position into an iron condor.

## Butterflies

A long butterfly combines two verticals: buy one call at a low strike, sell two calls at a middle strike, buy one call at a high strike (equally spaced). The position costs a small debit and pays off maximally when the underlying pins the middle strike at expiry, decaying to nothing beyond the wings. Butterflies are bets on where the underlying will settle and on realised volatility being lower than implied. Their Greeks are distinctive: negligible vega and delta at initiation, with gamma and theta exploding near the body strike close to expiry. Market makers read the prices of butterflies across strikes as the market's implied probability density of the terminal price — a butterfly centred at K prices the density near K.

## Iron Condors

An iron condor sells an out-of-the-money put spread and an out-of-the-money call spread on the same expiry, collecting a net credit. The seller profits if the underlying finishes between the short strikes, keeping the full credit; losses are capped by the long wings at the spread width minus the credit. It is a defined-risk version of the short strangle and one of the most traded retail income structures. Key management decisions are strike selection (commonly around the 15–20 delta), width of the wings, and when to close — many traders exit at 50% of maximum profit to avoid the accelerating gamma risk of the final weeks. The structure is short vega, so falling implied volatility helps.

## Calendar Spreads

A calendar (time) spread sells a near-dated option and buys a longer-dated option at the same strike. Because theta decay accelerates as expiry approaches, the short front-month option decays faster than the long back-month option, and the spread widens if the underlying stays near the strike. Calendars are long vega — a rise in implied volatility lifts the longer-dated leg more — making them a way to buy volatility while collecting near-term decay. Risks include a large immediate move away from the strike and shifts in the term structure: if front-month volatility spikes relative to back-month (term-structure inversion, common in panics), the spread loses even without spot moving. Diagonal spreads vary the strikes as well as the expiries.
