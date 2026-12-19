# FirmwareMedic inference reliability gate

The gate is an optional post-generation application layer. It does not train or alter Qwen, and it never edits raw predictions or the frozen evaluator.

Flow: numbered OTA logs → Qwen/LoRA JSON → strict contract gate → advisory or human review.

- Block invalid JSON, extra/missing fields, duplicate keys, unsupported diagnosis identifiers, severity/action policy mismatches, and missing, duplicate, non-integer or out-of-range evidence references.
- Display the exact log text for each cited line for human inspection.
- Escalate inconclusive outcomes and critical rollback diagnoses to human review; all other passing responses remain advisory only. No device actions are executed.
- A structurally correct response can still be factually wrong. The gate does not verify that a cited line actually supports the diagnosis. There is no accuracy or confidence guarantee.

Unit tests use synthetic examples and deliberately demonstrate this limitation. They do not use holdout answers.

```sh
python3 -m unittest discover -s tests -v
```

After final model evaluation, compare the original baseline and selected adapter independently on contract-pass rate and blocked response counts. These are additional application metrics, not substitutes for diagnosis accuracy and full-response accuracy from score35.py. Do not tune the gate or model using the frozen holdout.

```sh
python3 guardrails.py phase35/holdout-inputs.jsonl ~/Downloads/FirmwareMedic-Qwen-finetuned-results.jsonl --out phase35/finetuned-contract-report.json
```

No new GPU runs, packages, cloud services, or API credits are required by this gate.
