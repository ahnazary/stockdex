# Stockdex plugin for Claude

Read-only public stock market data for Claude, powered by the
[Stockdex](https://github.com/ahnazary/stockdex) Python package. The plugin adds
a local MCP server with 12 read-only tools and a skill that tells Claude
when to use them.

| Tool | What it returns | Source |
|---|---|---|
| `get_prices` | Monthly adjusted and unadjusted closing prices, going back decades | Digrin |
| `get_financial_statement` | Annual or quarterly income statement, cash flow or balance sheet, about 15 years | Macrotrends |
| `get_margins_and_ratios` | Gross, operating, EBITDA, pre-tax and net margin history, key financial ratios and revenue history | Macrotrends |
| `get_quarterly_fundamentals` | Long quarterly histories: assets and liabilities, cash and debt, free cash flow, expenses, shares outstanding | Digrin |
| `get_revenue_breakdown` | Annual revenue by business segment, region or product | Finviz |
| `get_analyst_estimates` | EPS forecasts, earnings surprises, P/E and growth forecasts (Zacks consensus) | Nasdaq |
| `get_earnings_reaction` | Price moves around earnings reports, EPS and revenue surprises, and estimate revisions | Finviz |
| `get_insider_trades` | Recent insider buys and sales with price, shares and value | Finviz |
| `get_dividends` | Dividend history | Digrin |
| `get_dividend_metrics` | Payout ratio and dividend growth projections, and annual dividend, yield and payout | Digrin / Finviz |
| `get_splits` | Stock split history | Digrin |
| `get_etf_profile` | European ETF fees, size, price, holdings, countries and sectors by ISIN | justETF |

## Install

Requires [uv](https://docs.astral.sh/uv/). In Claude Code:

```text
/plugin marketplace add ahnazary/stockdex
/plugin install stockdex@stockdex
```

## Example prompts

- "How has Microsoft's stock price moved over the last 10 years?"
- "Show Apple's annual revenue, net income and EPS for the last 15 years."
- "Compare NVIDIA's quarterly free cash flow over the last two years."
- "How has Apple's operating margin changed over the last 15 years?"
- "Where does Apple's revenue come from by region?"
- "How did Tesla's stock react to its last four earnings reports?"
- "What dividends has Coca-Cola (KO) paid recently, and what is its payout ratio?"
- "Have Tesla insiders been buying or selling recently?"
- "What EPS do analysts expect for Apple next quarter?"
- "What are the TER and top holdings of the ETF IE00B4L5Y983?"

## What the plugin runs, sends and stores

- **Runs:** the MCP server starts locally with
  `uvx --from "stockdex[mcp]==2.0.0" stockdex-mcp`, which installs the pinned
  Stockdex release from PyPI.
- **Sends:** only ticker symbols, ISINs and request parameters (date range,
  statement type, metric names, dataset, row limit) to Macrotrends
  (`www.macrotrends.net`), Digrin (`www.digrin.com`), Finviz (`finviz.com`),
  justETF (`www.justetf.com`) and Nasdaq (`www.nasdaq.com`, `api.nasdaq.com`).
  No account, API key, personal data or conversation content is sent.
- **Stores:** nothing. There is no telemetry, logging of requests, or local
  cache beyond the process lifetime.

Provider privacy policies:
[Macrotrends](https://www.macrotrends.net/privacy-policy),
[Digrin](https://www.digrin.com/privacy-policy),
[Finviz](https://finviz.com/privacy.ashx),
[justETF](https://www.justetf.com/en/privacy-policy.html),
[Nasdaq](https://www.nasdaq.com/privacy-statement).

## Troubleshooting

- **Tools don't appear:** check that `uvx` is on your `PATH` (`which uvx`) and
  restart Claude Code.
- **`rate_limited` or `provider_error`:** the provider throttled the request.
  Wait a few minutes before trying again.
- **`provider_blocked`:** the website refused the request, usually because of
  bot protection. Macrotrends does this from some networks. Try again later.
- **`layout_changed`:** a scraped website (Macrotrends, Digrin, Finviz or
  justETF) changed its pages. Please report it as an issue.
- **`no_data`:** the provider returned nothing for that ticker or period. This
  does not mean the value is zero.

Full documentation: <https://ahnazary.github.io/stockdex/claude.html>.
Report issues: <https://github.com/ahnazary/stockdex/issues>.

Stockdex is not investment advice. Data comes from third-party providers and
may be delayed, incomplete or unavailable.

Stockdex is an independent, unofficial project and is not affiliated with,
endorsed by, or sponsored by Nasdaq, Digrin, Macrotrends, justETF, Finviz or
any other data provider. Data belongs to its providers, and you are
responsible for following their terms of use. Intended for personal, research
and educational use only.
