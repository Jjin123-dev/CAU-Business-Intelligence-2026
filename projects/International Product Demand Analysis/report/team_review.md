# Team review handoff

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
