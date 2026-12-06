Use with Claude
===============

Stockdex includes a local, read-only `Model Context Protocol
<https://modelcontextprotocol.io>`_ (MCP) server, so Claude can look up stock
data for you. It provides 12 read-only tools:

* ``get_prices``: monthly adjusted and unadjusted closing prices going back decades (Digrin)
* ``get_financial_statement``: annual or quarterly income statement, cash flow or balance sheet, about 15 years (Macrotrends)
* ``get_margins_and_ratios``: gross, operating, EBITDA, pre-tax and net margin history, key financial ratios and revenue history (Macrotrends)
* ``get_quarterly_fundamentals``: long quarterly histories of assets, liabilities, cash, debt, free cash flow, net income, expenses and shares outstanding (Digrin)
* ``get_revenue_breakdown``: annual revenue by business segment, region or product (Finviz)
* ``get_analyst_estimates``: Zacks consensus earnings surprises, quarterly and yearly EPS forecasts, P/E and growth forecasts (Nasdaq)
* ``get_earnings_reaction``: price moves around earnings reports, EPS and revenue surprises, estimate revisions and annual EPS and sales since about 2010 (Finviz)
* ``get_insider_trades``: recent insider buys and sales with price, shares and value (Finviz)
* ``get_dividends``: dividend history (Digrin)
* ``get_dividend_metrics``: payout ratio and dividend growth projections, and annual dividend, yield and payout, and ex-dividend dates (Digrin / Finviz)
* ``get_splits``: stock split history (Digrin)
* ``get_etf_profile``: basics, price, top holdings, countries and sectors of a European ETF by ISIN (justETF)

Statement histories and margins come from Macrotrends, prices, dividends,
splits and long quarterly fundamentals from Digrin, revenue breakdowns,
insider trades and earnings reactions from Finviz, consensus forecasts from
Nasdaq, and European ETF data from justETF.

The server runs on your computer and needs no API key. Requests go to
Macrotrends, Digrin, Finviz, Nasdaq and justETF, and results you use in a
conversation are sent to Claude.

Claude Desktop (one click)
--------------------------

1. Download ``stockdex.mcpb`` from the latest
   `GitHub release <https://github.com/ahnazary/stockdex/releases/latest>`_.
2. Double-click the file, or drag it into **Settings → Extensions** in Claude
   Desktop, and click **Install**.

Claude Desktop installs Python and the dependencies itself. You don't need a
terminal.

.. _claude-code-plugin:

Claude Code (plugin)
--------------------

The plugin adds the MCP server and a skill that tells Claude when and how to
use it. It requires `uv <https://docs.astral.sh/uv/>`_.

.. code-block:: text

   /plugin marketplace add ahnazary/stockdex
   /plugin install stockdex@stockdex

Then ask, for example, *"How have Apple's revenue and net income changed over
the last 15 years?"*

Other MCP clients
-----------------

Any MCP client that can start a stdio server can run it with ``uvx``:

.. code-block:: json

   {
     "mcpServers": {
       "stockdex": {
         "command": "uvx",
         "args": ["--from", "stockdex[mcp]", "stockdex-mcp"]
       }
     }
   }

If you'd rather use pip, run ``pip install "stockdex[mcp]"`` and set
``command`` to ``stockdex-mcp``.

Command line
------------

The same operations are also available as a JSON command-line tool:

.. code-block:: sh

   pip install stockdex
   stockdex-claude prices AAPL --limit 5
   stockdex-claude financial-statement AAPL --statement cash_flow --frequency quarterly
   stockdex-claude dividends KO

Arguments and limits
--------------------

* **Tickers** are plain exchange symbols, e.g. ``AAPL`` or ``MSFT``. Most
  providers cover US listings best. ``get_etf_profile`` takes an ISIN instead.
* **limit** sets how many rows come back (1–500, default 20, newest first).
  Output is also capped at 256 KiB.
* **Datasets**: tools such as ``get_margins_and_ratios`` and
  ``get_dividend_metrics`` take a ``dataset`` argument that selects one view;
  each tool lists its allowed values and default.
* **Prices** are monthly closes from Digrin. These are historical values, not
  real-time quotes.
* **Financial statements** (``get_financial_statement``, Macrotrends):

  * ``statement`` is ``income_statement`` (default), ``cash_flow`` or
    ``balance_sheet``.
  * ``frequency`` is ``annual`` (default) or ``quarterly``.
  * ``start_date`` and ``end_date`` are ``YYYY-MM-DD``; the end date is
    exclusive.
  * About 15 years of history. ``metrics`` takes up to 20 Macrotrends row
    names, e.g. ``Revenue`` or ``Net Income`` (case-insensitive), and output
    columns are those names. Amounts are in millions of the reporting
    currency, but per-share figures such as EPS and ratios are not scaled: an
    EPS of ``7.46`` is 7.46 per share.

Reading results
---------------

Every call returns a JSON envelope. Check ``ok`` first, then use
``records`` and ``columns``. The envelope also includes ``source``,
``retrieved_at``, ``warnings`` and ``truncated``. When a call fails,
``error.code`` is one of:

* ``invalid_input``: an argument is out of range or malformed.
* ``busy``: another request is still running.
* ``rate_limited``: the provider asked to slow down.
* ``provider_blocked``: the website refused the request, usually because of
  bot protection. Try again later.
* ``layout_changed``: a scraped page no longer has the expected structure.
  This says nothing about the value itself.
* ``network_error``, ``no_data``, ``provider_schema_error`` or
  ``provider_error``.

* Check the units each tool states. Macrotrends statement units are
  described above.
* ``null`` means the value is missing, not zero.
* Only one provider request runs at a time. Respect provider rate limits and
  terms of use.
* The data isn't guaranteed to be accurate and is not investment advice.
* Stockdex is an independent, unofficial project and is not affiliated with,
  endorsed by, or sponsored by Nasdaq, Digrin, Macrotrends, justETF, Finviz or
  any other data provider. Data belongs to its providers; you are responsible
  for following their terms of use. Intended for personal, research and
  educational use only.
