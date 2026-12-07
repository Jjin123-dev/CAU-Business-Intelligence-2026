"""Integration checks over independently specified chronological baskets."""
from copy import deepcopy

import numpy as np
import pytest
from sklearn.exceptions import ConvergenceWarning

from src.common import settings
from src.evaluation.experiments import evaluate_market, validation_state
from src.recommendations.models import MarketModel
from tests.helpers import transactions


def test_validation_policy_and_test_denominators_are_independent():
    config = settings()
    train = transactions([['A'], ['B']]*30, dates=['2020-01-01']*60)
    validation = transactions([['A'], ['UNSEEN']]*30,
        dates=['2020-02-01']*30+['2020-03-01']*30)
    origin = {'origin_id':'FIXTURE-1','start':'2020-01-01','validation_start':'2020-02-01',
              'test_start':'2020-04-01','end':'2020-06-01'}
    model = MarketModel(train,'2020-02-01',config=config,fit_community=False)
    selected,_,_ = validation_state(model,validation,origin,config)
    assert selected.iloc[0].selected_method=='global'
    test = transactions([['A'],['NEW']],dates=['2020-04-01','2020-05-01'])
    result = evaluate_market(model,test,origin,selected)['evaluation']
    r = result[(result.k==10)&(result.metric=='hit_rate')&(result.cohort_id=='operational')]
    assert r.denominator.eq(2).all()
    assert r.numerator.eq(1).all()
    assert r.value.eq(.5).all()
    test.product_id='NEW'
    altered = evaluate_market(model,test,origin,selected)['evaluation']
    hit_rows=altered[altered.metric=='hit_rate']
    assert hit_rows[hit_rows.cohort_id!='warm_item'].value.eq(0).all()
    assert hit_rows[hit_rows.cohort_id=='warm_item'].value.isna().all()
    assert hit_rows[hit_rows.cohort_id=='warm_item'].denominator.eq(0).all()
    assert selected.iloc[0].selected_method=='global'


def test_actual_sparse_community_fit_has_reproducible_collective_structure():
    config=deepcopy(settings())
    config['behavioral'].update(min_orders=1,min_customers=1,min_identified_orders=1)
    baskets=[]
    customers=[]
    countries=[]
    for group in range(4):
        for customer in range(12):
            baskets.append([f'group{group}a',f'group{group}b','shared'])
            customers.append(f'{group}:{customer}')
            countries.append('X' if customer%2 else 'Y')
    data=transactions(baskets,customers=customers,countries=countries)
    with pytest.warns(ConvergenceWarning,match='distinct clusters') as captured:
        model=MarketModel(data,'2020-02-01',config=config)
    assert len(captured)==2
    assert model.labels is not None
    chosen=[x for x in model.community_diagnostics if x['selected']]
    assert len(chosen)==1
    assert chosen[0]['k']==4
    assert chosen[0]['min_size']==12
    assert chosen[0]['silhouette']>0
    assert chosen[0]['stability_ari_mean']==pytest.approx(1)
    for country in ('X','Y'):
        composition=[x for x in model.community_composition if x['country']==country]
        assert sum(x['order_weight'] for x in composition)==pytest.approx(1)
        assert sum(x['customer_weight'] for x in composition)==pytest.approx(1)
        r=model.recommend(country,5,'behavioral')
        assert r.actual_method.eq('behavioral').all()
        assert r.q.eq(1).all()
        assert r.product_id.nunique()==5
        assert np.isfinite(r.score).all()


def test_local_greedy_zero_gain_tail_follows_local_popularity():
    data=transactions([['A','B']]*50+[['C']]*100,countries=['X']*50+['Y']*100)
    model=MarketModel(data,'2020-02-01',fit_community=False)
    rec=model.recommend('X',2,'greedy_local')
    assert rec.product_id.tolist()==['A','B']
    assert rec.marginal_gain.tolist()==[1,0]
    assert rec.iloc[1].fallback_reason=='Local popularity fill'
