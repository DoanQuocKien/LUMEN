# UIT W2 development evaluation · revised 50 queries

The revised pool covers all 1,124 distinct top-ten pairs and retains 11 earlier judgments. B approved all 43 AI-assisted replacement grades in the 1,135 first-round judgments. For the subsequent review of 240 pairs, see [adjudicated results](w4_dev_adjudicated.md).

Of 50 queries, 26 have a direct answer, 14 have only partial evidence and 10 have no positive judgment. Direct hits below require grade 2. The denominator is the set of queries with a known direct answer.

| System | Empty / 50 | Judged top ten | Direct at 1 | Direct by 10 | Original 1,141 nDCG@10 | Revised 1,135 nDCG@10 | Change |
|---|---:|---:|---:|---:|---:|---:|---:|
| S0 | 25 | 119/119 | 1/26 | 8/26 | 0.0971 | 0.0971 | +0.0000 |
| S1 | 0 | 500/500 | 11/26 | 20/26 | 0.3585 | 0.3785 | +0.0200 |
| S2 | 0 | 500/500 | 13/26 | 25/26 | 0.4486 | 0.4683 | +0.0197 |
| S4 | 0 | 500/500 | 10/26 | 22/26 | 0.4783 | 0.4545 | -0.0237 |

## Contribution of the revised questions

The other 48 queries retain their judgments and ranks. Each change below contributes one fiftieth of its value to the macro average. The systems themselves did not change.

| Original → revision | System | Original nDCG@10 | Revised nDCG@10 | Contribution to mean |
|---|---|---:|---:|---:|
| D040 → D040_v2 | S0 | 0.0000 | 0.0000 | +0.0000 |
| D040 → D040_v2 | S1 | 0.0000 | 1.0000 | +0.0200 |
| D040 → D040_v2 | S2 | 0.0000 | 0.9832 | +0.0197 |
| D040 → D040_v2 | S4 | 0.9753 | 0.7766 | -0.0040 |
| D048 → D048_v3 | S0 | 0.0000 | 0.0000 | +0.0000 |
| D048 → D048_v3 | S1 | 0.0000 | 0.0000 | +0.0000 |
| D048 → D048_v3 | S2 | 0.0000 | 0.0000 | +0.0000 |
| D048 → D048_v3 | S4 | 0.9877 | 0.0000 | -0.0198 |

## Mean metrics by query style

| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| All | 50 | S0 | 0.0971 | 0.1455 | 0.0760 | 0.0913 | 0.1160 | 0.0656 |
| All | 50 | S1 | 0.3785 | 0.4974 | 0.2920 | 0.4061 | 0.5526 | 0.2980 |
| All | 50 | S2 | 0.4683 | 0.6015 | 0.3280 | 0.5089 | 0.7373 | 0.3900 |
| All | 50 | S4 | 0.4545 | 0.5308 | 0.3880 | 0.5239 | 0.6943 | 0.4251 |
| K | 8 | S0 | 0.1240 | 0.1804 | 0.1500 | 0.1814 | 0.3355 | 0.0878 |
| K | 8 | S1 | 0.4761 | 0.7500 | 0.3750 | 0.4072 | 0.5193 | 0.3333 |
| K | 8 | S2 | 0.6029 | 0.7812 | 0.5500 | 0.5730 | 0.7467 | 0.4984 |
| K | 8 | S4 | 0.6096 | 0.6250 | 0.5750 | 0.6823 | 0.8750 | 0.5713 |
| Q | 10 | S0 | 0.1015 | 0.2333 | 0.1200 | 0.0722 | 0.0722 | 0.0611 |
| Q | 10 | S1 | 0.3674 | 0.5558 | 0.3600 | 0.4006 | 0.6272 | 0.2981 |
| Q | 10 | S2 | 0.3602 | 0.5851 | 0.2800 | 0.4589 | 0.9306 | 0.3721 |
| Q | 10 | S4 | 0.6607 | 0.8833 | 0.6200 | 0.7517 | 1.0000 | 0.6515 |
| N | 10 | S0 | 0.1000 | 0.1000 | 0.0200 | 0.1000 | 0.1000 | 0.1000 |
| N | 10 | S1 | 0.4757 | 0.4560 | 0.2600 | 0.6050 | 0.7583 | 0.3521 |
| N | 10 | S2 | 0.5207 | 0.5226 | 0.2800 | 0.7750 | 0.8583 | 0.4228 |
| N | 10 | S4 | 0.0774 | 0.1042 | 0.0400 | 0.1350 | 0.3717 | 0.0509 |
| T | 9 | S0 | 0.2055 | 0.2778 | 0.1333 | 0.1548 | 0.1548 | 0.1075 |
| T | 9 | S1 | 0.6480 | 0.7500 | 0.4444 | 0.6738 | 0.8889 | 0.5299 |
| T | 9 | S2 | 0.6029 | 0.7500 | 0.4000 | 0.5821 | 0.8889 | 0.4900 |
| T | 9 | S4 | 0.5746 | 0.6852 | 0.4667 | 0.6833 | 0.8889 | 0.5301 |
| A | 6 | S0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| A | 6 | S1 | 0.1422 | 0.3333 | 0.2333 | 0.1545 | 0.2697 | 0.1603 |
| A | 6 | S2 | 0.7260 | 1.0000 | 0.4667 | 0.5475 | 0.8333 | 0.5258 |
| A | 6 | S4 | 0.8828 | 0.9167 | 0.6667 | 0.9530 | 1.0000 | 0.8153 |
| X | 7 | S0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S4 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

![Dev precision–recall and style comparison](w4_dev_curves.png)

## Paired comparisons

Each row compares the system with the preceding row. Mean intervals resample queries. Difference intervals resample the paired query differences. Two-sided paired randomization uses unadjusted p-values. Both procedures use 10,000 draws and seed 0.

| System | Mean nDCG@10, 95% bootstrap CI | Difference, 95% bootstrap CI | p |
|---|---|---:|---:|
| S0 | 0.0971 [0.0435, 0.1599] | — | — |
| S1 | 0.3785 [0.2879, 0.4690] | +0.2814 [+0.2021, +0.3651] | 0.00010 |
| S2 | 0.4683 [0.3795, 0.5566] | +0.0898 [+0.0189, +0.1668] | 0.02520 |
| S4 | 0.4545 [0.3504, 0.5615] | -0.0138 [-0.1122, +0.0863] | 0.78792 |

## Historical comparison on the original questions

Only the labels change in this comparison. Both columns use the original D040 and D048. Coverage counts judged pairs among returned top-ten hits. Empty rankings contribute no hits to that denominator.

| System | Empty / 50 | Coverage, 756 | Coverage, 1,141 | Old nDCG@10 | New nDCG@10 | Change |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 23 | 116/121 | 121/121 | 0.1155 | 0.0971 | -0.0183 |
| S1 | 0 | 491/500 | 500/500 | 0.4208 | 0.3585 | -0.0623 |
| S2 | 0 | 495/500 | 500/500 | 0.5281 | 0.4486 | -0.0795 |
| S4 | 0 | 128/500 | 500/500 | 0.3629 | 0.4783 | +0.1153 |

Expanding the original pool changed both retrieved gains and the ideal ranking. Unjudged documents below rank ten still limit MAP and R@100.

See the [evaluation protocol](../../docs/report_evaluation_section.md) and [error analysis](../../docs/report_error_analysis.md).
