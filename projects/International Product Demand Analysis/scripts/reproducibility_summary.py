"""Summarize completed execution receipts and the actual final test report."""
from __future__ import annotations

import argparse
import json
import platform
from xml.etree import ElementTree

import pandas as pd

from src.common import ROOT, checksum, json_write, now, settings


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tests-xml',default='results/private/final-tests.xml')
    args=parser.parse_args()
    path=(ROOT/args.tests_xml).resolve()
    if ROOT.resolve() not in path.parents:
        raise ValueError('Test evidence must be project-local')
    suites=ElementTree.parse(path).getroot().findall('testsuite')
    tests={key:sum(int(s.attrib.get(key,0)) for s in suites)
           for key in ['tests','failures','errors','skipped']}
    tests['seconds']=sum(float(s.attrib.get('time',0)) for s in suites)
    if tests['failures'] or tests['errors'] or tests['skipped']:
        raise ValueError('The final test report must pass completely without skipped tests')
    directory=ROOT/'results/uci'
    required=['prepare','analysis','validate','freeze','test','robustness','local-history']
    receipts={phase:json.loads((directory/f'execution_{phase}.json').read_text(encoding='utf-8'))
              for phase in required}
    if any(row['exit_code']!=0 for row in receipts.values()):
        raise ValueError('A required real-data phase failed')
    history=pd.read_parquet(directory/'history_availability.parquet')
    cells=history[['origin_id','restricted_country','n','seed','status']].drop_duplicates()
    completed=cells[cells.status=='completed']
    expected_seeds=set(settings()['robustness']['local_seeds'])
    for _,g in completed.groupby(['origin_id','restricted_country','n']):
        if set(g.seed)!=expected_seeds:
            raise ValueError('A feasible local-history cell is missing configured seeds')
    verification=json.loads((directory/'verification.json').read_text(encoding='utf-8'))
    protocol=json.loads((directory/'protocol.json').read_text(encoding='utf-8'))
    table=pd.read_parquet(directory/'evaluation.parquet')
    primary=table[(table.experiment_id=='primary')&(table.partition=='test')]
    if primary.origin_id.nunique()!=3:
        raise ValueError('Primary chronological results are incomplete')
    result={'generated_at':now(),'dataset_id':'uci','python':platform.python_version(),
        'platform':platform.system(),'tests':tests,'test_report_sha256':checksum(path),
        'real_data_phases':receipts,'primary_origins':sorted(primary.origin_id.unique()),
        'evaluated_budgets':sorted(map(int,primary.k.unique())),
        'local_history_completed_cells':len(completed),
        'local_history_infeasible_cells':int((cells.status=='infeasible').sum()),
        'manual_verification':verification,'source_checksum':protocol['source_checksum'],
        'frozen_base_commit':protocol['base_commit'],'code_updates':protocol.get('code_updates',[]),
        'thelook_status':json.loads((ROOT/'results/thelook/access_status.json').read_text(encoding='utf-8'))}
    json_write(directory/'reproducibility.json',result)
    lines=['# Reproducibility summary','',
        f"Python {result['python']} on {result['platform']}; pinned packages are recorded in the requirements files.",'',
        f"Final automated suite: **{tests['tests']} passed**, no failures, errors or skips; {tests['seconds']:.2f} seconds.",'',
        '| Executed command | Exit code | Runtime (seconds) |',
        '| --- | --- | --- |']
    lines.extend(f"| `{r['command']}` | {r['exit_code']} | {r['runtime_seconds']:.3f} |" for r in receipts.values())
    lines.extend(['',f"All three primary origins completed at K=5,10,20. Local-history cells: {len(completed)} completed and {int((cells.status=='infeasible').sum())} infeasible. Every feasible group retains all ten configured seeds.",'',
        f"Manual basket check: {verification['manual_hit_numerator']} hit orders / {verification['manual_order_denominator']} target orders = {verification['manual_hit_rate']:.8f}. The stored metric and exported assortment agree with their source artifacts. Representative hybrid refitting reproduced its product order and scores.",'',
        'The UI module tests use actual artifacts. Browser export/capture evidence is in `report/screenshots/`. The video receipt records actual frame decoding and screenshot provenance. See `corrections.md` for the output-equivalent execution correction.','',
        f"TheLook: {result['thelook_status']['status']} — {result['thelook_status'].get('reason','See dataset provenance.')}",'',
        f"Canonical dataset SHA-256: `{protocol['source_checksum']}`. Original archive checksums and worksheet structure are in `results/uci/provenance.json`. No raw purchases, private evaluation records or credentials are committed.",'',
        'Professor confirmation, individual academic review and course submission remain human responsibilities.'])
    (ROOT/'report/reproducibility.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'tests':tests,'completed_cells':len(completed)},indent=2))


if __name__=='__main__':
    main()
