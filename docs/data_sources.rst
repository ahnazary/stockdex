Data Sources
============

Each data source returns pandas DataFrames. Every method name starts with
its source, e.g. ``macrotrends_income_statement`` or ``finviz_revenue_by_segment``.

.. list-table::
   :header-rows: 1
   :widths: 18 18 64

   * - Source
     - Prefix
     - Best for
   * - Digrin
     - ``digrin_``
     - Full dividend history, payout ratio, dividend growth rate and
       long-term fundamentals
   * - Macrotrends
     - ``macrotrends_``
     - Up to 15 years of statements, margins, ratios and revenue
   * - Finviz
     - ``finviz_``
     - Insider trades, revenue by segment, region and product, earnings
       history and revisions
   * - justETF
     - ``justetf_``
     - European ETFs by ISIN (needs Chrome, uses Selenium)

.. toctree::
   :maxdepth: 1

   readme_files/raw_dataframes/finviz_doc
   readme_files/raw_dataframes/digrin_doc
   readme_files/raw_dataframes/macrotrends_doc
   readme_files/raw_dataframes/justetf_doc