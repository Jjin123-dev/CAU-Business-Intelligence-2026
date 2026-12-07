# Reproducibility summary

Python 3.12.10 on Windows; pinned packages are recorded in the requirements files.

Final automated suite: **121 passed**, no failures, errors or skips; 19.55 seconds.

| Executed command | Exit code | Runtime (seconds) |
| --- | --- | --- |
| `python -m scripts.prepare_data --dataset uci` | 0 | 88.694 |
| `python -m scripts.run_analysis --dataset uci` | 0 | 32.228 |
| `python -m scripts.run_evaluation --dataset uci --phase validate` | 0 | 665.907 |
| `python -m scripts.run_evaluation --dataset uci --phase freeze` | 0 | 0.106 |
| `python -m scripts.run_evaluation --dataset uci --phase test` | 0 | 760.177 |
| `python -m scripts.run_evaluation --dataset uci --phase robustness` | 0 | 1166.889 |
| `python -m scripts.run_evaluation --dataset uci --phase local-history --workers 3` | 0 | 4925.385 |

All three primary origins completed at K=5,10,20. Local-history cells: 640 completed and 5610 infeasible. Every feasible group retains all ten configured seeds.

Manual basket check: 19 hit orders / 46 target orders = 0.41304348. The stored metric and exported assortment agree with their source artifacts. Representative hybrid refitting reproduced its product order and scores.

The UI module tests use actual artifacts. Browser export/capture evidence is in `report/screenshots/`. The video receipt records actual frame decoding and screenshot provenance. See `corrections.md` for the output-equivalent execution correction.

TheLook: blocked — Your default credentials were not found. To set up Application Default Credentials, see https://cloud.google.com/docs/authentication/external/set-up-adc for more information.

Canonical dataset SHA-256: `4a26e5a2ce3a680aaaabb292ad5f81313e69a43a938b3cc47ca51306191beafa`. Original archive checksums and worksheet structure are in `results/uci/provenance.json`. No raw purchases, private evaluation records or credentials are committed.

Professor confirmation, individual academic review and course submission remain human responsibilities.
