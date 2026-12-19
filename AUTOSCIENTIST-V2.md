# FirmwareMedic AI — AutoScientist V2 evaluation

## What changed

The second Adaption experiment used a policy-contrast source dataset of 1,500 synthetic examples (800 prior examples and 700 new contrast examples). The source examples explicitly enumerate the 14 permitted diagnostic labels and their severity/action mappings. All source completions pass the structural checks; an exact input-overlap audit against existing evaluation sets found zero matches. Adaptive Data reported 9.0 → 9.1 quality (+1.1% relative), grade B → A and percentile 43.9 → 57.7. Its Visualize analysis examined changed diagnoses, including unknown-to-timeout transitions. These are dataset-quality observations, not validation of semantic accuracy.

AutoScientist V2 completed SFT/LoRA using Qwen3.5-4B, rank 32, alpha 64, two epochs, batch size 8 and learning rate 1e-5 (recorded final recipe). Its dashboard reported 61.7% adapted-model preference share (versus V1's 58.8% on a different dataset). Both dataset construction and the final recipe changed, so neither the preference nor benchmark gain can be attributed solely to either intervention.

![V2 platform quality](evidence/adaption-v2-quality.png)

![V2 platform preference shares (rounded)](evidence/autoscientist-v2-win-rate.png)

[Visualize: diagnosis transitions](evidence/adaption-v2-diagnosis-transitions.png)

## Independent compatibility evaluation

Each suite consists of 84 synthetic cases, six per class, organized into 42 contrast pairs. The fresh suite was not used for training; its exact prompt hashes are disjoint from the frozen suite. Both exported adapters were checked against their SHA-256 hashes and all 256 LoRA tensors were verified in the evaluation loader. They were evaluated on the same pinned public Qwen/Qwen3.5-4B revision, using NF4 double quantization, FP16 compute, greedy decoding and the same policy prompt. The fresh comparison used the same Kaggle notebook, while the frozen V1 results were collected in a prior runtime. The original Together-hosted base revision is unknown; results are compatibility evaluations, not exact reproductions of Adaption-hosted inference.

### Fresh holdout (84 cases)

| Metric | AutoScientist V1 | AutoScientist V2 |
|---|---:|---:|
| Diagnosis accuracy | 45/84 (53.57%) | **66/84 (78.57%)** |
| Exact response accuracy | 42/84 (50.00%) | **59/84 (70.24%)** |
| Structural contract pass | 62/84 (73.81%) | **76/84 (90.48%)** |
| Contrast pair accuracy | 13/42 (30.95%) | **26/42 (61.90%)** |
| Macro F1 | 0.569 | **0.774** |

Diagnosis accuracy increased by **25.00 percentage points**: V2 was correct on 25 cases V1 missed, while V1 was correct on four cases V2 missed.

### Frozen holdout (84 cases)

| Metric | AutoScientist V1 | AutoScientist V2 |
|---|---:|---:|
| Diagnosis accuracy | 48/84 (57.14%) | **57/84 (67.86%)** |
| Exact response accuracy | 44/84 (52.38%) | **55/84 (65.48%)** |
| Structural contract pass | 61/84 (72.62%) | **76/84 (90.48%)** |
| Contrast pair accuracy | 12/42 (28.57%) | **20/42 (47.62%)** |
| Macro F1 | 0.594 | **0.669** |

Diagnosis accuracy increased by **10.71 percentage points**.

The independently trained Colab QLoRA adapter remains the public reference release: 75/84 diagnosis and exact-response accuracy (89.29%) and 84/84 structural compliance on the frozen suite. It has not been evaluated on the fresh suite. These are independent QLoRA results, not AutoScientist results.

## Limitations and release status

V2 correctly identified zero of six rollback cases on the fresh suite; network and timeout diagnoses are also weak. Eight V2 outputs per suite contain invalid diagnosis labels. Structural compliance is not semantic correctness. All tests use synthetic traces, no proprietary logs; no production safety or generalization claim is made. The system is advisory and requires engineering review.

The AutoScientist adapter exports and blind test prompts/answer keys remain private; the public Hugging Face and Kaggle model links refer to the separately trained QLoRA reference. Aggregate statistics, evaluation settings and adapter fingerprints are in [autoscientist-v2-evaluation-summary.json](autoscientist-v2-evaluation-summary.json).
