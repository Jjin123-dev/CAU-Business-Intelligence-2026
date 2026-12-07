# TheLook synthetic eCommerce: dataset findings

This study evaluates fixed featured products on later baskets. It does not estimate incremental sales. TheLook is synthetic, not independent real-commerce replication.

The canonical population has 63,841 item lines, 43,884 orders, 36,955 identified customers and 25,732 products. Preprocessing and the exact source are recorded in the dataset quality/provenance files.

## Main outcomes

All operational strategies share target baskets and candidates. Percentages below pool each market across periods before equal-market weighting. Local and collective methods retain disclosed fallbacks.

| Strategy | Equal-market % | Order-weighted % |
| --- | --- | --- |
| Global popularity | 0.028 | 0.045 |
| Global without UK history | 0.028 | 0.045 |
| Local (with fallback) | 0.077 | 0.054 |
| Selected hybrid | 0.013 | 0.036 |
| Original policy | 0.028 | 0.045 |
| Evidence-aware policy | 0.028 | 0.045 |
| Shrunk mean sensitivity | 0.028 | 0.045 |
| Customer communities | 0.009 | 0.027 |
| Cosine transfer | 0.022 | 0.036 |
| Continuous product similarity | 0.069 | 0.063 |
| Category similarity | 0.089 | 0.089 |
| Global greedy coverage | 0.028 | 0.045 |
| Local greedy coverage | 0.065 | 0.080 |
| Hindsight bound (unattainable) | 0.103 | 0.089 |

The evidence-aware policy's order-weighted difference from global is +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00). Global greedy coverage differs by +0.00 percentage points (pointwise 95% paired interval +0.00 to +0.00); continuous product transfer differs by +0.02 percentage points (pointwise 95% paired interval -0.04 to +0.08). Read these alongside simultaneous exploratory bounds and period-specific results in the technical appendix.

## Decision interpretation

Local popularity can represent minority-market demand that a volume-weighted global list misses, but its reliability depends on available history. The original policy demands pooled and monthly validation support; the revised policy instead shrinks a paired local advantage and penalizes its uncertainty. A changed policy frequency alone does not establish better decisions. The hindsight bound uses future outcomes and cannot be deployed.

Greedy selection addresses overlap among featured products rather than localization itself. A larger historical marginal gain does not guarantee later improvement. Related-market methods use collective purchasing distributions; customer communities are separate descriptive fits and weak separation does not establish natural segments.

## Limits

Gross fully delivered baskets at max(order creation, item creation, all delivery timestamps); includes subsequent returns. Final status and future returns do not filter purchases.

These outcomes are observational basket representation, not profit, conversion, culture or influence. See the [combined report](../report.md) for TheLook, or `report/report.md` from the project root for UCI, and `technical_appendix.md` for complete comparison tables.
