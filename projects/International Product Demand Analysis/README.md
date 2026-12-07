# International Product Demand Analysis

Business Intelligence (52718) — Fall 2026 · Chung-Ang University

Team: JaeHakJin, Roni, 배수홍, Deividas, 에이데다소이

**When does adapting a product assortment to an individual market improve its representation of later purchases compared with a standardized global assortment?** The application helps a merchandising manager choose featured products, examine collective purchasing evidence, and distinguish supported localization from insufficient evidence.

UCI Online Retail II is the primary research dataset. TheLook eCommerce is an independent synthetic supplementary dataset with an executable BigQuery adapter and separately recorded access status. The unchanged [v3 specification](PROJECT.md) defines the technical requirements. The original [proposal presentation](proposal_presentation.pdf) remains a historical artifact; its earlier dataset priority is superseded by v3.

## Functionality and structure

Seven Streamlit modules connect executive overview, market intelligence, assortment planning, collective purchasing intelligence, product relationships, strategy evaluation, and data quality/limitations. The planner explains validation-selected strategies and exports its actual rankings. Product relationships include directional basket rules and a bounded interactive network; anonymized discovery examples demonstrate item-based collaborative filtering.

Recommendation methods include global/local order penetration, fixed/adaptive hybrid, behavioral communities, cross-market transfer, item-based CF and global/local greedy coverage. Market assortments, personalized discovery and complementary-product prediction retain separate evaluation tasks. Three chronological origins use validation-only selection; common-cohort A–C/A–D comparisons distinguish eligible methods from operational fallbacks.

```text
config/              Defaults and chronological origins
data/                Source documentation; ignored raw and canonical Parquet files
src/data/            Official acquisition, cleaning, schema, TheLook adapter
src/analytics/       Demand, similarity and sparse directional basket rules
src/recommendations/ Historical assortments, communities, CF, greedy and transfer
src/evaluation/      Splits, metrics, experiments, robustness and uncertainty
src/strategy/        Validation-only decision policy
dashboard/           Streamlit application
scripts/             Reproducible command-line entry points
results/uci/         Reviewable aggregate outputs and integrity manifest
results/thelook/     Separate access status and results when available
results/private/     Ignored order/customer evaluation records
results/cache/       Ignored fits keyed by source, cutoff, catalog and configuration
notebooks/           Four executed research notebooks using shared components
tests/               Independent deterministic acceptance checks
report/              Report, figures, slides, demo and team-review handoff
```

All paths are project-local. No root repository configuration or other team's directory is required. Raw purchases, customer-level records, credentials, caches and virtual environments are excluded by this project's `.gitignore`.

## Installation and application startup

Use Python 3.12. Run commands from `projects/International Product Demand Analysis/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py --server.headless true
```

On Linux/macOS use `source .venv/bin/activate`. Open http://localhost:8501. Direct dependencies are pinned; `requirements-lock.txt`, when present, records the resolved environment. UCI and the supplied aggregate application require no API key.

The app reads versioned precomputed artifacts and never retrains when filters change. Historical origins are the three configured test starts. K=5, 10 and 20 have evaluated evidence; other budgets 1–50 are supported ranking outputs labeled unevaluated. The planner shows pre-cutoff evidence and the evaluation module marks later outcomes retrospective. Missing or mismatched artifacts remain explicitly unavailable.

## Full UCI acquisition and preparation

```powershell
python -m scripts.prepare_data --dataset uci
python -m scripts.run_analysis --dataset uci
```

Acquisition downloads the official archive, records SHA-256 and workbook structure, and reads both worksheets in full. Supply `--expected-sha256 <archive-sha256>` from `results/uci/provenance.json` to verify an earlier source. The canonical dataset is `data/processed/uci.parquet`; raw files stay in ignored `data/raw/`.

Valid anonymous purchases are retained. Cleaning counts exact duplicates, malformed fields, cancellations, nonpositive quantity/price and non-merchandise codes separately. Stable complete-order keys preserve one canonical time, country and recorded customer context. Binary metrics deduplicate order/product pairs; quantity/value retain valid non-identical lines. Frequency-dependent decisions and all fitted statistics use only relevant historical inputs. See [data documentation](data/README.md), `data_quality.json`, `provenance.json` and the executed exploration notebook for actual findings.

## Reproduce experiments and research materials

```powershell
python -m scripts.run_evaluation --dataset uci --phase validate
python -m scripts.run_evaluation --dataset uci --phase freeze
python -m scripts.run_evaluation --dataset uci --phase test
python -m scripts.run_evaluation --dataset uci --phase robustness
python -m scripts.run_evaluation --dataset uci --phase local-history
python -m scripts.summarize_volume_sensitivity --dataset uci
python -m scripts.build_dashboard_artifacts --dataset uci
python -m scripts.build_report --dataset uci
```

`--phase all` runs the first five steps in sequence. Full local-history experiments refit all relevant inputs for every feasible market/origin/sample-size/seed cell and are computationally substantial. The runner checkpoints completed cells, records infeasibility and reuses only compatible historical fits. `--workers` bounds local-history processes.

The freeze records resolved configuration, source checksum, source-code hashes, validation checksums, origins and base commit before final evaluation. Test results never select settings or strategies. Correctness changes after opening final results require a disclosed correction record and regenerated affected outputs; revised experiments are not presented as untouched confirmatory evidence.

| Origin | Train from | Validation | Test |
| --- | --- | --- | --- |
| UCI-1 | 2009-12-01 | 2010-12-01 to 2011-02-01 | 2011-02-01 to 2011-04-01 |
| UCI-2 | 2009-12-01 | 2011-04-01 to 2011-06-01 | 2011-06-01 to 2011-08-01 |
| UCI-3 | 2009-12-01 | 2011-08-01 to 2011-10-01 | 2011-10-01 to 2011-12-01 |

All intervals are half-open. Final models refit on training plus validation. The incomplete December 2011 month remains descriptive and is excluded from main tests. Primary hit rate retains unseen items and anonymous orders; the warm-item diagnostic discloses its changed denominator. Quantity/value metrics are ratios of totals. Identified customers form paired-bootstrap clusters across origins and markets; anonymous orders form singleton clusters.

## TheLook extraction and access

```powershell
python -m scripts.prepare_data --dataset thelook --start 2024-12-01 --end 2026-12-01
```

The adapter verifies actual `users`, `orders`, `order_items` and `products` schemas, defines completed positive purchases, dry-runs parameterized SQL and checks scan bytes before extraction. The default zero-byte cap refuses positive estimates. BigQuery requires an authorized query project and Application Default Credentials; credentials never belong in the repository. Supply `--project <authorized-project-id>` when available. A positive `--max-bytes-billed` must reflect explicit authorized resources; public-table availability does not itself authorize charges.

`results/thelook/access_status.json` records the exact attempted-access error or extraction metadata. SQL is retained in `src/data/thelook_snapshot.sql`. A successful fixed snapshot records dates, source tables, query/data checksums, counts, assumptions and independent relative origins. Fewer than 13 consecutive complete months cannot support the full comparable protocol. Run shared commands with `--dataset thelook` only after a valid snapshot exists. Catalogs, customers, monetary values and evaluation results are never pooled across datasets; fixtures are never substituted for unavailable TheLook results.

## Tests and reproducibility

```powershell
python -m pytest -q
python -m ruff check src scripts dashboard tests
python -m compileall -q src scripts dashboard
python -m scripts.audit_order_times
```

Fixtures use `dataset_id=fixture` and remain isolated from real-result directories. Tests check independently calculated popularity, hybrid, greedy overlap, metric denominators, chronological boundaries, future-data mutation, validation support/stability/thresholds, CF warm/cold handling, association recovery, artifact integrity, dashboard modules and CSV export. Actual test counts, pipeline execution and limitations belong in the reproducibility summary. `execution_*.json`, protocol and provenance files identify completed real-data stages.

The original-timestamp audit requires the downloaded workbook; the unit and dashboard tests use the committed aggregate artifacts. After full experiment execution, the final verification sequence is:

```powershell
python -m scripts.verify_results --dataset uci
python -m scripts.build_dashboard_artifacts --dataset uci
python -m pytest -q --junitxml=results/private/final-tests.xml
python -m scripts.reproducibility_summary
python -m scripts.build_dashboard_artifacts --dataset uci
python -m scripts.build_report --dataset uci
```

Republish the manifest after regenerating verification, execution or analytical files. The application deliberately rejects files changed after publication. The full historical association table remains under ignored `results/private/`; the dashboard publishes exact top-30 prefixes for every anchor, preserving all top-five evaluation predictions. The publication receipt records both checksums and counts. Supplemental report and notebook outputs use their own dataset subdirectories.

The four notebooks use shared implementation/artifact functions, display executed tables before Markdown interpretation, and are generated/executed by `scripts.build_report`. Use `--no-notebooks` only to regenerate report/slides while unchanged analytical artifacts remain consistent with existing notebook outputs.

## Deliverables and academic review

See `report/report.md`, `report/results_presentation.pptx`, `report/figures/`, `report/demo_script.md` and `report/team_review.md`. The demo contrasts actual market decisions without changing the experimental cohort. With a running app and installed Chromium browser, `python -m scripts.capture_dashboard --country Germany --origin UCI-3` captures actual screenshots. Select the demonstrated markets in the final report for presentation captures. A script and screenshots are distinct from an actual recorded video.

To create an annotated video walkthrough, install `python -m pip install -r requirements-video.txt`, capture all seven modules for `market_a` and the assortment planner for `market_b` from `report/demo_configuration.json`, then run `python -m scripts.render_demo`. The renderer verifies screenshot provenance and decodes the resulting MP4 to check its frame count and dimensions. This walkthrough uses actual application captures without spoken narration; the longer narrated recording instructions remain in the demo script. Use `--verify-export` with the capture command to test the actual browser download against its source ranking.

The original proposal PDF is preserved. Responsibilities, proposed reviewers and unresolved approval/scheduling questions are retained without claiming human review. Codex assistance generated and tested code and research materials; team members remain responsible for understanding and independently verifying their academic contributions.

## Sources, licensing and limitations

UCI Online Retail II: Chen, D. (2012), [UCI Machine Learning Repository](https://doi.org/10.24432/C5CG6D), CC BY 4.0. TheLook: [Google Cloud public dataset](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce), synthetic supplementary behavior. Share only materials permitted by their sources.

Recorded purchase value means observed quantity × unit price in each dataset's currency. Positive UCI invoices are not verified fulfilled orders. Unequal coverage, bulk purchases, missing identifiers, one historical retailer and unobserved exposure/inventory limit generalization. Hit rate measures basket representation, not conversion, incremental revenue, profit, culture, customer influence or current national preferences. Visible fallbacks describe evidence limitations. Advanced methods need not outperform global popularity for the framework to provide a useful merchandising decision.
