# Team review handoff

The final specification records the review domains below. These are completed components to inspect, not implementation assignments. No individual contribution or academic approval is inferred.

| Existing owner | Components to inspect | Evidence and commands |
| --- | --- | --- |
| JaeHakJin | `src/common.py`, `config/`, `src/strategy/`, `src/artifacts.py`, integrated `dashboard/` | `selection.parquet`, frozen protocol, artifact manifest; `python -m pytest tests/test_evaluation.py tests/test_artifacts.py` |
| Roni | `src/data/`, `src/analytics/demand.py`, `market_similarity.py`, acquisition/extraction scripts | `data_quality.json`, `local_validation.json`, `provenance.json`, market profiles, executed data/demand notebooks; `python -m scripts.prepare_data --help`, `python -m pytest tests/test_data.py tests/test_demand.py` |
| 배수홍 | `src/recommendations/models.py`: local/hybrid/community/CF/greedy/transfer | `recommendations.parquet`, community diagnostics/composition, history sensitivity, executed behavioral notebook; `python -m pytest tests/test_methods.py` |
| Deividas | `src/evaluation/`, global baseline, chronological runs and uncertainty | `revision_summary.parquet`, policy regret, paired uncertainty, full grids and run receipts; `python -m pytest tests/test_evaluation.py` |
| 에이데다소이 | `src/analytics/associations.py`, `dashboard/`, `scripts/build_report.py`, notebooks/report/slides/demo | Association/future-rule evaluation, dashboard tests, CSV export, `report/results_presentation.pptx`, `report/demo_script.md`; `python -m pytest tests/test_dashboard.py` |

## Development disclosure

Codex assistance generated and tested project code and research materials. The named team members retain responsibility for understanding, independently checking and accurately describing their own contributions. Generated summaries read actual aggregate results; deterministic test fixtures are separate from research data. Review of the report, slide narration and statistical interpretation remains an academic responsibility.
