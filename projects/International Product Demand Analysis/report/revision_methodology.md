# Revised analysis protocol

The revision was motivated by the earlier UCI results. Revised UCI comparisons are therefore a transparent reanalysis, not untouched confirmatory evidence. The supplied synthetic TheLook archive is evaluated independently, with no customer, product or monetary pooling across retailers.

## Outcomes and time availability

The merchandising scenario has 5, 10 or 20 featured slots. The primary outcome is held-out order hit rate: whether at least one featured item occurs in a basket. Recall, quantity/value coverage and assortment product coverage are complementary outcomes. Popularity ranks individual items; greedy selection maximizes historical union-of-basket coverage. Neither estimates incremental sales or inventory feasibility.

UCI retains the existing positive-purchase definition and chronological dates. Exact duplicate rows are removed primarily because the two worksheets overlap; within-sheet repetition is ambiguous. An alternative retains every valid row. Both variants preserve binary order-product sets, so binary popularity and pair-rule statistics should be invariant. Quantity/value sensitivities are rerun because their weights can change.

TheLook uses fully delivered gross baskets, including baskets later returned. The canonical time is the maximum order creation, item creation and delivery time across the entire order. This handles observed item times after order creation or delivery conservatively. Final status and future returns do not select historical purchases. Cancellation, processing and shipment-only records without complete delivery evidence do not become delivered baskets. This measures gross delivered demand, not net completed revenue or demand at order placement. Recorded country and category are static snapshot labels; historical address/category changes cannot be reconstructed. Personal attributes, inventory and browsing events are excluded from features.

Three TheLook origins use the latest complete 24 calendar months and the same 12-month initial training / two-month validation / two-month test pattern with four-month spacing. The incomplete final month is excluded. Exact dates and fingerprints are frozen before revised tests.

## Strategy comparisons

All operational comparisons include every target market, including newly observed markets. Historical support groups are fixed from training before validation: zero, fewer than 50, 50–199, 200–999 and at least 1,000 orders. Missing outcomes remain undefined. Direct applicability is reported separately from the common-denominator fallback comparison.

Always-global, always-local with explicit fallback, always-hybrid, the original monthly-stability policy, a support-aware policy and a posterior-mean sensitivity are compared. The latter two use paired validation hit differences and a zero-gain prior with 50 effective customer clusters. The principal revised policy subtracts one cluster-robust standard error and requires a 0.5 percentage-point gain; its sensitivity omits that penalty. At least ten validation clusters and historical method eligibility are required. Local wins a simplicity tie within the same practical margin. These numerical assumptions are fixed before revised test execution, rather than tuned to test results. Selection is per market; no UK-weighted objective chooses an international policy.

The hindsight oracle chooses the best global/local/hybrid strategy separately for each test market, origin and K. It is an unattainable diagnostic upper bound, not a deployable policy. Regret compares decisions against that bound on the same targets.

Continuous similarity uses normalized square-root product purchasing distributions (Hellinger affinity), three supported donors, donor reliability n/(n+50), and local/transfer shrinkage n/(n+200). Each donor contributes normalized demand rather than raw market volume. Category-level similarity is evaluated only where verified category labels exist; UCI has no such labels and uses an explicit global fallback. Existing cosine transfer and customer communities remain comparison methods. No demographic or geographic similarity is inferred for a wholly unseen market. Fully hidden-country sensitivity removes its orders and exclusive catalog items before constructing the global fallback.

## Aggregation, uncertainty and robustness

Report original order-weighted micro and equal-market macro outcomes, UK-only, non-UK and historical-support groups. Macro pools a market's origins before equal weighting. A separate global baseline excludes UK history while preserving the comparison catalog and test targets. Test orders are never balanced or resampled to manufacture equal demand.

Paired customer-cluster bootstrap uses 1,000 seed-42 replicates; identified customers remain the same cluster across origins, anonymous orders are singletons. Pointwise intervals describe dataset-specific uncertainty. Numerous method/market comparisons are exploratory: effect sizes, consistency across periods and practical margins take priority over isolated favorable intervals. Greedy and similarity methods receive the same operational outcomes and paired intervals as popularity. Computational cost is measured on fitted historical models, with explicit memoization notes.

All configured history sample sizes and seeds, recency catalogs, alternative demand measures, dominant-order/customer removal, identified-only analyses and eligibility thresholds remain in scope. Infeasible cells retain reasons. New checkpoint identities include effective code, resolved settings, preprocessing/source fingerprints, dates and upstream validation hashes. Atomic writes prevent partially written checkpoints. Model-fit caching is scoped to model dependencies; dashboard/report edits do not invalidate analytical fits.

The Kaggle archive is synthetic, with no reliable extraction/version date in its files. Its source URL, original archive fingerprint, every CSV fingerprint and actual schema/relationship audit are retained. It is not described as the latest BigQuery snapshot or independent real-commerce replication.


## Reporting correction after outcome inspection

The original macro bootstrap omitted a sparse market from an individual replicate when its resampled customer weight was zero. This changes the market universe and is incorrect for a fixed equal-market estimand. The corrected calculation marks such replicates undefined and withholds bounds when fewer than 95% of replicates are valid or market-level cluster support is inadequate. The protocols preserve this correction separately from the original freeze. Predictions, policy settings and point estimates are unchanged; corrected interval availability is regenerated from the saved paired records.

Bootstrap intervals condition on fitted rankings and resample held-out customer clusters; they do not include retraining or model-selection uncertainty. The one-standard-error validation penalty is an operational risk preference, not a calibrated 95% hypothesis test. Repeated exploratory comparisons and static snapshot attributes further limit interpretation.

Operational complement evaluation includes all target markets. Local rules can fall back to global rules and popularity; local popularity requires the same minimum historical support as the market-assortment method. The directly eligible association comparison remains separately labeled. Exact top-five rule predictions are preserved by the compact published prefixes, including the genuine empty-rule case in TheLook.
