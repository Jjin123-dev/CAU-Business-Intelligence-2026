# International Product Demand Analysis

Business Intelligence (52718), Chung-Ang University — Fall 2026

Team: JaeHakJin, Roni, 배수홍, Deividas, 에이데다소이

Generated from verified aggregate artifacts at 2026-12-07T04:50:25.528841+00:00. Dataset: `uci`. Values describe historical purchase representation.

## 1. Introduction and business problem

The research question is: **Under what conditions does adapting product assortments to individual markets improve their relevance compared with a standardized global assortment?** A retailer has limited featured-product slots. Global popularity is simple to maintain, but its product mix may reflect the largest market. Localization can capture different purchase patterns, while also relying on smaller and potentially unstable histories.

## 2. Business Intelligence objectives and application scenario

The merchandising manager examines historical demand, compares a global assortment with country-specific options, reviews validation support, and exports a product selection for a historical campaign. Descriptive views explain purchases, diagnostic views expose concentration and missing identifiers, chronological evaluation measures later purchase representation, and the planner translates supported evidence into an assortment. The application does not estimate incremental sales or profit.

## 3. Social computing and collective purchasing behavior

Customers contribute historical product interactions, aggregated geographically and behaviorally. Binary customer profiles are normalized, reduced by Truncated SVD, and clustered with K-means. Basket co-purchases and item-based collaborative filtering supply separate product relationships. Cross-market transfer aggregates preferences of up to three sufficiently supported similar markets. These relationships contain no observed friendship, communication or influence network.

Selected historical community fits:

| origin_id | k | silhouette | min_size | sizes | stability_ari_mean | stability_ari_min |
| --- | --- | --- | --- | --- | --- | --- |
| UCI-1 | 12 | 0.0511 | 214 | 299,229,214,332,363,595,614,557,441,227,242,274 | 0.5320 | 0.4239 |
| UCI-2 | 12 | 0.0489 | 172 | 461,804,391,665,566,201,401,312,172,312,303,320 | 0.5969 | 0.4900 |
| UCI-3 | 12 | 0.0498 | 310 | 375,638,478,525,366,393,324,371,607,467,558,310 | 0.4226 | 0.3998 |

The existence of a positive silhouette is a feasibility check, not proof of a naturally occurring social community. Stability across seeds and country coverage are reported separately. Operational hybrid fallbacks are not evidence that clustering succeeds.

## 4. Dataset and preprocessing

The UCI source is [Chen (2012), Online Retail II, UCI Machine Learning Repository](https://doi.org/10.24432/C5CG6D), licensed CC BY 4.0. Both worksheets are read in full.

Original invoice-line records are cleaned deterministically: exact duplicates, malformed fields, cancellation invoices, nonpositive quantities/prices and administrative stock codes are excluded. Valid anonymous purchases remain in demand and basket analyses. Distinct order/product pairs define binary interactions; quantities and recorded values retain valid non-identical lines. A stable compound order key and earliest canonical timestamp keep complete baskets in one partition. Positive UCI invoices are paid-purchase records; fulfillment is unobserved.

| Quantity | Observed value |
| --- | --- |
| Original rows | 1067371 |
| Canonical transaction lines | 1003357 |
| Orders | 39516 |
| Identified customers | 5852 |
| Anonymous orders | 2922 |
| Products | 4725 |
| Markets | 43 |
| Recorded purchase value | 19643861.637 GBP |
| Purchase dates | 2009-12-01 07:45:00 to 2011-12-09 12:50:00 |

The complete provenance, source and canonical SHA-256 checksums, workbook structure, exclusion counts and overlapping versus sequential counts are retained in `results/uci/provenance.json` and `data_quality.json`.

Exact duplicate rows removed: 34335, including 12133 within-sheet and 22202 cross-sheet duplicates. Sequential exclusions below follow duplicate removal; overlapping diagnostic masks must not be summed as if disjoint.

| operation | removed_lines | remaining_lines |
| --- | --- | --- |
| malformed_required_field | 0 | 1033036 |
| cancellation_invoice | 19104 | 1013932 |
| nonpositive_quantity | 3393 | 1010539 |
| nonpositive_price | 2626 | 1007913 |
| non_merchandise_code | 4556 | 1003357 |

TheLook access/extraction status: `{"dataset_id": "thelook", "attempted_at_utc": "2026-12-06T15:29:34.270306+00:00", "source_tables": ["bigquery-public-data.thelook_ecommerce.users", "bigquery-public-data.thelook_ecommerce.orders", "bigquery-public-data.thelook_ecommerce.order_items", "bigquery-public-data.thelook_ecommerce.products"], "included_start": "2024-12-01", "included_end_exclusive": "2026-12-01", "query_file": "src/data/thelook_snapshot.sql", "maximum_bytes_billed": 0, "synthetic_behavior": true, "is_fixture": false, "status": "blocked", "error_type": "DefaultCredentialsError", "reason": "Your default credentials were not found. To set up Application Default Credentials, see https://cloud.google.com/docs/authentication/external/set-up-adc for more information.", "results_available": false, "official_snapshot_attempt": {"attempted_at_utc": "2026-12-07T03:30:31.414715+00:00", "documentation": "https://codelabs.developers.google.com/codelabs/bigquery-measures", "source": "gs://sample-data-and-media/thelook_dataset_snapshot/", "request": "Anonymous listing of orders snapshot objects through the Cloud Storage JSON API", "http_status": 401, "reason": "Anonymous caller does not have storage.objects.list access to the Google Cloud Storage bucket.", "data_downloaded": false, "queries_executed": 0, "charges_incurred": 0}}`. The adapter keeps the two datasets independent and checks schemas and estimated query costs before extraction. No fixture is presented as a TheLook result. Its synthetic behavior supplies supplementary methodological evidence only.

## 5. International product demand analysis

![Market distribution](figures/market_distribution.png)

| country | orders | customers | customer_coverage | products | average_basket_size | top_customer_value_share | market_order_share |
| --- | --- | --- | --- | --- | --- | --- | --- |
| United Kingdom | 36184 | 5334 | 0.9220 | 4714 | 25.2172 | 0.0407 | 0.9157 |
| Germany | 753 | 107 | 1.0000 | 2169 | 20.9495 | 0.0916 | 0.0191 |
| France | 598 | 93 | 0.9866 | 2029 | 21.9381 | 0.1053 | 0.0151 |
| EIRE | 581 | 3 | 0.9088 | 2833 | 29.0895 | 0.5166 | 0.0147 |
| Netherlands | 216 | 22 | 1.0000 | 1244 | 23.0324 | 0.9581 | 0.0055 |
| Spain | 144 | 38 | 1.0000 | 1406 | 24.5417 | 0.1969 | 0.0036 |
| Belgium | 143 | 29 | 1.0000 | 987 | 20.3566 | 0.1265 | 0.0036 |
| Sweden | 99 | 19 | 0.9899 | 585 | 12.9798 | 0.5536 | 0.0025 |
| Australia | 89 | 15 | 1.0000 | 787 | 20.0225 | 0.8584 | 0.0023 |
| Portugal | 85 | 23 | 0.9765 | 957 | 28.1176 | 0.2125 | 0.0022 |
| Switzerland | 85 | 22 | 0.9647 | 1279 | 35.9412 | 0.2507 | 0.0022 |
| Italy | 59 | 17 | 1.0000 | 785 | 23.9153 | 0.1690 | 0.0015 |
| Channel Islands | 54 | 13 | 1.0000 | 775 | 28.5926 | 0.2819 | 0.0014 |
| Finland | 54 | 13 | 1.0000 | 580 | 18.1667 | 0.2544 | 0.0014 |
| Denmark | 42 | 12 | 1.0000 | 446 | 17.9762 | 0.5046 | 0.0011 |

Showing 15 of 43 rows; the full artifact is available in `results/`.

The observed population covers 43 markets. Different market sizes and customer identification shares change the evidence available for localization. Demand lift compares local and global order penetration; highlighted products require at least five local supporting orders. Full demand tables also contain distinct-customer, quantity and recorded-value measures. They describe this retailer's exposure and purchases rather than national cultural preferences.

United Kingdom contributes 91.57% of valid observed orders. Consequently, the retailer-wide baseline weights this market heavily rather than representing an equal-market average. In Netherlands, the largest identified customer's share of identified recorded purchase value is 95.81%. Country-level demand can therefore reflect a concentrated customer population rather than broad national preferences. Anonymous purchases account for 22.60% of retained lines but 7.39% of orders. Dropping missing identifiers would change basket representation as well as customer coverage.

![Monthly orders](figures/monthly_orders.png)

## 6. Recommendation methods

Global and local popularity use distinct-order penetration on the same scale. Hybrid scores combine them with fixed weights 0, 0.25, 0.5, 0.75 and 1, or adaptive weight n/(n+tau), tau in 50, 200, 500 and 1000. One shared configuration is chosen by supported country-macro validation hit rate at K=10; ties favor adaptive weighting and stronger global shrinkage.

Behavioral recommendations weight community product penetrations by historical identified-order composition. They blend with hybrid popularity using the identified-order share q. Customer-weighted composition is a sensitivity analysis. The primary A–D comparison remains separate from cross-market transfer, global/local greedy coverage and personalized item-based CF. Greedy selection accounts for overlap between already-covered baskets. CF uses cosine similarities on binary customer interactions, at least three co-interacting customers and at most 100 neighbors per product.

All methods share the pre-cutoff catalog, deterministic product-ID tie-breaking, recommendation budgets, unique products and labeled fills. Product activity is an historical proxy, not verified inventory.

## 7. Product association analysis

Historical binary baskets generate pairwise directional rules. Global rules require at least 10 co-purchase baskets, local rules at least five and 200 local baskets, with lift above one. Complementary products rank by confidence, then lift, co-purchase count and product ID. Insufficient local evidence triggers a labeled global fallback and popularity fill.

The held-out task uses each historically eligible product as an anchor, hides the other basket products, excludes the anchor from recommendations, and keeps unseen hidden products in targets. Anchor results are averaged within baskets before baskets are averaged.

| country | method | k | hit_rate | recall | basket_count | total_baskets | excluded_baskets | anchor_count | historically_eligible_anchor_count | all_anchor_count | fallback_rate | global_fallback_rate | local_eligible | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EIRE | global_rules | 5 | 0.5899 | 0.0501 | 32 | 34 | 2 | 939 | 939 | 970 | 0.0511 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | global_popularity | 5 | 0.4301 | 0.0219 | 32 | 34 | 2 | 939 | 939 | 970 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | local_rules | 5 | 0.5489 | 0.0488 | 32 | 34 | 2 | 939 | 939 | 970 | 0.2098 | 0.5825 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | local_popularity | 5 | 0.2479 | 0.0163 | 32 | 34 | 2 | 939 | 939 | 970 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | global_rules | 5 | 0.6278 | 0.0741 | 43 | 46 | 3 | 889 | 889 | 924 | 0.0259 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | global_popularity | 5 | 0.3554 | 0.0283 | 43 | 46 | 3 | 889 | 889 | 924 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | local_rules | 5 | 0.6581 | 0.0778 | 43 | 46 | 3 | 889 | 889 | 924 | 0.1462 | 0.3476 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| France | local_popularity | 5 | 0.5389 | 0.0533 | 43 | 46 | 3 | 889 | 889 | 924 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | global_rules | 5 | 0.4926 | 0.0507 | 47 | 50 | 3 | 781 | 781 | 830 | 0.0397 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | global_popularity | 5 | 0.3250 | 0.0273 | 47 | 50 | 3 | 781 | 781 | 830 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | local_rules | 5 | 0.5176 | 0.0606 | 47 | 50 | 3 | 781 | 781 | 830 | 0.1921 | 0.4008 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| Germany | local_popularity | 5 | 0.4176 | 0.0442 | 47 | 50 | 3 | 781 | 781 | 830 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | global_rules | 5 | 0.5878 | 0.0845 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.0373 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | global_popularity | 5 | 0.3837 | 0.0301 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | local_rules | 5 | 0.5871 | 0.0846 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.0119 | 0.0060 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| United Kingdom | local_popularity | 5 | 0.3837 | 0.0301 | 2103 | 2292 | 189 | 54302 | 54302 | 56082 | 0.0000 | 0.0000 | True | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| EIRE | global_rules | 5 | 0.5560 | 0.0662 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.0714 | 0.0000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | global_popularity | 5 | 0.4590 | 0.0193 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.0000 | 0.0000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | local_rules | 5 | 0.5757 | 0.0660 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.2361 | 0.5042 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |
| EIRE | local_popularity | 5 | 0.4601 | 0.0259 | 49 | 53 | 4 | 1190 | 1190 | 1305 | 0.0000 | 0.0000 | True | uci | UCI-2 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | dfcb1ca4af798ff58415641acfab240493e9749d2cc4df270771037544f2e6d5 | 2011-06-01 00:00:00 | primary |

Showing 20 of 48 rows; the full artifact is available in `results/`.

| origin_id | country | rule_scope | historical_rule_count | defined_future_lifts | positive_future_lifts | median_future_lift |
| --- | --- | --- | --- | --- | --- | --- |
| UCI-1 | EIRE | EIRE | 1229 | 610 | 279 | 0.0000 |
| UCI-1 | EIRE | GLOBAL | 13929 | 2256 | 960 | 0.0000 |
| UCI-1 | France | France | 960 | 759 | 490 | 2.3000 |
| UCI-1 | France | GLOBAL | 13929 | 1363 | 775 | 2.5556 |
| UCI-1 | Germany | GLOBAL | 13929 | 1387 | 633 | 0.0000 |
| UCI-1 | Germany | Germany | 1286 | 754 | 429 | 2.2222 |
| UCI-1 | United Kingdom | GLOBAL | 13929 | 10761 | 8433 | 4.1622 |
| UCI-1 | United Kingdom | United Kingdom | 16475 | 11884 | 8851 | 3.7208 |
| UCI-2 | EIRE | EIRE | 1518 | 822 | 426 | 1.2619 |
| UCI-2 | EIRE | GLOBAL | 14932 | 2415 | 1040 | 0.0000 |
| UCI-2 | France | France | 1167 | 770 | 441 | 1.7667 |
| UCI-2 | France | GLOBAL | 14932 | 1401 | 626 | 0.0000 |
| UCI-2 | Germany | GLOBAL | 14932 | 1936 | 1052 | 2.9206 |
| UCI-2 | Germany | Germany | 1546 | 1018 | 681 | 2.7500 |
| UCI-2 | United Kingdom | GLOBAL | 14932 | 11041 | 9094 | 5.4309 |
| UCI-2 | United Kingdom | United Kingdom | 17496 | 12214 | 9692 | 4.9388 |
| UCI-3 | EIRE | EIRE | 1986 | 1173 | 627 | 1.6591 |
| UCI-3 | EIRE | GLOBAL | 16478 | 3516 | 1548 | 0.0000 |
| UCI-3 | France | France | 1470 | 1188 | 800 | 3.4643 |
| UCI-3 | France | GLOBAL | 16478 | 3787 | 1809 | 0.0000 |
| UCI-3 | Germany | GLOBAL | 16478 | 3253 | 1374 | 0.0000 |
| UCI-3 | Germany | Germany | 1953 | 1285 | 810 | 3.0000 |
| UCI-3 | United Kingdom | GLOBAL | 16478 | 12215 | 10684 | 6.9382 |
| UCI-3 | United Kingdom | United Kingdom | 19043 | 13365 | 11389 | 6.6304 |

Future support and lift of historically selected rules are stored in `association_future.parquet`; future rules are not mined as predictions. Co-purchases do not establish that a displayed bundle would cause additional sales.

## 8. Experimental methodology

All time intervals are half-open. Complete orders belong to their canonical timestamp. The three UCI calendar origins expand training history and reserve disjoint two-month tests. December 2011 is incomplete and appears only in descriptive outputs.

| origin_id | start | validation_start | test_start | end |
| --- | --- | --- | --- | --- |
| UCI-1 | 2009-12-01 | 2010-12-01 | 2011-02-01 | 2011-04-01 |
| UCI-2 | 2009-12-01 | 2011-04-01 | 2011-06-01 | 2011-08-01 |
| UCI-3 | 2009-12-01 | 2011-08-01 | 2011-10-01 | 2011-12-01 |

Models fit training data for validation; hybrid parameters, market eligibility and strategy choices are frozen before models refit on training plus validation. Test lists are fixed before each test period. The protocol uses K=10 as primary and K=5/20 for sensitivity. All positive held-out orders remain in primary denominators, including anonymous orders and unseen products. Warm-item diagnostics disclose a changed denominator.

Order Hit Rate@K is the proportion of future baskets intersecting the assortment. Recall averages per-order distinct-product recovery. Quantity and recorded-value coverage are ratios of totals. Cross-origin pooling sums each country's numerators and denominators before country-macro averaging; micro results pool orders. The AC cohort compares A–C where all three are eligible, AD compares A–D where all four are eligible, and operational results include fallbacks for historically observed markets. AC order coverage is 97.97%; AD order coverage is 94.32%, relative to 10,262 operational test orders.

The protocol retains its original and effective source identities. An output-equivalent caching correction was made during the first final execution, before result artifacts were written or inspected; the affected phase was restarted. See [execution corrections](corrections.md). The correction did not change research settings, targets or rankings.

Uncertainty uses 1,000 paired bootstrap replicates with seed 42. Identified customers are resampled as clusters across included periods and markets; each anonymous order forms its own cluster. Intervals reflect this dependence assumption and do not imply a causal effect or guaranteed future stability.

## 9. Results and interpretation

Table hit rates and coverage values are proportions from zero to one. Columns explicitly labeled percentage points use a scale from zero to 100. Paired uncertainty bounds use hit-rate difference proportions; multiply by 100 to express percentage points. Undefined values reflect unavailable denominators rather than measured zero performance.

![Primary comparison](figures/primary_comparison.png)

| cohort_id | method | aggregation | value | country_count | order_count |
| --- | --- | --- | --- | --- | --- |
| AC | global | pooled_country_macro | 0.4216 | 11 | 10054 |
| AC | global | pooled_order_micro | 0.4137 | 11 | 10054 |
| AC | hybrid | pooled_country_macro | 0.4999 | 11 | 10054 |
| AC | hybrid | pooled_order_micro | 0.4256 | 11 | 10054 |
| AC | local | pooled_country_macro | 0.5228 | 11 | 10054 |
| AC | local | pooled_order_micro | 0.4296 | 11 | 10054 |
| AD | behavioral | pooled_country_macro | 0.3992 | 3 | 9679 |
| AD | behavioral | pooled_order_micro | 0.4151 | 3 | 9679 |
| AD | global | pooled_country_macro | 0.3891 | 3 | 9679 |
| AD | global | pooled_order_micro | 0.4115 | 3 | 9679 |
| AD | hybrid | pooled_country_macro | 0.5378 | 3 | 9679 |
| AD | hybrid | pooled_order_micro | 0.4222 | 3 | 9679 |
| AD | local | pooled_country_macro | 0.5132 | 3 | 9679 |
| AD | local | pooled_order_micro | 0.4248 | 3 | 9679 |
| operational | behavioral | pooled_country_macro | 0.4907 | 32 | 10262 |
| operational | behavioral | pooled_order_micro | 0.4194 | 43 | 10262 |
| operational | global | pooled_country_macro | 0.4791 | 32 | 10262 |
| operational | global | pooled_order_micro | 0.4143 | 43 | 10262 |
| operational | hybrid | pooled_country_macro | 0.5037 | 32 | 10262 |
| operational | hybrid | pooled_order_micro | 0.4260 | 43 | 10262 |
| operational | local | pooled_country_macro | 0.5097 | 32 | 10262 |
| operational | local | pooled_order_micro | 0.4299 | 43 | 10262 |
| operational | policy | pooled_country_macro | 0.4869 | 32 | 10262 |
| operational | policy | pooled_order_micro | 0.4197 | 43 | 10262 |

The operational country-origin comparison contains 81 defined local/global pairs: 21 have a strictly positive local gain and 4 have a strictly negative gain. These counts include disclosed operational fallbacks; direct method evidence is represented by the common-cohort tables. The largest observed local-minus-global difference is 31.25 percentage points in Belgium (UCI-2); the smallest is -11.76 points in Portugal (UCI-3). These illustrative examples do not change the evaluation cohort.

![Localization by market](figures/localization_by_market.png)

Origin-level macro results:

| cohort_id | origin_id | method | macro_hit_rate | country_count | orders |
| --- | --- | --- | --- | --- | --- |
| AC | UCI-1 | global | 0.4490 | 7 | 2451 |
| AC | UCI-1 | hybrid | 0.5253 | 7 | 2451 |
| AC | UCI-1 | local | 0.5975 | 7 | 2451 |
| AC | UCI-2 | global | 0.4224 | 10 | 2925 |
| AC | UCI-2 | hybrid | 0.5444 | 10 | 2925 |
| AC | UCI-2 | local | 0.5407 | 10 | 2925 |
| AC | UCI-3 | global | 0.4075 | 11 | 4678 |
| AC | UCI-3 | hybrid | 0.4716 | 11 | 4678 |
| AC | UCI-3 | local | 0.4940 | 11 | 4678 |
| AD | UCI-1 | behavioral | 0.4010 | 3 | 2388 |
| AD | UCI-1 | global | 0.4233 | 3 | 2388 |
| AD | UCI-1 | hybrid | 0.5735 | 3 | 2388 |
| AD | UCI-1 | local | 0.5529 | 3 | 2388 |
| AD | UCI-2 | behavioral | 0.4671 | 3 | 2804 |
| AD | UCI-2 | global | 0.4044 | 3 | 2804 |
| AD | UCI-2 | hybrid | 0.5468 | 3 | 2804 |
| AD | UCI-2 | local | 0.5396 | 3 | 2804 |
| AD | UCI-3 | behavioral | 0.3606 | 3 | 4487 |
| AD | UCI-3 | global | 0.3645 | 3 | 4487 |
| AD | UCI-3 | hybrid | 0.5138 | 3 | 4487 |
| AD | UCI-3 | local | 0.4773 | 3 | 4487 |
| operational | UCI-1 | behavioral | 0.5252 | 24 | 2531 |
| operational | UCI-1 | global | 0.5245 | 24 | 2531 |
| operational | UCI-1 | hybrid | 0.5467 | 24 | 2531 |
| operational | UCI-1 | local | 0.5678 | 24 | 2531 |
| operational | UCI-1 | policy | 0.5295 | 24 | 2531 |
| operational | UCI-2 | behavioral | 0.4924 | 28 | 2975 |
| operational | UCI-2 | global | 0.4574 | 28 | 2975 |
| operational | UCI-2 | hybrid | 0.5010 | 28 | 2975 |
| operational | UCI-2 | local | 0.4997 | 28 | 2975 |
| operational | UCI-2 | policy | 0.4632 | 28 | 2975 |
| operational | UCI-3 | behavioral | 0.4496 | 29 | 4756 |
| operational | UCI-3 | global | 0.4412 | 29 | 4756 |
| operational | UCI-3 | hybrid | 0.4655 | 29 | 4756 |
| operational | UCI-3 | local | 0.4740 | 29 | 4756 |
| operational | UCI-3 | policy | 0.4534 | 29 | 4756 |
| warm_item | UCI-1 | behavioral | 0.5330 | 24 | 2500 |
| warm_item | UCI-1 | global | 0.5325 | 24 | 2500 |
| warm_item | UCI-1 | hybrid | 0.5553 | 24 | 2500 |
| warm_item | UCI-1 | local | 0.5765 | 24 | 2500 |
| warm_item | UCI-1 | policy | 0.5377 | 24 | 2500 |
| warm_item | UCI-2 | behavioral | 0.4956 | 28 | 2918 |
| warm_item | UCI-2 | global | 0.4595 | 28 | 2918 |
| warm_item | UCI-2 | hybrid | 0.5042 | 28 | 2918 |
| warm_item | UCI-2 | local | 0.5027 | 28 | 2918 |
| warm_item | UCI-2 | policy | 0.4654 | 28 | 2918 |
| warm_item | UCI-3 | behavioral | 0.4521 | 29 | 4677 |
| warm_item | UCI-3 | global | 0.4437 | 29 | 4677 |
| warm_item | UCI-3 | hybrid | 0.4682 | 29 | 4677 |
| warm_item | UCI-3 | local | 0.4771 | 29 | 4677 |
| warm_item | UCI-3 | policy | 0.4561 | 29 | 4677 |

| cohort_id | method | min_origin_macro | max_origin_macro | origin_range_pp |
| --- | --- | --- | --- | --- |
| AC | global | 0.4075 | 0.4490 | 4.1541 |
| AC | hybrid | 0.4716 | 0.5444 | 7.2878 |
| AC | local | 0.4940 | 0.5975 | 10.3500 |
| AD | behavioral | 0.3606 | 0.4671 | 10.6496 |
| AD | global | 0.3645 | 0.4233 | 5.8791 |
| AD | hybrid | 0.5138 | 0.5735 | 5.9656 |
| AD | local | 0.4773 | 0.5529 | 7.5560 |
| operational | behavioral | 0.4496 | 0.5252 | 7.5542 |
| operational | global | 0.4412 | 0.5245 | 8.3310 |
| operational | hybrid | 0.4655 | 0.5467 | 8.1251 |
| operational | local | 0.4740 | 0.5678 | 9.3796 |
| operational | policy | 0.4534 | 0.5295 | 7.6066 |

Budget sensitivity, using the same frozen K=10 strategy choices:

| method | k | value | country_count | order_count |
| --- | --- | --- | --- | --- |
| behavioral | 5 | 0.3844 | 32 | 10262 |
| behavioral | 10 | 0.4907 | 32 | 10262 |
| behavioral | 20 | 0.5556 | 32 | 10262 |
| global | 5 | 0.3900 | 32 | 10262 |
| global | 10 | 0.4791 | 32 | 10262 |
| global | 20 | 0.5290 | 32 | 10262 |
| greedy_global | 5 | 0.3628 | 32 | 10262 |
| greedy_global | 10 | 0.5262 | 32 | 10262 |
| greedy_global | 20 | 0.5742 | 32 | 10262 |
| greedy_local | 5 | 0.4098 | 32 | 10262 |
| greedy_local | 10 | 0.5102 | 32 | 10262 |
| greedy_local | 20 | 0.5743 | 32 | 10262 |
| hybrid | 5 | 0.3959 | 32 | 10262 |
| hybrid | 10 | 0.5037 | 32 | 10262 |
| hybrid | 20 | 0.5607 | 32 | 10262 |
| hybrid_adaptive | 5 | 0.3970 | 32 | 10262 |
| hybrid_adaptive | 10 | 0.4993 | 32 | 10262 |
| hybrid_adaptive | 20 | 0.5569 | 32 | 10262 |
| hybrid_fixed | 5 | 0.3993 | 32 | 10262 |
| hybrid_fixed | 10 | 0.5071 | 32 | 10262 |
| hybrid_fixed | 20 | 0.5695 | 32 | 10262 |
| local | 5 | 0.4033 | 32 | 10262 |
| local | 10 | 0.5097 | 32 | 10262 |
| local | 20 | 0.5661 | 32 | 10262 |
| policy | 5 | 0.3953 | 32 | 10262 |
| policy | 10 | 0.4869 | 32 | 10262 |
| policy | 20 | 0.5386 | 32 | 10262 |
| transfer | 5 | 0.3691 | 32 | 10262 |
| transfer | 10 | 0.4967 | 32 | 10262 |
| transfer | 20 | 0.5737 | 32 | 10262 |

Separate greedy and cross-market experiments:

| cohort_id | method | aggregation | value | country_count | order_count |
| --- | --- | --- | --- | --- | --- |
| operational | greedy_global | pooled_country_macro | 0.5262 | 32 | 10262 |
| operational | greedy_global | pooled_order_micro | 0.4442 | 43 | 10262 |
| operational | greedy_local | pooled_country_macro | 0.5102 | 32 | 10262 |
| operational | greedy_local | pooled_order_micro | 0.4499 | 43 | 10262 |
| operational | hybrid_adaptive | pooled_country_macro | 0.4993 | 32 | 10262 |
| operational | hybrid_adaptive | pooled_order_micro | 0.4296 | 43 | 10262 |
| operational | hybrid_fixed | pooled_country_macro | 0.5071 | 32 | 10262 |
| operational | hybrid_fixed | pooled_order_micro | 0.4249 | 43 | 10262 |
| operational | transfer | pooled_country_macro | 0.4967 | 32 | 10262 |
| operational | transfer | pooled_order_micro | 0.3657 | 43 | 10262 |

Paired uncertainty:

| origin_id | country | method | difference | lower | upper | orders | clusters | valid_replicates | low_support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UCI-1 | Australia | behavioral | 0.0000 | 0.0000 | 0.0000 | 8 | 5 | 1000 | True |
| UCI-1 | Australia | hybrid | 0.0000 | 0.0000 | 0.0000 | 8 | 5 | 1000 | True |
| UCI-1 | Australia | local | 0.0000 | 0.0000 | 0.0000 | 8 | 5 | 1000 | True |
| UCI-1 | Australia | policy | 0.0000 | 0.0000 | 0.0000 | 8 | 5 | 1000 | True |
| UCI-1 | Austria | behavioral | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Austria | hybrid | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Austria | local | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Austria | policy | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Belgium | behavioral | 0.0000 | 0.0000 | 0.0000 | 17 | 13 | 1000 | True |
| UCI-1 | Belgium | hybrid | 0.0000 | 0.0000 | 0.0000 | 17 | 13 | 1000 | True |
| UCI-1 | Belgium | local | 0.0000 | 0.0000 | 0.0000 | 17 | 13 | 1000 | True |
| UCI-1 | Belgium | policy | 0.0000 | 0.0000 | 0.0000 | 17 | 13 | 1000 | True |
| UCI-1 | Canada | behavioral | 0.0000 | 0.0000 | 0.0000 | 1 | 1 | 1000 | True |
| UCI-1 | Canada | hybrid | 0.0000 | 0.0000 | 0.0000 | 1 | 1 | 1000 | True |
| UCI-1 | Canada | local | 0.0000 | 0.0000 | 0.0000 | 1 | 1 | 1000 | True |
| UCI-1 | Canada | policy | 0.0000 | 0.0000 | 0.0000 | 1 | 1 | 1000 | True |
| UCI-1 | Channel Islands | behavioral | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Channel Islands | hybrid | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Channel Islands | local | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Channel Islands | policy | 0.0000 | 0.0000 | 0.0000 | 4 | 4 | 1000 | True |
| UCI-1 | Cyprus | behavioral | 0.0000 | 0.0000 | 0.0000 | 5 | 5 | 1000 | True |
| UCI-1 | Cyprus | hybrid | 0.0000 | 0.0000 | 0.0000 | 5 | 5 | 1000 | True |
| UCI-1 | Cyprus | local | 0.0000 | 0.0000 | 0.0000 | 5 | 5 | 1000 | True |
| UCI-1 | Cyprus | policy | 0.0000 | 0.0000 | 0.0000 | 5 | 5 | 1000 | True |
| UCI-1 | Denmark | behavioral | 0.0000 | 0.0000 | 0.0000 | 2 | 2 | 1000 | True |
| UCI-1 | Denmark | hybrid | 0.0000 | 0.0000 | 0.0000 | 2 | 2 | 1000 | True |
| UCI-1 | Denmark | local | 0.0000 | 0.0000 | 0.0000 | 2 | 2 | 1000 | True |
| UCI-1 | Denmark | policy | 0.0000 | 0.0000 | 0.0000 | 2 | 2 | 1000 | True |
| UCI-1 | EIRE | behavioral | 0.0000 | 0.0000 | 0.0000 | 34 | 8 | 1000 | True |
| UCI-1 | EIRE | hybrid | 0.0000 | 0.0000 | 0.0000 | 34 | 8 | 1000 | True |

Showing 30 of 326 rows; the full artifact is available in `results/`.

Personalized evaluation uses identified customers and a different decision task. It reports warm and cold cohorts, repeated purchases and novel-item targets separately; its scores must not be ranked alongside market assortment metrics.

| protocol | cohort | method | k | customer_recall | hit_rate | customers | orders | fallback_rate | fallback_slots | anonymous_order_share | mean_profile_size | dataset_id | origin_id | config_id | catalog_id | fit_cutoff | experiment_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | warm | global | 5 | 0.0309 | 0.3595 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 5 | 0.0324 | 0.3668 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 5 | 0.0496 | 0.4221 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 5 | 0.0305 | 0.3235 | 304 | 371 | 0.0000 | 0 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 5 | 0.0305 | 0.3235 | 304 | 371 | 1.0000 | 1520 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 5 | 0.0305 | 0.3235 | 304 | 371 | 1.0000 | 1520 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | global | 10 | 0.0478 | 0.4599 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 10 | 0.0512 | 0.4832 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 10 | 0.0797 | 0.5391 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 10 | 0.0388 | 0.4286 | 304 | 371 | 0.0000 | 0 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 10 | 0.0388 | 0.4286 | 304 | 371 | 1.0000 | 3040 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 10 | 0.0388 | 0.4286 | 304 | 371 | 1.0000 | 3040 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | global | 20 | 0.0739 | 0.5473 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | local | 20 | 0.0795 | 0.5737 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | warm | collaborative | 20 | 0.1276 | 0.6415 | 1136 | 1933 | 0.0000 | 0 | 0.0904 | 112.8090 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | global | 20 | 0.0566 | 0.5418 | 304 | 371 | 0.0000 | 0 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | local | 20 | 0.0566 | 0.5418 | 304 | 371 | 1.0000 | 6080 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| repeat | cold | collaborative | 20 | 0.0566 | 0.5418 | 304 | 371 | 1.0000 | 6080 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | global | 5 | 0.0101 | 0.1168 | 1055 | 1644 | 0.0000 | 0 | 0.0904 | 117.3735 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | local | 5 | 0.0117 | 0.1259 | 1055 | 1644 | 0.0000 | 0 | 0.0904 | 117.3735 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | warm | collaborative | 5 | 0.0257 | 0.1642 | 1055 | 1644 | 0.0000 | 0 | 0.0904 | 117.3735 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | global | 5 | 0.0305 | 0.3235 | 304 | 371 | 0.0000 | 0 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | local | 5 | 0.0305 | 0.3235 | 304 | 371 | 1.0000 | 1520 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |
| novel | cold | collaborative | 5 | 0.0305 | 0.3235 | 304 | 371 | 1.0000 | 1520 | 0.0904 | 0.0000 | uci | UCI-1 | a4bd2d23663bbbf1bfa0b07ce613a739c524cbfe0de1cf381ee6cfdf8fd68c54 | 5aab517ab4f60bc285717bbf810500cf58a3e5c52874fae58e766c78b9e823b0 | 2011-02-01 00:00:00 | primary |

Showing 24 of 108 rows; the full artifact is available in `results/`.

Robustness outputs include preconfigured alternative demand measures, high-volume and dominant-customer filters, 90-day catalogs, behavioral weighting, K=5/20, threshold sensitivity, and complete-order local-history restrictions at five sizes with seeds 42–51 where feasible. Completed configurations and any infeasible cells are shown in the artifact inventory below; unavailable cells carry reasons instead of invented values.

The volume audit reports affected orders, identified customers, quantities and recorded values using the same frozen thresholds as the executed experiments. High-volume flags remove whole orders; dominant-customer flags remove the historically identified customers and retain anonymous orders. Ties at the 99th percentile are retained.

| origin_id | experiment_id | threshold | historical_orders | removed_historical_orders | historical_identified_customers | affected_identified_customers | removed_target_orders |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UCI-1 | high_volume | 2215.1600 | 22374 | 224 | 4387 | 61 | 29 |
| UCI-1 | dominant_customer | 14116.8400 | 22374 | 2178 | 4387 | 44 | 210 |
| UCI-2 | high_volume | 2208.0000 | 27810 | 278 | 4908 | 70 | 30 |
| UCI-2 | dominant_customer | 15015.2900 | 27810 | 2808 | 4908 | 50 | 270 |
| UCI-3 | high_volume | 2229.0000 | 33944 | 339 | 5412 | 78 | 46 |
| UCI-3 | dominant_customer | 16393.4500 | 33944 | 3645 | 5412 | 55 | 420 |

| origin_id | experiment_id | historical_order_share | identified_customer_share | historical_quantity_share | historical_recorded_value_share | target_order_share |
| --- | --- | --- | --- | --- | --- | --- |
| UCI-1 | high_volume | 0.0100 | 0.0139 | 0.2355 | 0.1441 | 0.0114 |
| UCI-1 | dominant_customer | 0.0973 | 0.0100 | 0.3411 | 0.2464 | 0.0829 |
| UCI-2 | high_volume | 0.0100 | 0.0143 | 0.2246 | 0.1398 | 0.0101 |
| UCI-2 | dominant_customer | 0.1010 | 0.0102 | 0.3386 | 0.2520 | 0.0907 |
| UCI-3 | high_volume | 0.0100 | 0.0144 | 0.2123 | 0.1412 | 0.0097 |
| UCI-3 | dominant_customer | 0.1074 | 0.0102 | 0.3362 | 0.2652 | 0.0883 |

| experiment_id | method | value | country_count | order_count |
| --- | --- | --- | --- | --- |
| behavior_customer | behavioral | 0.4915 | 32 | 10262 |
| behavior_customer | global | 0.4791 | 32 | 10262 |
| behavior_customer | greedy_global | 0.5262 | 32 | 10262 |
| behavior_customer | greedy_local | 0.5102 | 32 | 10262 |
| behavior_customer | hybrid | 0.5037 | 32 | 10262 |
| behavior_customer | hybrid_adaptive | 0.4993 | 32 | 10262 |
| behavior_customer | hybrid_fixed | 0.5071 | 32 | 10262 |
| behavior_customer | local | 0.5097 | 32 | 10262 |
| behavior_customer | policy | 0.4871 | 32 | 10262 |
| behavior_customer | transfer | 0.4967 | 32 | 10262 |
| dominant_customer | behavioral | 0.4857 | 32 | 9362 |
| dominant_customer | global | 0.4708 | 32 | 9362 |
| dominant_customer | greedy_global | 0.5189 | 32 | 9362 |
| dominant_customer | greedy_local | 0.4952 | 32 | 9362 |
| dominant_customer | hybrid | 0.4924 | 32 | 9362 |
| dominant_customer | hybrid_adaptive | 0.4902 | 32 | 9362 |
| dominant_customer | hybrid_fixed | 0.4950 | 32 | 9362 |
| dominant_customer | local | 0.4910 | 32 | 9362 |
| dominant_customer | policy | 0.4784 | 32 | 9362 |
| dominant_customer | transfer | 0.4488 | 32 | 9362 |
| eligibility_100 | behavioral | 0.4854 | 32 | 10262 |
| eligibility_100 | global | 0.4791 | 32 | 10262 |
| eligibility_100 | greedy_global | 0.5262 | 32 | 10262 |
| eligibility_100 | greedy_local | 0.5051 | 32 | 10262 |
| eligibility_100 | hybrid | 0.4984 | 32 | 10262 |
| eligibility_100 | hybrid_adaptive | 0.4970 | 32 | 10262 |
| eligibility_100 | hybrid_fixed | 0.4997 | 32 | 10262 |
| eligibility_100 | local | 0.5014 | 32 | 10262 |
| eligibility_100 | policy | 0.4869 | 32 | 10262 |
| eligibility_100 | transfer | 0.4967 | 32 | 10262 |
| eligibility_1000 | behavioral | 0.4800 | 32 | 10262 |
| eligibility_1000 | global | 0.4791 | 32 | 10262 |
| eligibility_1000 | greedy_global | 0.5262 | 32 | 10262 |
| eligibility_1000 | greedy_local | 0.4799 | 32 | 10262 |
| eligibility_1000 | hybrid | 0.4791 | 32 | 10262 |
| eligibility_1000 | hybrid_adaptive | 0.4793 | 32 | 10262 |
| eligibility_1000 | hybrid_fixed | 0.4791 | 32 | 10262 |
| eligibility_1000 | local | 0.4793 | 32 | 10262 |
| eligibility_1000 | policy | 0.4780 | 32 | 10262 |
| eligibility_1000 | transfer | 0.4967 | 32 | 10262 |
| eligibility_200 | behavioral | 0.4802 | 32 | 10262 |
| eligibility_200 | global | 0.4791 | 32 | 10262 |
| eligibility_200 | greedy_global | 0.5262 | 32 | 10262 |
| eligibility_200 | greedy_local | 0.4946 | 32 | 10262 |
| eligibility_200 | hybrid | 0.4932 | 32 | 10262 |
| eligibility_200 | hybrid_adaptive | 0.4935 | 32 | 10262 |
| eligibility_200 | hybrid_fixed | 0.4917 | 32 | 10262 |
| eligibility_200 | local | 0.4927 | 32 | 10262 |
| eligibility_200 | policy | 0.4869 | 32 | 10262 |
| eligibility_200 | transfer | 0.4967 | 32 | 10262 |
| eligibility_25 | behavioral | 0.5002 | 32 | 10262 |
| eligibility_25 | global | 0.4791 | 32 | 10262 |
| eligibility_25 | greedy_global | 0.5262 | 32 | 10262 |
| eligibility_25 | greedy_local | 0.5481 | 32 | 10262 |
| eligibility_25 | hybrid | 0.5132 | 32 | 10262 |
| eligibility_25 | hybrid_adaptive | 0.5021 | 32 | 10262 |
| eligibility_25 | hybrid_fixed | 0.5360 | 32 | 10262 |
| eligibility_25 | local | 0.5325 | 32 | 10262 |
| eligibility_25 | policy | 0.4869 | 32 | 10262 |
| eligibility_25 | transfer | 0.4967 | 32 | 10262 |
| eligibility_500 | behavioral | 0.4800 | 32 | 10262 |
| eligibility_500 | global | 0.4791 | 32 | 10262 |
| eligibility_500 | greedy_global | 0.5262 | 32 | 10262 |
| eligibility_500 | greedy_local | 0.4835 | 32 | 10262 |
| eligibility_500 | hybrid | 0.4831 | 32 | 10262 |
| eligibility_500 | hybrid_adaptive | 0.4833 | 32 | 10262 |
| eligibility_500 | hybrid_fixed | 0.4827 | 32 | 10262 |
| eligibility_500 | local | 0.4830 | 32 | 10262 |
| eligibility_500 | policy | 0.4820 | 32 | 10262 |
| eligibility_500 | transfer | 0.4967 | 32 | 10262 |
| high_volume | behavioral | 0.4720 | 32 | 10157 |
| high_volume | global | 0.4645 | 32 | 10157 |
| high_volume | greedy_global | 0.5101 | 32 | 10157 |
| high_volume | greedy_local | 0.5065 | 32 | 10157 |
| high_volume | hybrid | 0.4841 | 32 | 10157 |
| high_volume | hybrid_adaptive | 0.4841 | 32 | 10157 |
| high_volume | hybrid_fixed | 0.4935 | 32 | 10157 |
| high_volume | local | 0.4971 | 32 | 10157 |
| high_volume | policy | 0.4723 | 32 | 10157 |
| high_volume | transfer | 0.5123 | 32 | 10157 |

Showing 80 of 130 rows; the full artifact is available in `results/`.

| n | method | mean_hit_rate | standard_deviation | defined_results | market_origins |
| --- | --- | --- | --- | --- | --- |
| 50 | behavioral | 0.4776 | 0.1598 | 280 | 11 |
| 50 | global | 0.4050 | 0.1682 | 280 | 11 |
| 50 | greedy_global | 0.4472 | 0.1498 | 280 | 11 |
| 50 | greedy_local | 0.4963 | 0.1611 | 280 | 11 |
| 50 | hybrid | 0.4776 | 0.1598 | 280 | 11 |
| 50 | hybrid_adaptive | 0.4501 | 0.1710 | 280 | 11 |
| 50 | hybrid_fixed | 0.5144 | 0.1662 | 280 | 11 |
| 50 | local | 0.4980 | 0.1714 | 280 | 11 |
| 50 | policy | 0.4408 | 0.1671 | 280 | 11 |
| 50 | transfer | 0.4965 | 0.1463 | 280 | 11 |
| 100 | behavioral | 0.4978 | 0.1188 | 170 | 7 |
| 100 | global | 0.3879 | 0.1135 | 170 | 7 |
| 100 | greedy_global | 0.4290 | 0.0999 | 170 | 7 |
| 100 | greedy_local | 0.5316 | 0.1332 | 170 | 7 |
| 100 | hybrid | 0.4978 | 0.1188 | 170 | 7 |
| 100 | hybrid_adaptive | 0.4849 | 0.1154 | 170 | 7 |
| 100 | hybrid_fixed | 0.5344 | 0.1266 | 170 | 7 |
| 100 | local | 0.5251 | 0.1176 | 170 | 7 |
| 100 | policy | 0.4517 | 0.1128 | 170 | 7 |
| 100 | transfer | 0.5106 | 0.1169 | 170 | 7 |
| 200 | behavioral | 0.4428 | 0.0877 | 120 | 4 |
| 200 | global | 0.3842 | 0.1016 | 120 | 4 |
| 200 | greedy_global | 0.4435 | 0.0756 | 120 | 4 |
| 200 | greedy_local | 0.5424 | 0.1009 | 120 | 4 |
| 200 | hybrid | 0.5156 | 0.0934 | 120 | 4 |
| 200 | hybrid_adaptive | 0.5072 | 0.0917 | 120 | 4 |
| 200 | hybrid_fixed | 0.5233 | 0.1029 | 120 | 4 |
| 200 | local | 0.5307 | 0.1012 | 120 | 4 |
| 200 | policy | 0.4783 | 0.0913 | 120 | 4 |
| 200 | transfer | 0.4824 | 0.0964 | 120 | 4 |
| 500 | behavioral | 0.4104 | 0.0599 | 40 | 2 |
| 500 | global | 0.3199 | 0.0607 | 40 | 2 |
| 500 | greedy_global | 0.3870 | 0.0403 | 40 | 2 |
| 500 | greedy_local | 0.4650 | 0.0632 | 40 | 2 |
| 500 | hybrid | 0.4357 | 0.0709 | 40 | 2 |
| 500 | hybrid_adaptive | 0.4372 | 0.0690 | 40 | 2 |
| 500 | hybrid_fixed | 0.4291 | 0.0705 | 40 | 2 |
| 500 | local | 0.4520 | 0.0788 | 40 | 2 |
| 500 | policy | 0.4479 | 0.0697 | 40 | 2 |
| 500 | transfer | 0.3811 | 0.0502 | 40 | 2 |
| 1000 | behavioral | 0.4202 | 0.0489 | 30 | 1 |
| 1000 | global | 0.3744 | 0.0486 | 30 | 1 |
| 1000 | greedy_global | 0.4025 | 0.0434 | 30 | 1 |
| 1000 | greedy_local | 0.4397 | 0.0376 | 30 | 1 |
| 1000 | hybrid | 0.4111 | 0.0515 | 30 | 1 |
| 1000 | hybrid_adaptive | 0.4114 | 0.0516 | 30 | 1 |
| 1000 | hybrid_fixed | 0.4118 | 0.0546 | 30 | 1 |
| 1000 | local | 0.4233 | 0.0563 | 30 | 1 |
| 1000 | policy | 0.4193 | 0.0542 | 30 | 1 |
| 1000 | transfer | 0.3546 | 0.0247 | 30 | 1 |

![Paired localization gains versus retained local history](figures/history_gain.png)

The local-history table summarizes defined complete-order experiment results across feasible market-origin-size-seed cells. Between-market variation and within-cell seed variation are distinct sources of variability; this aggregate standard deviation must not be interpreted as a confidence interval for one market. Infeasible cells remain explicit in the full artifact.

Historical conditions associated with local gains:

![Historical conditions and local gain](figures/localization_conditions.png)

| historical_feature | spearman_with_local_gain | country_origin_pairs |
| --- | --- | --- |
| historical_orders | 0.5452 | 81 |
| identified_order_share | -0.2110 | 81 |
| repeat_order_share | 0.4836 | 79 |
| product_concentration_hhi | -0.2582 | 81 |
| local_global_overlap | 0.1897 | 81 |
| top10_stability | 0.3793 | 78 |
| reference_similarity | 0.3196 | 81 |
| max_neighbor_similarity | 0.4541 | 81 |

These features use pre-cutoff histories. Rank correlations are exploratory descriptions of dependent market-period observations, not a fitted general law or a causal effect. They do not enter the strategy selector.

Supporting research questions and hypotheses:

| question | observed_evidence | interpretation |
| --- | --- | --- |
| RQ1 / H1: observed demand differs | 6,216 market-product pairs with at least five local orders have local lift above one. | Descriptive variation within this retailer; no cultural or causal inference. |
| RQ2 / H2: dominant-market representation | Largest observed market: United Kingdom, 91.57% of orders. | Global penetration is order-weighted, so the largest observed market has the greatest weight; ranking overlap supplies additional evidence. |
| RQ3 / H3: localization benefit | 21 positive and 4 negative differences among 28 A–C common-cohort country-origin pairs. | Assess per-origin counts and uncertainty rather than interpreting every positive point estimate as robust. |
| RQ4 / H4: hybrid stability with limited history | Hybrid has lower seed standard deviation in 42 of 64 defined market-origin-size cells; equal variability is retained as a separate outcome. | Complete-order information restrictions are simulated; they do not establish an optimal business history size. |
| RQ5 / H5: behavioral value beyond geography | Behavioral minus selected hybrid is positive in 1, negative in 6 of 9 A–D direct country-origin pairs. | Coverage blending and cluster stability constrain interpretation; hybrid fallback is not independent behavioral success. |
| RQ6 / H6: collective product relationships | 72,943 of 101,173 historically selected rule/market/origin evaluations retain future lift above one; repeated rules across markets are dependent. | The historical and future rule tables show support and geographic scope; reproduction does not establish promotional uplift. |
| RQ7 / H7: strategy conditions and stability | Validation-selected strategy frequencies: {'global': 121, 'hybrid': 2, 'local': 2}. | Origin ranges, paired gains and pre-cutoff feature associations explain observed conditions; the rule remains validation-only. |

## 10. Market-adaptive strategy selection

Automatic selection requires historical method eligibility, at least 50 validation orders, and at least 20 orders in each validation month. A non-global method must improve pooled validation hit rate by at least one percentage point and remain nonnegative in both months. Among qualifying methods within one point of the best, the policy selects the simplest in the order local, hybrid, behavioral; otherwise it retains global. Global remains the initial reference and fallback. Test outcomes never select the strategy.

| selected_method | country_origin_count |
| --- | --- |
| global | 121 |
| hybrid | 2 |
| local | 2 |

The predefined alternative decision thresholds were evaluated without choosing a new deployed threshold from final results:

| experiment_id | value | country_count | order_count |
| --- | --- | --- | --- |
| threshold_0 | 0.4870 | 32 | 10262 |
| threshold_0.005 | 0.4870 | 32 | 10262 |
| threshold_0.02 | 0.4869 | 32 | 10262 |
| threshold_0.05 | 0.4869 | 32 | 10262 |

| country | origin_id | selected_method | actual_method | validation_orders | month1_orders | month2_orders | hybrid_config | reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Australia | UCI-1 | global | global | 12 | 3 | 9 | adaptive_1000 | Insufficient validation evidence |
| Austria | UCI-1 | global | global | 1 | 1 | 0 | adaptive_1000 | Insufficient validation evidence |
| Bahrain | UCI-1 | global | global | 1 | 1 | 0 | adaptive_1000 | Insufficient validation evidence |
| Belgium | UCI-1 | global | global | 8 | 5 | 3 | adaptive_1000 | Insufficient validation evidence |
| Bermuda | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Brazil | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Canada | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Channel Islands | UCI-1 | global | global | 2 | 1 | 1 | adaptive_1000 | Insufficient validation evidence |
| Cyprus | UCI-1 | global | global | 2 | 1 | 1 | adaptive_1000 | Insufficient validation evidence |
| Denmark | UCI-1 | global | global | 1 | 1 | 0 | adaptive_1000 | Insufficient validation evidence |
| EIRE | UCI-1 | global | global | 24 | 17 | 7 | adaptive_1000 | Insufficient validation evidence |
| Finland | UCI-1 | global | global | 3 | 1 | 2 | adaptive_1000 | Insufficient validation evidence |
| France | UCI-1 | global | global | 48 | 20 | 28 | adaptive_1000 | Insufficient validation evidence |
| Germany | UCI-1 | hybrid | hybrid | 60 | 29 | 31 | adaptive_1000 | Supported validation improvement with nonnegative gains in both months; simplicity rule applied |
| Greece | UCI-1 | global | global | 1 | 0 | 1 | adaptive_1000 | Insufficient validation evidence |
| Hong Kong | UCI-1 | global | global | 1 | 0 | 1 | adaptive_1000 | Insufficient validation evidence |
| Iceland | UCI-1 | global | global | 2 | 1 | 1 | adaptive_1000 | Insufficient validation evidence |
| Israel | UCI-1 | global | global | 1 | 0 | 1 | adaptive_1000 | Insufficient validation evidence |
| Italy | UCI-1 | global | global | 5 | 2 | 3 | adaptive_1000 | Insufficient validation evidence |
| Japan | UCI-1 | global | global | 3 | 3 | 0 | adaptive_1000 | Insufficient validation evidence |
| Korea | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Lebanon | UCI-1 | global | global | 1 | 0 | 1 | adaptive_1000 | Insufficient validation evidence |
| Lithuania | UCI-1 | global | global | 4 | 4 | 0 | adaptive_1000 | Insufficient validation evidence |
| Malta | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Netherlands | UCI-1 | global | global | 8 | 3 | 5 | adaptive_1000 | Insufficient validation evidence |
| Nigeria | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |
| Norway | UCI-1 | global | global | 2 | 2 | 0 | adaptive_1000 | Insufficient validation evidence |
| Poland | UCI-1 | global | global | 2 | 1 | 1 | adaptive_1000 | Insufficient validation evidence |
| Portugal | UCI-1 | global | global | 10 | 6 | 4 | adaptive_1000 | Insufficient validation evidence |
| RSA | UCI-1 | global | global | 0 | 0 | 0 | adaptive_1000 | Insufficient validation evidence |

Showing 30 of 125 rows; the full artifact is available in `results/`.

The threshold is a predeclared operational assumption, not measured financial break-even. Bootstrap intervals and market characteristics explain decisions; they do not retrospectively change them.

## 11. Interactive BI application

Seven Streamlit modules connect executive overview, market intelligence, assortment planning, collective purchasing intelligence, product relationships, strategy evaluation and data quality. The planner shows pre-cutoff evidence only and exports its actual ranked table. The evaluation view labels held-out outcomes as retrospective. K=5, 10 and 20 have evaluated outcomes; other supported budgets 1–50 carry a clear unevaluated label. Hash-verified artifacts prevent incompatible source/configuration/origin joins, and missing results remain unavailable rather than zero.

## 12. Business implications

The manager should use localization only when validation evidence supports it, inspect overlap with the global top products, and consider the amount and concentration of local history. A retained global decision can indicate limited evidence or insufficient stable improvement; it does not prove that a market has no distinct preferences. Greedy rankings answer a separate slot-coverage question. Product rules support complementary discovery with explicit counts, while personalized CF addresses individual discovery. None measures promotional lift.

## 13. Limitations and future improvements

UCI represents one historical UK retailer, with unequal market coverage, bulk purchases, incomplete identifiers and unobserved availability/exposure. It does not establish contemporary international consumer demand. Country differences may reflect acquisition, distribution, catalog access or merchandising. Purchases cannot distinguish latent demand from prior placement. Community clusters and simulated history reductions are analytical constructs. Three origins, dependent repeat orders and anonymous-order clusters limit generalization. TheLook is synthetic and remains separate. A positive hit-rate difference is observed representation, not a causal sales, revenue, profit, cultural or interpersonal-influence effect.

Professor confirmation, team approval, individual academic review, observer access and actual submission deadlines have not been represented as completed. The local handoff documents the required review. A reproducible video-recording workflow and demonstration script are supplied; an actual recording is listed separately according to the evidence available.

## 14. Conclusion

Source snapshot: `4a26e5a2ce3a680aaaabb292ad5f81313e69a43a938b3cc47ca51306191beafa`

The primary A–C comparison supports localization in some sufficiently observed markets. Across the 11 markets represented in that common cohort, pooled country-macro Order Hit Rate@10 is 42.16% for global popularity, 52.28% for local popularity and 49.99% for the selected hybrid. The corresponding order-weighted local gain is smaller: 42.96% versus 41.37%, or 1.59 percentage points. The difference between these summaries reflects unequal market sizes; it should not be presented as a single universal localization effect.

The conservative validation policy chooses global popularity in 121 of 125 historical market-origin decisions, hybrid in two and local in two. On the operational test cohort its order-weighted hit rate is 41.97%, compared with 41.43% for global popularity: a gain of 0.54 percentage points. The paired customer-cluster bootstrap gives a 95% interval of approximately 0.30–0.82 percentage points for that difference. This is a modest improvement in observed basket representation, without measured promotional or financial uplift.

Behavioral modeling adds little support to the primary localization decision. Selected models have silhouettes around 0.049–0.051 and mean cross-seed adjusted Rand indices around 0.42–0.60. These values indicate weak separation and sensitivity to initialization. In the three-market A–D common cohort, behavioral country-macro hit rate is 39.92%, below the selected hybrid's 53.78%. A positive training silhouette establishes feasibility under the predefined rule; it does not establish stable natural customer communities.

The separate coverage-objective experiment is useful. Global greedy selection reaches 44.42% order-weighted hit rate, compared with global popularity's 41.43%; local greedy reaches 44.99%, compared with local popularity's 42.99%. Accounting for overlapping baskets helps allocate limited featured slots in these observations. Cross-market transfer reaches 36.57% order-weighted hit rate and does not provide an automatic improvement over the global baseline. These findings retain the separate purposes of localization, greedy coverage and collective transfer.

France and EIRE illustrate different evidence conditions at UCI-3. France has 72 validation orders, with 27 and 45 in the two months, and its supported stable improvement selects local popularity. EIRE has 55 pooled validation orders but only 18 in its first month, below the predefined monthly minimum of 20. Its global decision reflects inadequate validation support, rather than empirical proof that localization cannot help.

Micro summary tables list the historically observed market universe, including markets with no future orders; country-macro summaries count markets with defined metrics. There are 43 historically observed markets across the operational origins and 32 with defined pooled test metrics. Zero-order windows remain undefined and contribute no orders to either numerator or denominator. All directly compared strategies retain the same targets and denominators within their stated cohort.

The completed chronological tables show that localization benefits must be assessed by market and historical period rather than assumed. In this run, local rankings improve over global in 21 of 81 operational country-origin pairs and underperform in 4; validation selected the strategy frequencies above. The practical contribution is a reproducible decision framework linking collective purchases, explicit evidence requirements, independent method tasks and an interpretable merchandising workflow. The accompanying common-cohort, uncertainty and sensitivity tables define the limits of that conclusion.

## 15. References

1. Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. CC BY 4.0.
2. Google Cloud. TheLook eCommerce, BigQuery public dataset. https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce.
3. Sarwar, B., Karypis, G., Konstan, J., and Riedl, J. (2001). Item-based collaborative filtering recommendation algorithms. WWW '01, 285–295. https://doi.org/10.1145/371920.372071.
4. scikit-learn contributors. KMeans, TruncatedSVD, silhouette_score and adjusted_rand_score API documentation. https://scikit-learn.org/1.6/modules/clustering.html and https://scikit-learn.org/1.6/modules/decomposition.html#truncated-singular-value-decomposition-and-latent-semantic-analysis.
5. Efron, B. (1979). Bootstrap methods: Another look at the jackknife. The Annals of Statistics, 7(1), 1–26. https://doi.org/10.1214/aos/1176344552. This project uses a customer-clustered paired adaptation.

## Appendix: artifact inventory

| artifact | rows |
| --- | --- |
| evaluation | 47880 |
| market_profiles | 43 |
| monthly | 562 |
| selection | 250 |
| community_diagnostics | 9 |
| community_composition | 1512 |
| community_products | 720 |
| uncertainty | 326 |
| personalized_evaluation | 108 |
| association_evaluation | 48 |
| association_future | 247485 |
| threshold_sensitivity | 6000 |
| robustness | 208812 |
| history_availability | 113130 |
| history_gains | 76800 |
| history_gain_summary | 7680 |
| market_history | 126 |
| ranking_diagnostics | 7500 |
| product_demand | 28117 |
| volume_sensitivity | 6 |

Source snapshot SHA-256: `4a26e5a2ce3a680aaaabb292ad5f81313e69a43a938b3cc47ca51306191beafa`. Resolved configuration, run receipts, protocol freeze and software versions accompany the analytical outputs.
