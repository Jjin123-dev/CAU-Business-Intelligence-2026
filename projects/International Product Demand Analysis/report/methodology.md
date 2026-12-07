# Methodological decisions

`PROJECT.md` remains unchanged. The executable configuration and frozen protocol define the experiment. These choices resolve implementation details without selecting rules from final test outcomes.

| Decision | Rationale and consequence |
| --- | --- |
| Distinct order/product interactions | Binary popularity and hit rate describe baskets. Repeated valid lines contribute quantity/value once per recorded occurrence. |
| Anonymous purchases retained | Missing customer IDs restrict customer models, but do not invalidate otherwise valid purchases. |
| Stable complete-order key | Invoice-country-customer conflicts and source timestamps are audited; one canonical timestamp keeps the complete key in a single partition without imputing identity. |
| Administrative code exclusion | An explicit exclusion list separates known postage, discount, fee, test and adjustment codes from merchandise. Unusual DCGS, PADS and SP codes are inspected rather than removed by a blanket numeric-code pattern; the quality report records decisions and affected counts. |
| Historical catalog/transforms | Descriptions, eligibility, profiles, communities and activity filters use input before the explicit exclusive cutoff. |
| Unseen primary targets retained | Removing purchases outside the catalog would inflate the assortment's measured future representation. |
| Shared hybrid selection | Adequately supported validation markets contribute equally. Predefined ties favor adaptive stronger global shrinkage. |
| Community feasibility versus performance | Silhouette, group support and seed stability are separate checks. Labeled fallbacks are not evidence of behavioral success. |
| Independent prediction tasks | Personalized discovery and hidden basket targets have different contexts from fixed featured-market slots. |
| Paired customer bootstrap | Identified repeat customers may contribute dependent orders across markets/periods. Unobservable anonymous dependence is disclosed. |
| Frozen origin eligibility | Refit counts can update with permitted history, while test activity cannot create eligibility or change the selected strategy. |
| Complete-order history restrictions | Omitted local orders are removed from global statistics, communities and catalogs as well as local methods. These are simulated information constraints, not causal interventions. |

The one-percentage-point policy threshold and data-support requirements are operational assumptions, not measured financial break-even costs. Market associations are exploratory. Only completed configurations are interpreted; unavailable cells retain explicit reasons.
