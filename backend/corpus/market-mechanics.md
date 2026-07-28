# Options Market Mechanics

## Contract Specifications and Multipliers

A standard US equity option contract controls 100 shares of the underlying; the quoted premium is per share, so a $2.50 option costs $250 per contract. Strike intervals, expiration cycles, and exercise style are set by the listing exchange under OCC standards. Index options use index multipliers (SPX is $100 per index point), and mini or micro contracts scale notional down for smaller accounts. Corporate actions — splits, special dividends, mergers — trigger contract adjustments: a 2-for-1 split typically halves the strike and doubles the share count, while unusual events can produce non-standard deliverables. Reading the contract's deliverable is essential after any corporate action, because adjusted options often quote confusingly against the new share price.

## Expiration Cycles and Weeklies

Traditional equity options expired on the Saturday following the third Friday of the expiration month, with each stock assigned to a quarterly cycle; the third-Friday "monthly" remains the benchmark expiry with the deepest liquidity. Weekly options, introduced in 2005 and vastly expanded since, list new expiries every week, and the most active products — SPX, SPY, QQQ and large single names — now have expirations every trading day ("0DTE" options). Short-dated expiries concentrate gamma: an at-the-money option with hours to live has enormous gamma and theta, and dealer hedging of 0DTE flow is a much-debated driver of intraday index dynamics. Expiration time also matters: a.m.-settled index options stop trading the prior afternoon and settle to the opening print.

## Margin Requirements for Option Positions

Long options require full payment of premium and no margin. Short options require collateral because losses can vastly exceed the premium received. Under Reg-T style rules, a naked short equity call or put requires roughly 20% of the underlying value minus the out-of-the-money amount plus the premium, with a floor around 10%; brokers layer their own house requirements on top. Defined-risk structures margin at their maximum loss — a short vertical spread requires the strike width minus credit received. Portfolio margin accounts instead stress the whole position across price and volatility scenarios (typically ±15% moves) and margin the worst-case loss, which can cut requirements dramatically for hedged books. Margin expands in stress: brokers raise requirements exactly when positions are losing.

## Assignment: How Short Option Holders Get Chosen

When a holder exercises, the OCC assigns the obligation to a clearing member with a short position in that series, chosen by lottery; the broker then allocates the assignment to one of its short customers, usually randomly or first-in-first-out. Assignment on a short call obliges delivery of 100 shares at the strike (creating short stock if unowned); assignment on a short put obliges purchase of 100 shares at the strike. American-style shorts can be assigned any day, but the realistic triggers are deep in-the-money options with little time value and imminent ex-dividend dates for calls. Assignment notices arrive the next morning, so a trader can wake up to a stock position — and the associated overnight gap risk — they did not choose.

## Pin Risk and Expiration-Day Uncertainty

Pin risk arises when the underlying closes at expiry almost exactly at a short option's strike. The short seller cannot know how many contracts will be exercised: in-the-money by a penny triggers auto-exercise, but holders can file contrary exercise instructions, and the underlying can move after the close while exercise decisions remain open. The result is uncertain share delivery — a trader flat on paper may discover on Monday they are long or short thousands of shares. Market makers manage pin risk by flattening positions at pinned strikes before the close or negotiating exercises. The related phenomenon of "pinning" — spot gravitating toward large open-interest strikes at expiry — is attributed to dealers' delta-hedging of their gamma near the strike.

## Open Interest and Volume

Volume counts contracts traded during a session; open interest counts contracts outstanding — created when a buyer and seller both open, destroyed when both close. Rising open interest with rising volume signals new positioning; heavy volume with falling open interest signals liquidation or rolling. Open interest concentrations matter mechanically: strikes with large open interest anchor dealer hedging flows, feed pinning effects at expiry, and mark levels where gamma exposure flips. Traders also read the put-call ratio and unusual volume relative to open interest as sentiment or informed-flow signals, though most apparent "unusual activity" is hedging, spreading, or rolling rather than directional conviction.

## Market Makers and the Bid-Ask Spread

Options market makers quote two-sided prices across thousands of series, earning the bid-ask spread while hedging away directional risk. On receiving a fill, a market maker immediately delta-hedges with the underlying, transforming the position into a volatility book managed via gamma, vega, and theta limits. Spread width reflects hedging cost and risk: liquid at-the-money near-dated series in heavily traded names quote pennies wide, while far out-of-the-money wings, long-dated series, and hard-to-borrow names quote wide. Displayed size is a fraction of true liquidity; electronic auctions and price-improvement mechanisms often fill retail orders inside the quoted spread. Competition among market-making firms, payment for order flow, and exchange fee structures all shape the effective spread an order actually pays.

## The Clearinghouse: OCC and Counterparty Risk

The Options Clearing Corporation stands between every buyer and seller of listed US options, becoming the counterparty to both sides after each trade is matched. This novation eliminates bilateral counterparty risk: an option holder does not care who sold the contract, because performance is guaranteed by the OCC, backed by member margin deposits, a clearing fund, and mutualised loss-sharing. The OCC also standardises contract terms, runs the exercise-and-assignment lottery, auto-exercises expiring in-the-money options, and adjusts contracts for corporate actions. Centralised clearing is why listed options carry negligible counterparty risk compared with bilateral over-the-counter derivatives, which require ISDA agreements, collateral annexes, and credit valuation adjustments.

## Moneyness Vocabulary: ITM, ATM, OTM

Moneyness describes a strike's relation to spot. A call is in the money (ITM) when spot exceeds the strike, at the money (ATM) when they are roughly equal, and out of the money (OTM) when spot is below the strike; puts reverse the inequalities. Intrinsic value is the exercise value — max(S−K, 0) for calls — and time value is the premium in excess of intrinsic. Practitioners refine moneyness beyond these labels: strikes are quoted by delta (a "25-delta put"), by the ratio K/S or log-moneyness ln(K/F), or in standard deviations. Delta conventions dominate volatility markets because a fixed delta tracks the same "distance from the money" as spot and volatility change, which plain strike labels do not.

## Order Types and Execution in Options Markets

Options execution has sharp edges that stock traders underestimate. Market orders in illiquid series can fill at appalling prices because quoted spreads are wide and displayed size is thin — limit orders are the default professional choice. Complex order books let multi-leg structures (spreads, condors, butterflies) trade as a single package at a net price, eliminating leg risk — the danger of one leg filling while the market moves before the other completes. Prices move in defined ticks; many classes quote in pennies only for premiums under $3. Auctions for price improvement, opening rotations, and closing procedures differ by exchange, and during fast markets quotes can be unreliable — experienced traders work mid-market limits and adjust rather than crossing wide spreads.
