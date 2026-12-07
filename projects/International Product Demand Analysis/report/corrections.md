# Execution corrections

The original protocol was frozen against source commit `a86295c` before final evaluation. The first final-evaluation process was stopped during UCI-1 because it repeatedly recomputed the same complementary-product predictions for identical historical anchors. No final result artifact had been written or inspected.

Commit `0bad6eb` caches those fixed predictions by market, method and anchor and stops popularity fills when the requested budget is reached. It also permits the protocol to retain its original source hashes alongside explicitly recorded effective source hashes. Rankings, evaluation targets, metrics, hyperparameters, eligibility, sample sizes and seeds remain unchanged. The affected final phase was restarted. The 55 independent method, evaluation and protocol tests passed after the correction; Ruff passed.

The local-history grid evaluates market assortments and does not call association evaluation, so its already completed cells are unaffected. The exact original/effective source identities and execution note are retained in `results/uci/protocol.json` and `code_updates.json`. This is an execution correction, not a test-driven revision of the research decision rules.

Earlier data-cleaning corrections occurred before the protocol freeze and are recorded in `results/uci/preparation_notes.json`.

After the UCI outputs were inspected, commit `196293b` connected supplementary market diagnostics to the adapter's fixed initial-training reference and added a CLI check against changed frozen evaluation dates. The UCI reference remains the United Kingdom, so its predictions, metrics, sampling and model settings are unchanged. No TheLook results were produced: authentication remains blocked. Controlled fixture tests verify fixed-reference handling. The protocol records this metadata correction and its effective source identity separately from the original freeze.

Final presentation review corrected CSV prefix metadata to report the selected budget and actual row count rather than the stored top-50 budget, and clarified fallback labels in assortment comparisons and uncertainty views. Regression tests and actual browser downloads verify the displayed export. These presentation corrections do not change rankings, evaluation targets or performance values.
