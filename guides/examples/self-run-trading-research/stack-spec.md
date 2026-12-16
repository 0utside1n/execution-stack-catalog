# Self-run trading research stack — planning only

Status: never built. This is a list of choices, not a build guide, trading advice, a recommendation or a tested installation. See [stack-spec.json](stack-spec.json), format 0.4. Catalog revision: `24e67e695ed6a36d739e0dcb6c152b4a16773015`.

## What it is

A research setup you run yourself, from separate parts: price data, your rules, a backtest engine (a program that runs rules on past prices), storage, and a screen to read the results. It starts on your own computer. Nothing in it places an order.

## How it differs from "Manual trading research"

| | [Manual trading research](../manual-trading-research/stack-spec.md) | This one |
|---|---|---|
| Where the work happens | Inside TradingView, by hand | In programs you run yourself |
| Already picked | TradingView charts and backtests, Pine rules | Docker Compose and written approval limits |
| Price data | Comes with the charts | You choose a source and check its terms |
| Broker connection | Left out | Optional, and the last thing to decide |
| Suits | Testing ideas without running software | Swapping parts, keeping your own data, repeating a test exactly |

You can use both.

## Suggested order for deciding

1. Which markets you study.
2. The backtest engine and the price data, together: each must cover those markets.
3. Where rules are written, then where data and results are stored.
4. The screen.
5. Backups, and where keys are kept.
6. Extras: indicators, reports, AI research helpers.
7. Much later, if ever: a server, private access, a broker connection.

## What is already filled in

- **Docker Compose**, so each part runs in its own container.
- **Approval limits** for any AI helper. They are written rules; nothing here enforces them.

Everything else is open on purpose. The options named in the spec are examples from the catalog, in no order of preference.

## Before anyone builds it

- Read the data source's terms. Being able to download prices does not mean you may keep or share them.
- Some engines can also place orders. Leave that part unconfigured.
- A good backtest is not proof of future results. Include costs, and keep some data aside that the rules have never seen.
- Recheck every version, licence and cost; the catalog records dates, not live facts.
- Use the [guide template](../../template/README.md) to turn your finished choices into steps.
