"""Generate research materials from completed, verified aggregate artifacts.

Run only after building the artifact manifest. No fixture or missing primary
evaluation can produce a report. Notebook outputs are executed, not fabricated.
"""
from __future__ import annotations

import argparse
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from src.artifacts import load_manifest, read_table
from src.common import ROOT, checksum, json_write, now
from src.evaluation.metrics import aggregate_evaluation


def markdown_table(df: pd.DataFrame, max_rows=40) -> str:
    if df.empty:
        return 'No eligible observations are available for this table.'
    shown = df.head(max_rows).copy()
    def cell(value):
        if isinstance(value, (float, np.floating)):
            return 'undefined' if not np.isfinite(value) else f'{value:.4f}'
        return str(value).replace('|', '/').replace('\n', ' ')
    lines = ['| ' + ' | '.join(map(str, shown.columns)) + ' |',
             '| ' + ' | '.join(['---'] * len(shown.columns)) + ' |']
    lines += ['| ' + ' | '.join(cell(x) for x in row) + ' |' for row in shown.itertuples(index=False, name=None)]
    if len(df) > max_rows:
        lines.append(f'\nShowing {max_rows:,} of {len(df):,} rows; the full artifact is available in `results/`.')
    return '\n'.join(lines)


def safe_read(directory, name, manifest=None):
    if not (directory / f'{name}.parquet').exists():
        return pd.DataFrame()
    return read_table(directory, name, manifest)


def json_read(directory, name):
    path = directory / f'{name}.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def verified_video(dataset='uci'):
    folder=ROOT/'report' if dataset=='uci' else ROOT/'report'/dataset
    receipt=json_read(folder,'video_receipt')
    path=folder/'demo_walkthrough.mp4'
    return bool(path.exists() and receipt.get('dataset_id')==dataset and receipt.get('sha256')==checksum(path))


def primary_rows(evaluation):
    return evaluation[(evaluation.experiment_id == 'primary') &
                      (evaluation.partition == 'test') & (evaluation.k == 10) &
                      (evaluation.metric == 'hit_rate')].copy()


def primary_summary(evaluation):
    source = evaluation[(evaluation.experiment_id == 'primary') &
                        (evaluation.partition == 'test') & (evaluation.k == 10) &
                        (evaluation.metric == 'hit_rate') &
                        (evaluation.cohort_id.isin(['operational','AC','AD']))]
    return aggregate_evaluation(source)


def result_insights(evaluation, profiles, diagnostics, selection):
    if 'experiment_id' in selection:
        selection = selection[selection.experiment_id == 'primary']
    primary = primary_rows(evaluation)
    operational = primary[primary.cohort_id == 'operational']
    pivot = operational.pivot_table(index=['country', 'origin_id'], columns='method', values='value')
    global_rate = np.nan
    if 'global' in pivot:
        global_rate = float(pivot['global'].mean())
    local = pivot['local']-pivot['global'] if {'local', 'global'} <= set(pivot.columns) else pd.Series(dtype=float)
    details = {
        'country_origin_pairs': len(pivot), 'observed_markets': int(profiles.country.nunique()) if len(profiles) else 0,
        'origin_count': int(primary.origin_id.nunique()), 'global_country_origin_mean': global_rate,
        'positive_local_pairs': int((local > 1e-12).sum()), 'negative_local_pairs': int((local < -1e-12).sum()),
        'defined_local_pairs': int(local.notna().sum()),
        'policy_frequencies': selection.selected_method.value_counts().to_dict() if len(selection) else {},
    }
    if len(local.dropna()):
        details['largest_local_gain'] = {'country': str(local.idxmax()[0]), 'origin_id': str(local.idxmax()[1]),
                                       'gain_pp': float(local.max()*100)}
        details['smallest_local_gain'] = {'country': str(local.idxmin()[0]), 'origin_id': str(local.idxmin()[1]),
                                        'gain_pp': float(local.min()*100)}
    if len(diagnostics) and 'selected' in diagnostics:
        selected = diagnostics[diagnostics.selected.fillna(False).astype(bool)]
        details['community_selected_fits'] = len(selected)
        if len(selected):
            details['community_silhouette_min'] = float(selected.silhouette.min())
            details['community_silhouette_max'] = float(selected.silhouette.max())
            if 'stability_ari_mean' in selected:
                details['community_mean_ari_min'] = float(selected.stability_ari_mean.min())
    return details


def figure_primary(evaluation, output):
    agg = primary_summary(evaluation)
    plot = agg[(agg.aggregation == 'pooled_country_macro') & (agg.cohort_id == 'operational')]
    order = ['global', 'local', 'hybrid', 'behavioral', 'policy']
    plot = plot.set_index('method').reindex([x for x in order if x in set(plot.method)]).dropna(subset=['value'])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(plot.index[::-1], 100*plot.value[::-1], color='#217C90')
    ax.set_xlabel('Pooled country-macro Order Hit Rate@10 (%)')
    ax.set_title('Historical assortment representation: operational cohort')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(output / 'primary_comparison.png', dpi=160)
    plt.close(fig)


def figure_country(evaluation, output):
    primary = primary_rows(evaluation)
    rows = primary[primary.cohort_id == 'AC']
    if rows.empty:
        rows = primary[primary.cohort_id == 'operational']
    pooled = rows.groupby(['country', 'method'])[['numerator', 'denominator']].sum()
    pooled['value'] = pooled.numerator / pooled.denominator.replace(0, np.nan)
    p = pooled.value.unstack('method')
    if not {'global', 'local'} <= set(p.columns):
        return
    gain = ((p.local-p['global'])*100).dropna().sort_values()
    fig, ax = plt.subplots(figsize=(10, max(5, len(gain)*.25)))
    ax.barh(gain.index, gain, color=np.where(gain >= 0, '#217C90', '#C2674D'))
    ax.axvline(0, color='#334155', linewidth=.7)
    ax.set_xlabel('Local minus global hit rate (percentage points)')
    ax.set_title('Localization differs across observed markets')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(output / 'localization_by_market.png', dpi=160)
    plt.close(fig)


def figure_descriptive(monthly, profiles, output):
    if len(monthly):
        series = monthly.groupby('month').orders.sum()
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(pd.to_datetime(series.index), series, marker='o', color='#217C90')
        ax.set_ylabel('Valid positive purchase orders')
        ax.set_title('Observed purchasing over time; final month is incomplete')
        fig.autofmt_xdate()
        fig.tight_layout()
        fig.savefig(output / 'monthly_orders.png', dpi=160)
        plt.close(fig)
    if len(profiles):
        p = profiles.nlargest(10, 'orders').sort_values('orders')
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.barh(p.country, p.orders, color='#217C90')
        ax.set_xlabel('Observed valid positive purchase orders')
        ax.set_title('Retailer coverage is uneven across markets')
        fig.tight_layout()
        fig.savefig(output / 'market_distribution.png', dpi=160)
        plt.close(fig)


def localization_conditions(tables):
    historical = tables['market_history']
    gains = tables['ranking_diagnostics']
    if historical.empty or gains.empty:
        return pd.DataFrame(), pd.DataFrame()
    historical = historical[historical.experiment_id == 'primary']
    gains = gains[(gains.experiment_id == 'primary') & (gains.method == 'local') & (gains.k == 10)]
    joined = historical.merge(gains[['origin_id', 'country', 'absolute_improvement_pp']],
                              on=['origin_id', 'country'], validate='one_to_one')
    features = ['historical_orders', 'identified_order_share', 'repeat_order_share',
                'product_concentration_hhi', 'local_global_overlap', 'top10_stability',
                'reference_similarity', 'max_neighbor_similarity']
    correlations = []
    for feature in features:
        if feature in joined:
            pair = joined[[feature, 'absolute_improvement_pp']].dropna()
            value = (pair[feature].corr(pair.absolute_improvement_pp, method='spearman')
                     if len(pair) > 2 and pair[feature].nunique() > 1 else np.nan)
            correlations.append({'historical_feature':feature,'spearman_with_local_gain':value,
                                 'country_origin_pairs':len(pair)})
    return joined, pd.DataFrame(correlations)


def figure_conditions(joined, output):
    if joined.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 5))
    points = ax.scatter(joined.historical_orders, joined.absolute_improvement_pp,
                        c=joined.identified_order_share, cmap='viridis', edgecolors='white', linewidths=.5)
    ax.set_xscale('log')
    ax.axhline(0, color='#334155', linewidth=.7)
    ax.set_xlabel('Historical market orders (log scale; pre-cutoff)')
    ax.set_ylabel('Local minus global hit rate (percentage points)')
    ax.set_title('Exploratory conditions associated with localization benefit')
    fig.colorbar(points, ax=ax, label='Identified historical order share')
    fig.tight_layout()
    fig.savefig(output / 'localization_conditions.png', dpi=160)
    plt.close(fig)


def uncertainty_columns(df):
    columns = ['origin_id', 'country', 'method', 'point_difference', 'difference', 'lower', 'upper',
               'ci_lower', 'ci_upper', 'n_orders', 'orders', 'clusters', 'valid_replicates', 'low_support']
    return df[[c for c in columns if c in df]] if len(df) else df


def research_answers(tables, insights):
    primary = primary_rows(tables['evaluation'])
    direct = primary[primary.cohort_id == 'AC'].pivot_table(index=['origin_id','country'], columns='method', values='value')
    behavioral = primary[primary.cohort_id == 'AD'].pivot_table(index=['origin_id','country'], columns='method', values='value')
    local_gain = direct.local-direct['global'] if {'local','global'} <= set(direct) else pd.Series(dtype=float)
    behavior_gain = behavioral.behavioral-behavioral.hybrid if {'behavioral','hybrid'} <= set(behavioral) else pd.Series(dtype=float)
    profiles = tables['market_profiles']
    largest = profiles.sort_values('orders',ascending=False).iloc[0] if len(profiles) else None
    products = tables['product_demand']
    high_lift = products[(products.orders >= 5) & (products.local_demand_lift > 1)] if len(products) else products
    history = tables['history_availability']
    stability = 'No completed local-history cells are available.'
    if len(history) and 'metric' in history:
        d = history[(history.status == 'completed') & (history.metric == 'hit_rate') &
                    (history.k == 10) & (history.cohort_id == 'operational') &
                    history.method.isin(['local','hybrid'])]
        variation = d.groupby(['origin_id','country','n','method']).value.std().unstack('method')
        if {'local','hybrid'} <= set(variation):
            pair = variation.dropna(subset=['local','hybrid'])
            stability = (f"Hybrid has lower seed standard deviation in {int((pair.hybrid < pair.local-1e-12).sum())} of "
                         f"{len(pair)} defined market-origin-size cells; equal variability is retained as a separate outcome.")
    future = tables['association_future']
    association = 'No future-rule reproduction results are available.'
    if len(future):
        valid = future.future_lift.dropna()
        association = f'{int((valid > 1).sum()):,} of {len(valid):,} historically selected rule/market/origin evaluations retain future lift above one; repeated rules across markets are dependent.'
    return pd.DataFrame([
        {'question':'RQ1 / H1: observed demand differs', 'observed_evidence':f'{len(high_lift):,} market-product pairs with at least five local orders have local lift above one.', 'interpretation':'Descriptive variation within this retailer; no cultural or causal inference.'},
        {'question':'RQ2 / H2: dominant-market representation', 'observed_evidence':f"Largest observed market: {largest.country}, {largest.market_order_share:.2%} of orders." if largest is not None else 'Unavailable.', 'interpretation':'Global penetration is order-weighted, so the largest observed market has the greatest weight; ranking overlap supplies additional evidence.'},
        {'question':'RQ3 / H3: localization benefit', 'observed_evidence':f'{int((local_gain > 1e-12).sum())} positive and {int((local_gain < -1e-12).sum())} negative differences among {int(local_gain.notna().sum())} A–C common-cohort country-origin pairs.', 'interpretation':'Assess per-origin counts and uncertainty rather than interpreting every positive point estimate as robust.'},
        {'question':'RQ4 / H4: hybrid stability with limited history', 'observed_evidence':stability, 'interpretation':'Complete-order information restrictions are simulated; they do not establish an optimal business history size.'},
        {'question':'RQ5 / H5: behavioral value beyond geography', 'observed_evidence':f'Behavioral minus selected hybrid is positive in {int((behavior_gain > 1e-12).sum())}, negative in {int((behavior_gain < -1e-12).sum())} of {int(behavior_gain.notna().sum())} A–D direct country-origin pairs.', 'interpretation':'Coverage blending and cluster stability constrain interpretation; hybrid fallback is not independent behavioral success.'},
        {'question':'RQ6 / H6: collective product relationships', 'observed_evidence':association, 'interpretation':'The historical and future rule tables show support and geographic scope; reproduction does not establish promotional uplift.'},
        {'question':'RQ7 / H7: strategy conditions and stability', 'observed_evidence':f"Validation-selected strategy frequencies: {insights['policy_frequencies']}.", 'interpretation':'Origin ranges, paired gains and pre-cutoff feature associations explain observed conditions; the rule remains validation-only.'}
    ])


def figure_history_gains(tables,output):
    summary=tables['history_gain_summary']
    if summary.empty:
        return
    latest=sorted(summary.origin_id.unique())[-1]
    selected=summary[(summary.origin_id==latest)&(summary.k==10)&(summary.metric=='hit_rate')]
    counts=tables['market_profiles'].sort_values(['orders','country'],ascending=[False,True])
    markets=[c for c in counts.country if c in set(selected.country)][:5]
    fig,axes=plt.subplots(1,len(markets),figsize=(4*len(markets),5),sharey=True,squeeze=False)
    for axis,country in zip(axes.ravel(),markets):
        context=selected[selected.country==country]
        for method in ('local','hybrid','policy'):
            rows=context[context.method==method].sort_values('n').dropna(subset=['mean_gain_pp'])
            if len(rows):
                axis.errorbar(rows.n,rows.mean_gain_pp,yerr=rows.std_gain_pp.fillna(0),marker='o',capsize=3,label=method)
        axis.axhline(0,color='#555555',linewidth=.8,linestyle='--')
        axis.set_title(country)
        axis.set_xscale('log')
        axis.set_xticks([50,100,200,500,1000],labels=['50','100','200','500','1000'],rotation=45)
        axis.set_xlabel('Retained complete local orders')
    axes.ravel()[0].set_ylabel('Gain over paired global baseline (percentage points)')
    axes.ravel()[-1].legend()
    fig.suptitle(f'{latest}: simulated information constraints; error bars show sampling-seed standard deviation')
    fig.tight_layout()
    fig.savefig(output/'history_gain.png',dpi=160)
    plt.close(fig)


def write_report(directory, tables, insights, output):
    evaluation, profiles = tables['evaluation'], tables['market_profiles']
    primary = primary_rows(evaluation)
    agg = primary_summary(evaluation)
    display_agg = agg[['cohort_id', 'method', 'aggregation', 'value', 'country_count', 'order_count']]
    origin_summary = primary.dropna(subset=['value']).groupby(['cohort_id', 'origin_id', 'method'], as_index=False).agg(
        macro_hit_rate=('value', 'mean'), country_count=('country', 'nunique'), orders=('evaluation_order_count', 'sum'))
    origin_range = origin_summary.groupby(['cohort_id','method'],as_index=False).agg(
        min_origin_macro=('macro_hit_rate','min'),max_origin_macro=('macro_hit_rate','max'))
    origin_range['origin_range_pp'] = 100*(origin_range.max_origin_macro-origin_range.min_origin_macro)
    budget_source = evaluation[(evaluation.experiment_id == 'primary') & (evaluation.partition == 'test') &
                               (evaluation.metric == 'hit_rate') & (evaluation.cohort_id == 'operational')]
    budget_summary = aggregate_evaluation(budget_source)
    budget_summary = budget_summary[budget_summary.aggregation == 'pooled_country_macro'][['method','k','value','country_count','order_count']]
    g = json_read(directory, 'global_summary')
    q = json_read(directory, 'data_quality')
    provenance = json_read(directory, 'provenance')
    observations_path=ROOT/'report/primary_observations.md'
    primary_interpretation=''
    if directory.name=='uci' and observations_path.exists():
        observations=observations_path.read_text(encoding='utf-8')
        if f"Source snapshot: `{provenance.get('canonical_sha256')}`" in observations:
            primary_interpretation='\n'.join(observations.splitlines()[2:])
    thelook = json_read(ROOT / 'results/thelook', 'access_status')
    protocol = json_read(directory, 'protocol')
    chronology = pd.DataFrame(protocol.get('origins', []))
    if directory.name == 'uci':
        source_description = ('The UCI source is [Chen (2012), Online Retail II, UCI Machine Learning Repository]'
                              '(https://doi.org/10.24432/C5CG6D), licensed CC BY 4.0. Both worksheets are read in full.')
        cleaning_description = ('Original invoice-line records are cleaned deterministically: exact duplicates, malformed fields, '
            'cancellation invoices, nonpositive quantities/prices and administrative stock codes are excluded. '
            'Valid anonymous purchases remain in demand and basket analyses. Distinct order/product pairs define binary interactions; '
            'quantities and recorded values retain valid non-identical lines. A stable compound order key and earliest canonical '
            'timestamp keep complete baskets in one partition. Positive UCI invoices are paid-purchase records; fulfillment is unobserved.')
        period_description = ('The three UCI calendar origins expand training history and reserve disjoint two-month tests. '
            'December 2011 is incomplete and appears only in descriptive outputs.')
    else:
        source_description = ('TheLook eCommerce is a synthetic Google Cloud public dataset. Its fixed snapshot is supplementary '
            'methodological evidence, kept independent of the UCI retailer.')
        cleaning_description = ('The adapter verifies users, orders, order_items and products schemas, joins only required '
            'fields, keeps complete orders whose items have Complete status and positive sale prices, and records each item as '
            'one purchased unit. Source item IDs must be unique; genuine repeated units remain. UTC timestamps are stored without '
            'a timezone after explicit conversion. Query text, byte estimates, extraction dates and source/canonical checksums are recorded.')
        period_description = ('TheLook origins use the latest 24 consecutive complete months where available. '
            'A shorter feasible history is explicitly labeled; fewer than 13 consecutive complete months cannot support the full comparable protocol.')
    cleaning = pd.DataFrame(q.get('cleaning_operations_sequential', []))
    descriptive_observations = []
    if len(profiles):
        leader = profiles.sort_values('orders',ascending=False).iloc[0]
        descriptive_observations.append(f"{leader.country} contributes {leader.market_order_share:.2%} of valid observed orders. "
            'Consequently, the retailer-wide baseline weights this market heavily rather than representing an equal-market average.')
        supported = profiles[profiles.orders >= 50]
        if len(supported) and 'top_customer_value_share' in supported:
            concentrated = supported.sort_values('top_customer_value_share',ascending=False).iloc[0]
            descriptive_observations.append(f"In {concentrated.country}, the largest identified customer's share of identified "
                f"recorded purchase value is {concentrated.top_customer_value_share:.2%}. Country-level demand can therefore reflect "
                'a concentrated customer population rather than broad national preferences.')
    if q.get('canonical_lines') and q.get('orders') and 'valid_anonymous_lines_retained' in q:
        anonymous_line_share = q['valid_anonymous_lines_retained']/q['canonical_lines']
        anonymous_order_share = q['anonymous_orders']/q['orders']
        descriptive_observations.append(f"Anonymous purchases account for {anonymous_line_share:.2%} of retained lines but "
            f"{anonymous_order_share:.2%} of orders. Dropping missing identifiers would change basket representation as well as customer coverage.")
    selection = tables['selection']
    if 'experiment_id' in selection:
        selection = selection[selection.experiment_id == 'primary']
    policy = insights['policy_frequencies']
    policies = pd.DataFrame([{'selected_method': k, 'country_origin_count': v} for k, v in policy.items()])
    positive = insights['positive_local_pairs']
    negative = insights['negative_local_pairs']
    defined = insights['defined_local_pairs']
    selected_diagnostics = tables['community_diagnostics']
    if len(selected_diagnostics) and 'selected' in selected_diagnostics:
        selected_diagnostics = selected_diagnostics[selected_diagnostics.selected.fillna(False).astype(bool)]
    columns = [c for c in ['origin_id', 'partition', 'k', 'silhouette', 'min_size', 'sizes',
                          'stability_ari_mean', 'stability_ari_min'] if c in selected_diagnostics]
    diagnostics_table = selected_diagnostics[columns] if len(selected_diagnostics) else selected_diagnostics
    main_methods = ['global', 'local', 'hybrid', 'behavioral', 'policy', 'adaptive']
    main_agg = display_agg[display_agg.method.isin(main_methods)]
    extra_agg = display_agg[~display_agg.method.isin(main_methods)]
    conditions, correlations = localization_conditions(tables)
    robustness = tables['robustness']
    if len(robustness):
        robustness = robustness[(robustness.metric == 'hit_rate') & (robustness.k == 10) &
                                (robustness.cohort_id == 'operational')]
        robustness = aggregate_evaluation(robustness)
        robustness = robustness[robustness.aggregation == 'pooled_country_macro']
        robustness = robustness[['experiment_id','method','value','country_count','order_count']]
    history = tables['history_availability']
    history_summary = pd.DataFrame()
    if len(history) and 'metric' in history:
        valid = history[(history.status == 'completed') & (history.metric == 'hit_rate') &
                        (history.k == 10) & (history.cohort_id == 'operational')]
        history_summary = valid.groupby(['n','method'],as_index=False).agg(
            mean_hit_rate=('value','mean'), standard_deviation=('value','std'),
            defined_results=('value','count'), market_origins=('country','nunique'))
    threshold_summary = tables['threshold_sensitivity']
    if len(threshold_summary):
        threshold_summary = threshold_summary[(threshold_summary.metric == 'hit_rate') &
            (threshold_summary.k == 10) & (threshold_summary.cohort_id == 'operational')]
        threshold_summary = aggregate_evaluation(threshold_summary)
        threshold_summary = threshold_summary[threshold_summary.aggregation == 'pooled_country_macro'][
            ['experiment_id','value','country_count','order_count']]
    future_rules = tables['association_future']
    future_rule_summary = pd.DataFrame()
    if len(future_rules):
        future_rules = future_rules.assign(reproduced_positive_lift=future_rules.future_lift.gt(1))
        future_rule_summary = future_rules.groupby(['origin_id','country','rule_scope'],as_index=False).agg(
            historical_rule_count=('antecedent','size'),defined_future_lifts=('future_lift','count'),
            positive_future_lifts=('reproduced_positive_lift','sum'),median_future_lift=('future_lift','median'))
    eligible_ac = primary[(primary.cohort_id == 'AC') & (primary.method == 'global')]
    eligible_ad = primary[(primary.cohort_id == 'AD') & (primary.method == 'global')]
    operational_global = primary[(primary.cohort_id == 'operational') & (primary.method == 'global')]
    full_orders = operational_global.evaluation_order_count.sum()
    ac_coverage = eligible_ac.evaluation_order_count.sum()/full_orders if full_orders else np.nan
    ad_coverage = eligible_ad.evaluation_order_count.sum()/full_orders if full_orders else np.nan
    largest = insights.get('largest_local_gain', {})
    smallest = insights.get('smallest_local_gain', {})
    report = f'''# International Product Demand Analysis

Business Intelligence (52718), Chung-Ang University — Fall 2026

Team: JaeHakJin, Roni, 배수홍, Deividas, 에이데다소이

Generated from verified aggregate artifacts at {now()}. Dataset: `{directory.name}`. Values describe historical purchase representation.

## 1. Introduction and business problem

The research question is: **Under what conditions does adapting product assortments to individual markets improve their relevance compared with a standardized global assortment?** A retailer has limited featured-product slots. Global popularity is simple to maintain, but its product mix may reflect the largest market. Localization can capture different purchase patterns, while also relying on smaller and potentially unstable histories.

## 2. Business Intelligence objectives and application scenario

The merchandising manager examines historical demand, compares a global assortment with country-specific options, reviews validation support, and exports a product selection for a historical campaign. Descriptive views explain purchases, diagnostic views expose concentration and missing identifiers, chronological evaluation measures later purchase representation, and the planner translates supported evidence into an assortment. The application does not estimate incremental sales or profit.

## 3. Social computing and collective purchasing behavior

Customers contribute historical product interactions, aggregated geographically and behaviorally. Binary customer profiles are normalized, reduced by Truncated SVD, and clustered with K-means. Basket co-purchases and item-based collaborative filtering supply separate product relationships. Cross-market transfer aggregates preferences of up to three sufficiently supported similar markets. These relationships contain no observed friendship, communication or influence network.

Selected historical community fits:

{markdown_table(diagnostics_table)}

The existence of a positive silhouette is a feasibility check, not proof of a naturally occurring social community. Stability across seeds and country coverage are reported separately. Operational hybrid fallbacks are not evidence that clustering succeeds.

## 4. Dataset and preprocessing

{source_description}

{cleaning_description}

| Quantity | Observed value |
| --- | --- |
| Original rows | {q.get('raw_lines', q.get('source_lines', q.get('input_lines', 'See quality artifact')))} |
| Canonical transaction lines | {q.get('canonical_lines', g.get('lines', 'Unavailable'))} |
| Orders | {g.get('orders', q.get('orders', 'Unavailable'))} |
| Identified customers | {g.get('customers', q.get('customers', 'Unavailable'))} |
| Anonymous orders | {g.get('anonymous_orders', q.get('anonymous_orders', 'Unavailable'))} |
| Products | {g.get('products', q.get('products', 'Unavailable'))} |
| Markets | {g.get('markets', q.get('countries', 'Unavailable'))} |
| Recorded purchase value | {g.get('transaction_value', q.get('recorded_purchase_value', 'Unavailable'))} {g.get('currency', 'GBP' if directory.name == 'uci' else 'USD')} |
| Purchase dates | {g.get('first_purchase', '')} to {g.get('last_purchase', '')} |

The complete provenance, source and canonical SHA-256 checksums, workbook structure, exclusion counts and overlapping versus sequential counts are retained in `results/{directory.name}/provenance.json` and `data_quality.json`.

Exact duplicate rows removed: {q.get('exact_duplicate_lines_removed', 'not applicable')}, including {q.get('within_sheet_duplicate_lines_removed', 'not applicable')} within-sheet and {q.get('cross_sheet_duplicate_lines_removed', 'not applicable')} cross-sheet duplicates. Sequential exclusions below follow duplicate removal; overlapping diagnostic masks must not be summed as if disjoint.

{markdown_table(cleaning)}

TheLook access/extraction status: `{json.dumps(thelook, ensure_ascii=False)}`. The adapter keeps the two datasets independent and checks schemas and estimated query costs before extraction. No fixture is presented as a TheLook result. Its synthetic behavior supplies supplementary methodological evidence only.

## 5. International product demand analysis

![Market distribution](figures/market_distribution.png)

{markdown_table(profiles.sort_values('orders', ascending=False)[[c for c in ['country', 'orders', 'customers', 'customer_coverage', 'products', 'average_basket_size', 'top_customer_value_share', 'market_order_share'] if c in profiles]], 15)}

The observed population covers {insights['observed_markets']} markets. Different market sizes and customer identification shares change the evidence available for localization. Demand lift compares local and global order penetration; highlighted products require at least five local supporting orders. Full demand tables also contain distinct-customer, quantity and recorded-value measures. They describe this retailer's exposure and purchases rather than national cultural preferences.

{' '.join(descriptive_observations)}

![Monthly orders](figures/monthly_orders.png)

## 6. Recommendation methods

Global and local popularity use distinct-order penetration on the same scale. Hybrid scores combine them with fixed weights 0, 0.25, 0.5, 0.75 and 1, or adaptive weight n/(n+tau), tau in 50, 200, 500 and 1000. One shared configuration is chosen by supported country-macro validation hit rate at K=10; ties favor adaptive weighting and stronger global shrinkage.

Behavioral recommendations weight community product penetrations by historical identified-order composition. They blend with hybrid popularity using the identified-order share q. Customer-weighted composition is a sensitivity analysis. The primary A–D comparison remains separate from cross-market transfer, global/local greedy coverage and personalized item-based CF. Greedy selection accounts for overlap between already-covered baskets. CF uses cosine similarities on binary customer interactions, at least three co-interacting customers and at most 100 neighbors per product.

All methods share the pre-cutoff catalog, deterministic product-ID tie-breaking, recommendation budgets, unique products and labeled fills. Product activity is an historical proxy, not verified inventory.

## 7. Product association analysis

Historical binary baskets generate pairwise directional rules. Global rules require at least 10 co-purchase baskets, local rules at least five and 200 local baskets, with lift above one. Complementary products rank by confidence, then lift, co-purchase count and product ID. Insufficient local evidence triggers a labeled global fallback and popularity fill.

The held-out task uses each historically eligible product as an anchor, hides the other basket products, excludes the anchor from recommendations, and keeps unseen hidden products in targets. Anchor results are averaged within baskets before baskets are averaged.

{markdown_table(tables['association_evaluation'], 20)}

{markdown_table(future_rule_summary, 24)}

Future support and lift of historically selected rules are stored in `association_future.parquet`; future rules are not mined as predictions. Co-purchases do not establish that a displayed bundle would cause additional sales.

## 8. Experimental methodology

All time intervals are half-open. Complete orders belong to their canonical timestamp. {period_description}

{markdown_table(chronology)}

Models fit training data for validation; hybrid parameters, market eligibility and strategy choices are frozen before models refit on training plus validation. Test lists are fixed before each test period. The protocol uses K=10 as primary and K=5/20 for sensitivity. All positive held-out orders remain in primary denominators, including anonymous orders and unseen products. Warm-item diagnostics disclose a changed denominator.

Order Hit Rate@K is the proportion of future baskets intersecting the assortment. Recall averages per-order distinct-product recovery. Quantity and recorded-value coverage are ratios of totals. Cross-origin pooling sums each country's numerators and denominators before country-macro averaging; micro results pool orders. The AC cohort compares A–C where all three are eligible, AD compares A–D where all four are eligible, and operational results include fallbacks for historically observed markets. AC order coverage is {ac_coverage:.2%}; AD order coverage is {ad_coverage:.2%}, relative to {full_orders:,} operational test orders.

The protocol retains its original and effective source identities. An output-equivalent caching correction was made during the first final execution, before result artifacts were written or inspected; the affected phase was restarted. See [execution corrections](corrections.md). The correction did not change research settings, targets or rankings.

Uncertainty uses 1,000 paired bootstrap replicates with seed 42. Identified customers are resampled as clusters across included periods and markets; each anonymous order forms its own cluster. Intervals reflect this dependence assumption and do not imply a causal effect or guaranteed future stability.

## 9. Results and interpretation

Table hit rates and coverage values are proportions from zero to one. Columns explicitly labeled percentage points use a scale from zero to 100. Paired uncertainty bounds use hit-rate difference proportions; multiply by 100 to express percentage points. Undefined values reflect unavailable denominators rather than measured zero performance.

![Primary comparison](figures/primary_comparison.png)

{markdown_table(main_agg, 80)}

The operational country-origin comparison contains {defined} defined local/global pairs: {positive} have a strictly positive local gain and {negative} have a strictly negative gain. These counts include disclosed operational fallbacks; direct method evidence is represented by the common-cohort tables. The largest observed local-minus-global difference is {largest.get('gain_pp', float('nan')):.2f} percentage points in {largest.get('country', 'unavailable')} ({largest.get('origin_id', '')}); the smallest is {smallest.get('gain_pp', float('nan')):.2f} points in {smallest.get('country', 'unavailable')} ({smallest.get('origin_id', '')}). These illustrative examples do not change the evaluation cohort.

![Localization by market](figures/localization_by_market.png)

Origin-level macro results:

{markdown_table(origin_summary[origin_summary.method.isin(main_methods)], 80)}

{markdown_table(origin_range[(origin_range.method.isin(main_methods)) & (origin_range.cohort_id.isin(['operational','AC','AD']))], 30)}

Budget sensitivity, using the same frozen K=10 strategy choices:

{markdown_table(budget_summary, 40)}

Separate greedy and cross-market experiments:

{markdown_table(extra_agg, 50)}

Paired uncertainty:

{markdown_table(uncertainty_columns(tables['uncertainty']), 30)}

Personalized evaluation uses identified customers and a different decision task. It reports warm and cold cohorts, repeated purchases and novel-item targets separately; its scores must not be ranked alongside market assortment metrics.

{markdown_table(tables['personalized_evaluation'], 24)}

Robustness outputs include preconfigured alternative demand measures, high-volume and dominant-customer filters, 90-day catalogs, behavioral weighting, K=5/20, threshold sensitivity, and complete-order local-history restrictions at five sizes with seeds 42–51 where feasible. Completed configurations and any infeasible cells are shown in the artifact inventory below; unavailable cells carry reasons instead of invented values.

The volume audit reports affected orders, identified customers, quantities and recorded values using the same frozen thresholds as the executed experiments. High-volume flags remove whole orders; dominant-customer flags remove the historically identified customers and retain anonymous orders. Ties at the 99th percentile are retained.

{markdown_table(tables['volume_sensitivity'].reindex(columns=['origin_id','experiment_id','threshold','historical_orders','removed_historical_orders','historical_identified_customers','affected_identified_customers','removed_target_orders']), 6)}

{markdown_table(tables['volume_sensitivity'].reindex(columns=['origin_id','experiment_id','historical_order_share','identified_customer_share','historical_quantity_share','historical_recorded_value_share','target_order_share']), 6)}

{markdown_table(robustness, 80)}

{markdown_table(history_summary, 50)}

{'![Paired localization gains versus retained local history](figures/history_gain.png)' if len(tables['history_gain_summary']) else 'The complete local-history gain figure is unavailable until the configured grid finishes.'}

The local-history table summarizes defined complete-order experiment results across feasible market-origin-size-seed cells. Between-market variation and within-cell seed variation are distinct sources of variability; this aggregate standard deviation must not be interpreted as a confidence interval for one market. Infeasible cells remain explicit in the full artifact.

Historical conditions associated with local gains:

![Historical conditions and local gain](figures/localization_conditions.png)

{markdown_table(correlations)}

These features use pre-cutoff histories. Rank correlations are exploratory descriptions of dependent market-period observations, not a fitted general law or a causal effect. They do not enter the strategy selector.

Supporting research questions and hypotheses:

{markdown_table(research_answers(tables,insights))}

## 10. Market-adaptive strategy selection

Automatic selection requires historical method eligibility, at least 50 validation orders, and at least 20 orders in each validation month. A non-global method must improve pooled validation hit rate by at least one percentage point and remain nonnegative in both months. Among qualifying methods within one point of the best, the policy selects the simplest in the order local, hybrid, behavioral; otherwise it retains global. Global remains the initial reference and fallback. Test outcomes never select the strategy.

{markdown_table(policies)}

The predefined alternative decision thresholds were evaluated without choosing a new deployed threshold from final results:

{markdown_table(threshold_summary)}

{markdown_table(selection[[c for c in ['country', 'origin_id', 'selected_method', 'actual_method', 'validation_orders', 'month1_orders', 'month2_orders', 'hybrid_config', 'reason'] if c in selection]], 30)}

The threshold is a predeclared operational assumption, not measured financial break-even. Bootstrap intervals and market characteristics explain decisions; they do not retrospectively change them.

## 11. Interactive BI application

Seven Streamlit modules connect executive overview, market intelligence, assortment planning, collective purchasing intelligence, product relationships, strategy evaluation and data quality. The planner shows pre-cutoff evidence only and exports its actual ranked table. The evaluation view labels held-out outcomes as retrospective. K=5, 10 and 20 have evaluated outcomes; other supported budgets 1–50 carry a clear unevaluated label. Hash-verified artifacts prevent incompatible source/configuration/origin joins, and missing results remain unavailable rather than zero.

## 12. Business implications

The manager should use localization only when validation evidence supports it, inspect overlap with the global top products, and consider the amount and concentration of local history. A retained global decision can indicate limited evidence or insufficient stable improvement; it does not prove that a market has no distinct preferences. Greedy rankings answer a separate slot-coverage question. Product rules support complementary discovery with explicit counts, while personalized CF addresses individual discovery. None measures promotional lift.

## 13. Limitations and future improvements

UCI represents one historical UK retailer, with unequal market coverage, bulk purchases, incomplete identifiers and unobserved availability/exposure. It does not establish contemporary international consumer demand. Country differences may reflect acquisition, distribution, catalog access or merchandising. Purchases cannot distinguish latent demand from prior placement. Community clusters and simulated history reductions are analytical constructs. Three origins, dependent repeat orders and anonymous-order clusters limit generalization. TheLook is synthetic and remains separate. A positive hit-rate difference is observed representation, not a causal sales, revenue, profit, cultural or interpersonal-influence effect.

Professor confirmation, team approval, individual academic review, observer access and actual submission deadlines have not been represented as completed. The local handoff documents the required review. A reproducible video-recording workflow and demonstration script are supplied; an actual recording is listed separately according to the evidence available.

## 14. Conclusion

{primary_interpretation}

The completed chronological tables show that localization benefits must be assessed by market and historical period rather than assumed. In this run, local rankings improve over global in {positive} of {defined} operational country-origin pairs and underperform in {negative}; validation selected the strategy frequencies above. The practical contribution is a reproducible decision framework linking collective purchases, explicit evidence requirements, independent method tasks and an interpretable merchandising workflow. The accompanying common-cohort, uncertainty and sensitivity tables define the limits of that conclusion.

## 15. References

1. Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. CC BY 4.0.
2. Google Cloud. TheLook eCommerce, BigQuery public dataset. https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce.
3. Sarwar, B., Karypis, G., Konstan, J., and Riedl, J. (2001). Item-based collaborative filtering recommendation algorithms. WWW '01, 285–295. https://doi.org/10.1145/371920.372071.
4. scikit-learn contributors. KMeans, TruncatedSVD, silhouette_score and adjusted_rand_score API documentation. https://scikit-learn.org/1.6/modules/clustering.html and https://scikit-learn.org/1.6/modules/decomposition.html#truncated-singular-value-decomposition-and-latent-semantic-analysis.
5. Efron, B. (1979). Bootstrap methods: Another look at the jackknife. The Annals of Statistics, 7(1), 1–26. https://doi.org/10.1214/aos/1176344552. This project uses a customer-clustered paired adaptation.

## Appendix: artifact inventory

{markdown_table(pd.DataFrame([{'artifact': name, 'rows': len(value)} for name, value in tables.items()]), 60)}

Source snapshot SHA-256: `{provenance.get('canonical_sha256', provenance.get('sha256', 'See provenance.json'))}`. Resolved configuration, run receipts, protocol freeze and software versions accompany the analytical outputs.
'''
    (output / 'report.md').write_text(report, encoding='utf-8')


def write_slides(directory, evaluation, insights, output):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    def slide(title, body=None, picture=None):
        s = prs.slides.add_slide(prs.slide_layouts[5])
        s.shapes.title.text = title
        s.shapes.title.text_frame.paragraphs[0].font.color.rgb = RGBColor.from_string('153B50')
        if body:
            box = s.shapes.add_textbox(Inches(.65), Inches(1.5), Inches(12), Inches(5.4)).text_frame
            box.word_wrap = True
            for i, line in enumerate(body):
                p = box.paragraphs[0] if i == 0 else box.add_paragraph()
                p.text = line
                p.font.size = Pt(23)
                p.space_after = Pt(17)
        if picture and picture.exists():
            s.shapes.add_picture(str(picture), Inches(1), Inches(1.3), height=Inches(5.7))
        return s
    slide('International Product Demand Analysis', [
        'When should a merchandising manager adapt a global assortment?',
        'Business Intelligence (52718) · Chung-Ang University · Fall 2026',
        'JaeHakJin · Roni · 배수홍 · Deividas · 에이데다소이',
        'Historical purchase representation; no causal promotional uplift claim.'])
    slide('The merchandising decision', ['A campaign has 10 featured-product slots in each market.',
        'Compare standardized, localized, hybrid and collective-behavior assortments.',
        'Choose from validation evidence before observing later purchases.'])
    slide('Observed market coverage', picture=output/'figures/market_distribution.png')
    slide('From purchases to collective intelligence', ['Anonymous purchases remain in demand and basket analysis.',
        'Identified customer profiles support behavioral communities and item similarity.',
        'Pairwise co-purchases support complementary discovery.',
        'Geographic similarity does not establish cultural similarity.'])
    origins = json_read(directory, 'protocol').get('origins', [])
    periods = [f"{o['origin_id']}: validation {o['validation_start']}–{o['test_start']}; test to {o['end']}." for o in origins]
    slide('Three expanding chronological origins', periods + [
        'Freeze eligibility, hybrid configuration and strategy before each held-out test.'])
    slide('Global, local and hybrid are comparable', ['Popularity = distinct historical orders containing each product / all orders.',
        'Hybrid = w × local penetration + (1−w) × global penetration.',
        'Adaptive w = n / (n + τ); shared τ or fixed weight is validation-selected.',
        'Behavioral recommendations blend community scores by identified-order coverage.'])
    slide('Primary assortment results', picture=output/'figures/primary_comparison.png')
    slide('Localization varies across observed markets', picture=output/'figures/localization_by_market.png')
    slide('A policy rather than a retrospective winner', ['Require 50 validation orders and 20 in each month.',
        'Require ≥1 percentage-point pooled improvement and nonnegative monthly gains.',
        'Prefer the simplest qualifying strategy within 1 point of the best.',
        f"Observed selected strategies: {insights['policy_frequencies']}."])
    slide('Robustness and uncertainty', ['K=5/20, alternative demand measures, high-volume and dominant-customer influence.',
        'Historical 90-day catalogs and order/customer-weighted communities.',
        'Complete-order local-history restrictions with fixed sample sizes and seeds.',
        '1,000 paired customer-clustered bootstrap replicates; no test-based retuning.'])
    slide('Separate tasks remain separate', ['Greedy coverage tests whether overlap-aware slot selection helps.',
        'Item-based CF addresses warm/cold individual discovery, including novel-item sensitivity.',
        'Association evaluation hides future basket targets and averages by basket.',
        'TheLook remains synthetic supplementary evidence with access status disclosed.'])
    slide('Live merchandising demonstration', ['Inspect market evidence and the global top 10.',
        'Compare localized products, validation support and the recommended strategy.',
        'Explore a complementary product network, then export the actual assortment.',
        'Contrast a supported localization example with a global or low-support decision.'])
    slide('What these findings mean', [
        f"Local minus global is positive in {insights['positive_local_pairs']} and negative in {insights['negative_local_pairs']} of {insights['defined_local_pairs']} operational country-origin pairs.",
        'Use common-cohort comparisons and intervals before attributing a gain to a method.',
        'Recommendations represent recorded purchases, not causal extra sales.',
        'One historical retailer, missing exposure, repeated customers and three origins limit generalization.'])
    slide('References and reproducibility', ['UCI Online Retail II: doi.org/10.24432/C5CG6D · CC BY 4.0.',
        'Sarwar et al. (2001): doi.org/10.1145/371920.372071.',
        'Efron (1979): doi.org/10.1214/aos/1176344552.',
        'See README, PROJECT.md, executed notebooks, frozen protocol, source hashes and run receipts.'])
    prs.save(output / 'results_presentation.pptx')


def write_notebooks(directory, insights, execute=True):
    dataset = directory.name
    quality = json_read(directory, 'data_quality')
    summary = json_read(directory, 'global_summary')
    population_observation = (f"The processed population includes {summary.get('orders', 'unavailable'):,} orders in "
        f"{insights['observed_markets']} markets. Anonymous purchases contribute {summary.get('anonymous_orders', 0):,} orders; "
        'removing them would change the basket population used by demand and association analysis. ')
    if quality.get('canonical_lines') and 'valid_anonymous_lines_retained' in quality:
        population_observation += (f"They also account for {quality['valid_anonymous_lines_retained']/quality['canonical_lines']:.2%} "
            'of retained transaction lines, so line coverage and order coverage should be interpreted separately. ')
    population_observation += 'Missing identifiers restrict customer models without invalidating otherwise valid purchases.'
    setup = f'''from pathlib import Path
import sys
ROOT = next(path for path in [Path.cwd(), *Path.cwd().parents] if (path / 'src/common.py').is_file())
sys.path.insert(0, str(ROOT))
import json
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
from src.artifacts import load_manifest, read_table
from src.evaluation.metrics import aggregate_evaluation
directory = ROOT / 'results' / '{dataset}'
manifest = load_manifest(directory)
assert not manifest.get('fixture', False)
display({{'Python': sys.version.split()[0], 'pandas': pd.__version__, 'dataset_id': manifest['dataset_id']}})
def table(name):
    return read_table(directory, name, manifest)
'''
    definitions = {
        'data_exploration': (
            'Data quality and the observed retail population',
            'What does this retailer record, and which purchases remain after deterministic cleaning?',
            ["quality = json.loads((directory / 'data_quality.json').read_text(encoding='utf-8'))\ndisplay(pd.Series(quality, name='Observed value').to_frame())",
             "profiles = table('market_profiles')\ndisplay(profiles.sort_values('orders', ascending=False))",
             "monthly = table('monthly')\nmonthly.groupby('month').orders.sum().plot(figsize=(10, 4), title='Observed positive purchase orders; final month incomplete')\nplt.ylabel('Orders')\nplt.show()"],
            population_observation),
        'demand_analysis': (
            'International demand and market similarity',
            'Which locally supported products and purchasing patterns differ from the global aggregate?',
            ["products = table('product_demand')\ndisplay(products[products.highlight_lift].sort_values('local_demand_lift', ascending=False).head(30))",
             "similarity = table('market_similarity')\ndisplay(similarity)",
             "profiles = table('market_profiles')\nprofiles.nlargest(12, 'orders').set_index('country').orders.sort_values().plot.barh(figsize=(10, 5))\nplt.xlabel('Observed orders')\nplt.show()"],
            "The high-lift table requires five local supporting orders and displays its underlying counts. Uneven market coverage changes the meaning of the global aggregate. Cosine similarity describes observed purchasing patterns and should not be interpreted as cultural similarity."),
        'behavioral_analysis': (
            'Collective purchasing intelligence',
            'Are the historical customer communities supported and stable, and what relationships do they describe?',
            ["diagnostics = table('community_diagnostics')\ndisplay(diagnostics)",
             "composition = table('community_composition')\ndisplay(composition)",
             "characteristics = table('community_products')\ndisplay(characteristics)",
             "associations = table('associations')\ndisplay(associations.sort_values(['confidence', 'copurchase_count'], ascending=False).head(30))"],
            "Cluster feasibility, silhouette and seed stability must be read together. Market coverage weights determine how much community information can contribute; labeled hybrid fallbacks do not establish behavioral value. Directional co-purchase rules show observed associations, not customer influence or promotional uplift."),
        'evaluation_analysis': (
            'Chronological evaluation and merchandising decisions',
            'When does localization improve representation of later purchases, and what did validation select?',
            ["evaluation = table('evaluation')\nprimary = evaluation[(evaluation.experiment_id == 'primary') & (evaluation.partition == 'test') & (evaluation.k == 10) & (evaluation.metric == 'hit_rate')]\ndisplay(aggregate_evaluation(primary))",
             "selection = table('selection')\ndisplay(selection)",
             "uncertainty = table('uncertainty')\ndisplay(uncertainty)",
             "display(table('personalized_evaluation'))\ndisplay(table('association_evaluation'))",
             "robustness = table('robustness')\ncomparison = robustness[(robustness.k == 10) & (robustness.metric == 'hit_rate') & (robustness.cohort_id == 'operational')]\ndisplay(aggregate_evaluation(comparison))\ndisplay(table('volume_sensitivity'))",
             "gains = table('history_gain_summary')\nlatest = sorted(gains.origin_id.unique())[-1]\nmarket = table('market_profiles').sort_values('orders', ascending=False).country.iloc[0]\nchosen = gains[(gains.origin_id == latest) & (gains.country == market) & (gains.k == 10) & (gains.metric == 'hit_rate') & gains.method.isin(['local', 'hybrid', 'policy'])]\ndisplay(chosen)\nmeans = chosen.pivot(index='n', columns='method', values='mean_gain_pp')\nerrors = chosen.pivot(index='n', columns='method', values='std_gain_pp').fillna(0)\nmeans.plot(yerr=errors, marker='o', figsize=(10, 5), title=f'{latest}: simulated information constraints in {market}')\nplt.axhline(0, color='black', linewidth=.8)\nplt.xlabel('Retained complete local orders')\nplt.ylabel('Gain over paired global baseline (percentage points)')\nplt.show()"],
            f"Local rankings improve over global in {insights['positive_local_pairs']} of {insights['defined_local_pairs']} defined operational country-origin pairs and underperform in {insights['negative_local_pairs']}. Common-cohort tables distinguish direct method evidence from fallbacks. Validation selected {insights['policy_frequencies']}; test results do not change those choices. Personalized and complementary-product tasks retain their own denominators.")}
    destination = ROOT / 'notebooks' if dataset=='uci' else ROOT/'notebooks'/dataset
    destination.mkdir(parents=True,exist_ok=True)
    for name, (title, question, codes, observation) in definitions.items():
        nb = nbformat.v4.new_notebook()
        nb.cells = [nbformat.v4.new_markdown_cell(f'# {title}\n\n{question}\n\nDataset `{dataset}`; results are historical and observational.'),
                    nbformat.v4.new_code_cell(setup)]
        nb.cells.extend(nbformat.v4.new_code_cell(code) for code in codes)
        nb.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
        if execute:
            kernel = KernelManager(kernel_name='python3')
            kernel.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
            NotebookClient(nb, km=kernel, timeout=300, kernel_name='python3',
                           resources={'metadata': {'path': str(destination)}}).execute()
            # Observations are appended only after all contributing cells execute successfully.
            nb.cells.append(nbformat.v4.new_markdown_cell('## Interpretation\n\n' + observation))
        nbformat.write(nb, destination / f'{name}.ipynb')


def write_demo(directory, tables, insights, output):
    selection = tables['selection']
    if 'experiment_id' in selection:
        selection = selection[selection.experiment_id == 'primary']
    latest = sorted(selection.origin_id.unique())[-1]
    current = selection[selection.origin_id == latest]
    localized = current[current.selected_method != 'global']
    global_choice = current[current.selected_method == 'global']
    profiles = tables['market_profiles']
    reference = ('United Kingdom' if directory.name == 'uci' else
                 profiles.sort_values('orders',ascending=False).country.iloc[0])
    nonreference = global_choice[global_choice.country != reference]
    if len(nonreference):
        global_choice = nonreference
    global_choice = global_choice.sort_values(['validation_orders','country'],ascending=[False,True])
    a = localized.country.iloc[0] if len(localized) else insights.get('largest_local_gain', {}).get('country', current.country.iloc[0])
    b = global_choice.country.iloc[0] if len(global_choice) else insights.get('smallest_local_gain', {}).get('country', current.country.iloc[-1])
    video_status=('An 80-second annotated walkthrough is available as `report/demo_walkthrough.mp4`. '
        'It uses verified actual application captures and has no spoken narration. '
        'It is a screenshot walkthrough rather than continuous screen recording. '
        'The six-minute narrated recording instructions remain available for the course presentation.'
        if verified_video(directory.name) else
        'The actual video has **not been recorded** by this workflow. The supplied script, actual application '
        'and screenshot instructions make recording reproducible. A human should check narration, legibility '
        'and course submission requirements.')
    text = f'''# Merchandising demonstration and recording workflow

Use the verified `{directory.name}` artifacts and historical origin **{latest}**. This is a demonstration of historical decisions, not a current inventory recommendation. The contrasting markets below are selected after observing the results for storytelling; the evaluation cohort and protocol remain unchanged.

## Preparation

From the project directory run `python -m streamlit run dashboard/app.py --server.headless true`. Open http://localhost:8501, use a 1440 × 900 or larger browser window, and keep K=10. Close notifications and avoid showing customer identifiers, credentials or terminal environment variables. The dashboard contains anonymized product-discovery examples only.

## Narrated sequence, approximately six minutes

| Time | Screen and action | Narration |
| --- | --- | --- |
| 0:00–0:35 | Executive overview; select `{directory.name}` | “We have ten featured slots for each storefront. The question is when local evidence justifies a different assortment.” Show actual purchase coverage and the historical dates. |
| 0:35–1:20 | Market intelligence; select **{a}** | Read its order count, customer coverage and concentration. Compare local/global penetration and a high-lift product with at least five supporting orders. |
| 1:20–2:20 | Assortment planner; origin **{latest}**, **{a}**, global then policy | Compare actual ranked lists. Read the selected strategy and validation explanation. Explain that the decision existed before the displayed test period. |
| 2:20–3:00 | Collective purchasing intelligence | Show community support and stability, geographic composition and coverage. State explicitly if a community method fell back to hybrid. |
| 3:00–3:45 | Product relationships; choose an assortment product | Read support, confidence and lift; use the bounded network. Explain that an observed complement is not evidence of extra sales from showing a bundle. |
| 3:45–4:40 | Strategy evaluation; same origin and market | Label results retrospective. Compare identical-cohort hit rates, uncertainty and K sensitivity. Keep personalized and basket tasks separate. |
| 4:40–5:30 | Assortment planner; change to **{b}** | Read its actual validation decision and support. If evidence is insufficient, explain global fallback as an evidence limitation, not a demonstrated failure of localization. |
| 5:30–6:00 | Export assortment CSV; data quality | Export the displayed table. Show source/license and limitations. Conclude with the supported decision rather than a causal revenue claim. |

## Screenshots to retain

Save PNG screenshots in `report/screenshots/`: `01_overview.png`, `02_market_{a.replace(' ', '_')}.png`, `03_planner_{a.replace(' ', '_')}.png`, `04_collective.png`, `05_relationships.png`, `06_evaluation.png`, and `07_planner_{b.replace(' ', '_')}.png`. Each screenshot should show dataset, origin and relevant support/fallback labels. When automated captures are supplied, inspect them before recording; data tables remain the numerical source of truth.

## Exact recording instructions

Windows: open the browser on the app, press **Win+G**, use the Capture widget, and start recording with **Win+Alt+R**. Follow the sequence above, using a microphone if narration is needed. Stop with **Win+Alt+R**, review the saved file in Videos/Captures, and copy the accepted recording to `report/demo_video.mp4` only if its size is suitable for the submission channel. Linux: use OBS Studio with a browser-window source and microphone source, output 1920×1080 at 30 fps, record the same sequence, and review the full result. Large video files should be submitted through the course's supported channel rather than Git.

{video_status}
'''
    (output / 'demo_script.md').write_text(text, encoding='utf-8')
    json_write(output / 'demo_configuration.json', {'dataset_id':directory.name,'origin_id':latest,
        'market_a':a,'market_b':b,'k':10,'selection_rule':'Observed validation choices; illustrative storytelling only',
        'actual_video_recorded':verified_video(directory.name)})


def write_handoff(output):
    text = '''# Team review handoff

The original responsibilities and proposed cross-review mapping remain in `PROJECT.md`. The implementation and automated checks do not establish that a team member has reviewed or approved a component. The following paths identify completed components for academic review, rather than assigning unfinished implementation work.

| Existing owner | Components to inspect | Evidence and commands | Proposed reviewer |
| --- | --- | --- | --- |
| JaeHakJin | `src/common.py`, `config/`, `src/strategy/selection.py`, `src/artifacts.py`, integrated `dashboard/` | `selection.parquet`, frozen protocol, artifact manifest; `python -m pytest tests/test_evaluation.py tests/test_artifacts.py` | Deividas |
| Roni | `src/data/`, `src/analytics/demand.py`, `market_similarity.py`, acquisition/extraction scripts | `data_quality.json`, `provenance.json`, market profiles, executed data/demand notebooks; `python -m scripts.prepare_data --help`, `python -m pytest tests/test_data.py tests/test_demand.py` | 배수홍 |
| 배수홍 | `src/recommendations/models.py`: local/hybrid/community/CF/greedy/transfer | `recommendations.parquet`, community diagnostics/composition, history sensitivity, executed behavioral notebook; `python -m pytest tests/test_methods.py` | Deividas |
| Deividas | `src/evaluation/`, global baseline, chronological runs and uncertainty | `evaluation.parquet`, pooled/common-cohort results, uncertainty, independent tasks, run receipts; `python -m pytest tests/test_evaluation.py` | Roni |
| 에이데다소이 | `src/analytics/associations.py`, `dashboard/`, `scripts/build_report.py`, notebooks/report/slides/demo | Association/future-rule evaluation, dashboard tests, CSV export, `report/results_presentation.pptx`, `report/demo_script.md`; `python -m pytest tests/test_dashboard.py` | JaeHakJin |

## Collaboration record requiring human action

The connected environment provides no authorized Notion workspace session for this project. No Notion board, professor observer access, message, approval or reply has been fabricated. Copy the unchanged specification, responsibilities, decisions and actual findings to the team's existing Notion workspace if desired. Confirm professor response, v3 team approval, observer access, exact Week 16 submission date and final integration deadline there. The original proposal remains a historical artifact. No academic contribution or review is attributed to a person without evidence.

## Development disclosure

Codex assistance generated and tested project code and research materials. The named team members retain responsibility for understanding, independently checking and accurately describing their own contributions. Generated summaries read actual aggregate results; deterministic test fixtures are separate from research data. Review of the report, slide narration and statistical interpretation remains an academic responsibility.
'''
    (output / 'team_review.md').write_text(text, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', default='uci', choices=['uci','thelook'])
    parser.add_argument('--no-notebooks', action='store_true', help='Regenerate report/slides without executing notebooks')
    args = parser.parse_args()
    directory = ROOT / 'results' / args.dataset
    manifest = load_manifest(directory)
    if manifest.get('fixture', False):
        raise ValueError('Research materials cannot use fixture artifacts')
    names = ['evaluation','market_profiles','monthly','selection','community_diagnostics',
             'community_composition','community_products','uncertainty','personalized_evaluation',
             'association_evaluation','association_future','threshold_sensitivity','robustness',
             'history_availability','history_gains','history_gain_summary',
             'market_history','ranking_diagnostics','product_demand','volume_sensitivity']
    tables = {name:safe_read(directory,name,manifest) for name in names}
    if tables['evaluation'].empty or primary_rows(tables['evaluation']).empty:
        raise ValueError('Completed primary chronological test results are required')
    expected_origins = {o['origin_id'] for o in manifest.get('origins',[])}
    observed_origins = set(primary_rows(tables['evaluation']).origin_id)
    if expected_origins and expected_origins != observed_origins:
        raise ValueError('Primary results do not cover the complete configured origin set')
    if tables['selection'].empty:
        raise ValueError('Actual validation strategy selections are required')
    output = ROOT / 'report' if args.dataset=='uci' else ROOT/'report'/args.dataset
    figures = output / 'figures'
    figures.mkdir(parents=True,exist_ok=True)
    insights = result_insights(tables['evaluation'],tables['market_profiles'],tables['community_diagnostics'],tables['selection'])
    figure_primary(tables['evaluation'], figures)
    figure_country(tables['evaluation'], figures)
    figure_descriptive(tables['monthly'],tables['market_profiles'],figures)
    figure_conditions(localization_conditions(tables)[0],figures)
    figure_history_gains(tables,figures)
    write_report(directory,tables,insights,output)
    write_slides(directory,tables['evaluation'],insights,output)
    write_demo(directory,tables,insights,output)
    write_handoff(output)
    if not args.no_notebooks:
        write_notebooks(directory,insights,execute=True)
    json_write(output/'research_materials.json', {'dataset_id':args.dataset,'generated_at':now(),
        'source_manifest_sha256':checksum(directory/'manifest.json'), 'insights':insights,
        'notebooks_executed':not args.no_notebooks,'actual_video_recorded':verified_video(args.dataset),
        'source_python':sys.version.split()[0]})
    print(f'Research materials generated from {len(tables["evaluation"]):,} actual evaluation rows.')


if __name__ == '__main__':
    main()
