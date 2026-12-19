# FirmwareMedic AI
Evidence-based diagnosis of over-the-air firmware update outcomes.

FirmwareMedic uses a compact Qwen3.5-4B model to identify the observed blocking condition in numbered synthetic firmware logs. It returns a constrained JSON diagnosis, policy-defined severity, recommended diagnostic check and evidence line numbers. A separate contract gate checks output validity and escalates unsupported or critical responses to human review; it never executes device actions.

## Architecture
Numbered logs → Qwen + QLoRA adapter → structured JSON → contract checks → human-reviewed advisory.

## Experiments
- 2,200 synthetic training examples, 250 validation records and 84 frozen holdout prompts.
- Original Qwen: 43/84 diagnoses correct, 20/84 exact responses, macro F1 0.4338.
- Adaptive Data: reported dataset quality score 7.0 → 8.5; enhanced completions were audited and excluded from training because many violated the target taxonomy.
- Fine-tuned QLoRA: 75/84 correct diagnoses and exact responses (89.29%), macro F1 0.8737, 33/42 contrast pairs. Matched 4-bit base: 41/84 diagnoses (48.81%), 2/84 exact responses (2.38%), macro F1 0.4424. Diagnosis gain: +40.48 percentage points. All 84 fine-tuned outputs pass the structural contract gate.
- No proprietary firmware logs, paid inference APIs or device control.

## Reproduce
One full epoch finished in 61.83 minutes including validation (138 successful optimizer updates). Validation loss fell from 0.625659 to 0.020285. Use FirmwareMedic-Train.ipynb with a compatible free GPU. It contains synthetic training and validation data only; the blind holdout is excluded. See the linked Hugging Face model card for the exact settings and results. Run the contract tests with:
```sh
python3 -m unittest discover -s tests -v
```

The offline demonstration replays recorded predictions; it is not live model inference. Final holdout gold answers remain private and are not part of the public release.

## Limitations
Synthetic logs are not independently collected customer logs. Contract conformance does not prove semantic correctness. Human engineering review is required. This is a prototype, not a production safety system.

## Release status
The independently evaluated Colab QLoRA adapter and interactive evaluation replay have been published:

- [Hugging Face — model weights and model card](https://huggingface.co/anjanbhkumar/FirmwareMedic-Qwen3.5-4B-LoRA)
- [Kaggle — model weights and documentation](https://www.kaggle.com/models/anjankumarbh/firmwaremedic-qwen3-5-4b-lora)
- [Interactive evaluation demo — Hugging Face Spaces](https://huggingface.co/spaces/anjanbhkumar/FirmwareMedic-Demo)

The separate AutoScientist run is complete; its exported adapter was evaluated independently (see below).

## Adaption experiment
Adaptive Data reported a 21.4% dataset quality gain (7.0 → 8.5). The [saved Visualize chart](evidence/adaption-diagnosis-transitions.png) showed extensive label changes (83.2% after its normalization, versus 83.47% by our independent exact-label comparison). This justified retaining the original labels for the controlled training experiment. The original labels are synthetic reference annotations, not independently proven ground truth.

### AutoScientist — completed
AutoScientist trained on the original 1,500 prompt/completion pairs without expansion (Qwen3.5-4B, SFT/LoRA, rank 16, alpha 32, two epochs, 44 updates). The voucher-covered launch displayed a cost of zero credits. Its dashboard reported 58.8% under "Gain"; the [win-rate chart](evidence/autoscientist-win-rate.png) shows rounded shares of 41% base and 59% adapted. This is a platform preference metric, not a 58.8-point diagnosis accuracy gain. [Training/validation loss](evidence/autoscientist-loss.png) reached approximately 0.00483/0.00694.

### Frozen synthetic holdout: four evaluated variants

![Diagnosis accuracy on the frozen 84-case holdout](evidence/firmwaremedic-evaluation.png)

| Metric | Original Qwen | Matched 4-bit base | AutoScientist* | Independent QLoRA |
|---|---:|---:|---:|---:|
| Diagnosis accuracy | 51.19% | 48.81% | 57.14% | **89.29%** |
| Exact response accuracy | 23.81% | 2.38% | 52.38% | **89.29%** |
| Macro F1 | 0.434 | 0.442 | 0.594 | **0.874** |
| Contrast pair accuracy | 21.43% | 19.05% | 28.57% | **78.57%** |
| Structural contract pass | 97.62% | 11.90% | 72.62% | **100%** |

*AutoScientist compatibility evaluation: the downloaded LoRA adapter was loaded on the pinned public Qwen3.5-4B base in a separate Kaggle runtime (256 tensors verified). The original Together-hosted base revision is unknown, so this is not an exact reproduction of the platform's evaluation. The 84 frozen prompts and scoring rules were shared across experiments. AutoScientist correctly diagnosed 48/84 cases and passed the structural contract on 61/84 (23 blocked). The independent Colab QLoRA adapter remains the primary model; its 89.29% is not an AutoScientist result. See [aggregate AutoScientist findings](autoscientist-evaluation-summary.json). Holdout gold labels and full prompts remain private.

## Adaption V2 — final challenge experiment

The policy-contrast AutoScientist V2 adapter achieved **78.57% diagnosis accuracy** compared with V1's 53.57% on the same fresh 84-case synthetic benchmark (+25.00 percentage points). On the original frozen holdout, V2 improved from 57.14% to 67.86%. Fresh exact-response accuracy rose from 50.00% to 70.24%; structural contract pass rate rose from 73.81% to 90.48%. The platform reported 61.7% adapted-model preference share, distinct from held-out accuracy.

The public model weights remain the independent QLoRA adapter (89.29% diagnosis accuracy on the frozen suite). The AutoScientist exports remain private pending release clarification. See the [V2 evaluation report, methodology, charts and limitations](AUTOSCIENTIST-V2.md) and [aggregate results](autoscientist-v2-evaluation-summary.json). V2 has significant rollback failure cases and is not production-ready.

## License and attribution
Project-authored code and synthetic examples are released under Apache-2.0. The [Qwen3.5-4B base model](https://huggingface.co/Qwen/Qwen3.5-4B) has its own Apache-2.0 license; no base weights are included in this repository. The chart is generated by Adaption Visualize; platform names and trademarks remain their respective owners’ property.
