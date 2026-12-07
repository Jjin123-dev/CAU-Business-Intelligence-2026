"""Exact ranking-prefix preservation across streamed rule-publication batches."""
import json

import pandas as pd
import pytest

import scripts.build_dashboard_artifacts as publisher
from src.common import checksum


def test_rule_publication_preserves_every_anchor_and_exact_top30(tmp_path,monkeypatch):
    directory=tmp_path/'results/fixture'
    directory.mkdir(parents=True)
    rows=[]
    for origin in ('F-1','F-2'):
        for country in ('X','Y'):
            for i in range(50):
                rows.append({'dataset_id':'fixture','origin_id':origin,'country':country,
                    'antecedent':'A','consequent':f'P{i:02d}','confidence':i/100,
                    'lift':2.,'copurchase_count':10})
    rows.append({'dataset_id':'fixture','origin_id':'F-1','country':'X','antecedent':'B',
                 'consequent':'Z','confidence':.1,'lift':2.,'copurchase_count':10})
    path=directory/'associations.parquet'
    pd.DataFrame(rows).to_parquet(path,index=False)
    original_hash=checksum(path)
    real_reader=publisher.pq.ParquetFile
    class SmallBatches:
        def __init__(self,path):
            self.file=real_reader(path)
            self.metadata=self.file.metadata
        def iter_batches(self,batch_size):
            return self.file.iter_batches(batch_size=7)
    monkeypatch.setattr(publisher,'ROOT',tmp_path)
    monkeypatch.setattr(publisher.pq,'ParquetFile',SmallBatches)
    publisher.compact_associations(directory)
    result=pd.read_parquet(path)
    assert len(result)==121
    for _,group in result[result.antecedent=='A'].groupby(['origin_id','country']):
        assert group.consequent.tolist()==[f'P{i:02d}' for i in range(49,19,-1)]
    assert result[result.antecedent=='B'].consequent.tolist()==['Z']
    private=tmp_path/'results/private/fixture/associations_full.parquet'
    assert checksum(private)==original_hash
    receipt=json.loads((directory/'rule_publication.json').read_text(encoding='utf-8'))
    assert receipt['full_rows']==201 and receipt['published_rows']==121
    assert receipt['anchor_contexts']==5
    assert not receipt['evaluation_changed']
    public_hash=checksum(path)
    publisher.compact_associations(directory)
    assert checksum(path)==public_hash


def history_fixture():
    rows=[]
    for seed,values in [(42,{'global':.25,'local':.75,'hybrid':.5}),
                        (43,{'global':.5,'local':.5,'hybrid':.75})]:
        for method,value in values.items():
            rows.append({'dataset_id':'fixture','config_id':'fixture-config','origin_id':'F-1',
                'country':'X','n':50,'seed':seed,'k':10,'metric':'hit_rate','status':'completed',
                'cohort_id':'operational','method':method,'value':value,'denominator':4})
    return pd.DataFrame(rows)


def test_history_gain_means_and_seed_variability_are_paired():
    frame=history_fixture()
    paired,summary=publisher.history_gain_tables(frame)
    assert paired[paired.method=='local'].gain_pp.tolist()==[50,0]
    local=summary[summary.method=='local'].iloc[0]
    assert local.mean_gain_pp==25
    assert local.std_gain_pp==pytest.approx(35.3553390593)
    assert local.minimum_gain_pp==0 and local.maximum_gain_pp==50
    hybrid=summary[summary.method=='hybrid'].iloc[0]
    assert hybrid.mean_gain_pp==25 and hybrid.std_gain_pp==0
    assert summary.seed_count.eq(2).all() and summary.defined_seed_count.eq(2).all()
    frame.loc[frame.method=='local','denominator']=5
    with pytest.raises(ValueError,match='denominators differ'):
        publisher.history_gain_tables(frame)
    mismatched=history_fixture()
    mismatched.loc[mismatched.method=='local','config_id']='different-config'
    with pytest.raises(ValueError,match='denominators differ'):
        publisher.history_gain_tables(mismatched)


def test_history_gain_is_undefined_without_future_orders():
    frame=history_fixture()
    frame['value']=float('nan')
    frame['denominator']=0
    paired,summary=publisher.history_gain_tables(frame)
    assert paired.gain_pp.isna().all()
    assert summary.mean_gain_pp.isna().all()
    assert summary.defined_seed_count.eq(0).all()
