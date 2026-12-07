# Data provenance and preparation

The primary source is [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), Chen (2012), DOI [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D), licensed CC BY 4.0. The original ZIP and its two-worksheet Excel workbook remain under ignored `data/raw/uci/`. The canonical transaction lines are written to ignored `data/processed/uci.parquet`. Aggregate quality reports and checksums are published under `results/uci/`.

From the project directory, run:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_data --dataset uci
.\.venv\Scripts\python.exe -m scripts.run_analysis --dataset uci
```

On Linux, substitute `.venv/bin/python` for the Python executable. The acquisition checks ZIP CRC, records SHA-256 and checks the extracted workbook against its archive member. A configured source checksum is enforced; `--expected-sha256` can explicitly pin another verified snapshot.

Both source worksheets are read in full. Exact duplicates of the original eight fields are removed across and within worksheets, keeping the first occurrence. Identical records cannot reveal whether a duplicate was an accidental repetition or a genuine repeated invoice line; this cleaning assumption can undercount genuinely repeated equal lines. Nonidentical lines for the same order/product remain for quantity and value calculations. Binary baskets and order popularity count each order/product pair once.

Positive paid purchases require a valid timestamp, invoice, country, product, finite positive quantity and finite positive price. Cancellation invoices, negative returns, zero quantities/prices and explicitly identified administrative stock codes are excluded from the primary dataset. These include `ADJUST`, `ADJUST2`, `AMAZONFEE`, `B`, `BANK CHARGES`, `C2`, `C3`, `CRUK`, `D`, `DOT`, `M`, `POST`, `S`, `GIFT` and `GIFT_` vouchers, and `TEST001`/`TEST002`. Excluded codes, source descriptions and affected line counts are reported. Code format alone does not identify merchandise: actual source inspection confirmed that `DCGS0003` is a boxed glass ashtray, other `DCGS` codes include bags and dog collars, `PADS` contains cushion inserts, and `SP1002` is a child's chalkboard/easel. These positive paid merchandise lines are retained and separately summarized. No statistical popularity or activity filter is learned globally. Missing customer IDs remain missing and valid anonymous purchases remain in order-level analyses.

Order keys combine the source invoice, country and recorded customer ID (or an anonymous marker). Length-prefixed invoice/country segments avoid accidental delimiter collisions. Conflicting invoice/customer/country mappings become separate complete keys; no identity is imputed. Every key receives its earliest source timestamp. Quality reports count conflicting mappings and changed timestamps. These deterministic rules prevent canonical orders from crossing temporal partitions. Positive UCI invoices are recorded purchases, not verified fulfilled orders.

Descriptions are normalized within each line. A display name is selected from descriptions observed in the applicable input period, using frequency then lexical tie-breaking. Recommendation code must pass historical data to this function; full-history descriptive names must not become a historical candidate-eligibility signal.

## Supplementary TheLook adapter

[TheLook eCommerce](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce) is synthetic and remains independent of UCI. The adapter inspects actual schemas for `users`, `orders`, `order_items` and `products` before extraction. The query is versioned as `src/data/thelook_snapshot.sql`; a fixed date interval and extraction metadata, observed coverage, row counts, original snapshot checksum and canonical checksum are retained. No personal demographic fields are selected.

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_data --dataset thelook --start 2024-12-01 --end 2026-12-01
```

The command requires application-default Google Cloud credentials and an authorized query project. It first dry-runs the query and records estimated bytes. The default authorized scan limit is zero bytes; no extraction query executes when the estimate exceeds that cap. Access and cost blockers are saved in `results/thelook/access_status.json`. A positive `--max-bytes-billed` cap should only be supplied after explicit authorization of that resource use. Credentials remain outside the project and are never committed.

The purchase definition requires order status `Complete`, positive item sale prices, and all items in the included order to have status `Complete`. Each original order-item ID represents one unit; separate identical item sales are retained. Prices are USD sale prices. Order timestamps are converted explicitly to UTC. Equal canonical lines are not automatically duplicates because distinct order-item IDs represent separate units.

Three relative origins use the most recent 24 consecutive complete calendar months, with a 12-month initial training period, two validation months and two test months, advancing four months per origin. With 13–23 complete months, the initial training period is shortened and disclosed. Fewer than 13 consecutive complete months is insufficient for this full comparable protocol. The reference market is frozen from the largest initial-training order count. Results from a blocked or insufficient extraction are unavailable; deterministic test fixtures are never reported as TheLook findings.

## Published aggregate schemas

- `market_profiles.parquet`: country totals, basket/value means, coverage, concentration and descriptive bulk-purchase indicators.
- `monthly.parquet`: country/month orders, customers, value, units, product count and identified/anonymous order counts.
- `product_demand.parquet`: all observed country/product counts, all four demand measures, local/global penetration, lift and a flag requiring at least five local orders for highlighted lift.
- `global_product_demand.parquet`: global product demand distributions.
- `market_similarity.parquet`: long-form cosine similarity of sparse normalized distinct-order frequency vectors.
- `similarity_over_time.parquet` and `temporal_changes.parquet`: descriptive changes by year and adjacent observed market months.
- `order_distribution.parquet` and `customer_distribution.parquet`: aggregate quantiles without individual order/customer identifiers.

Full-history descriptive thresholds use the strict `>` 99th-percentile rule with linear quantiles. Historical model sensitivities must independently learn thresholds before their own cutoff. Neither country differences nor market similarity establishes cultural differences. Historical purchases do not measure product exposure, inventory availability, causal sales uplift or current consumer demand.
