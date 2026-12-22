# UIT W2 · adjudicated development results

The 50 queries and rankings match the [first round](w4_dev_first_round.md). Six queries account for all [16 grade changes](../../data/eval/w2_dev_adjudicated/changes.tsv). The assessment includes 906 zeros, 181 partial grades and 48 direct answers.

| System | First nDCG@10 | Adjudicated nDCG@10 | Change | Direct at 1 | Direct by 10 |
|---|---:|---:|---:|---:|---:|
| S0 | 0.0971 | 0.0986 | +0.0015 | 1/26 | 9/26 |
| S1 | 0.3785 | 0.3789 | +0.0004 | 11/26 | 20/26 |
| S2 | 0.4683 | 0.4762 | +0.0079 | 13/26 | 25/26 |
| S4 | 0.4545 | 0.4486 | -0.0059 | 10/26 | 22/26 |

## Mean metrics by query style

| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| All | 50 | S0 | 0.0986 | 0.1555 | 0.0760 | 0.0869 | 0.1115 | 0.0657 |
| All | 50 | S1 | 0.3789 | 0.4974 | 0.2960 | 0.4086 | 0.5512 | 0.2976 |
| All | 50 | S2 | 0.4762 | 0.5982 | 0.3440 | 0.5163 | 0.7415 | 0.4017 |
| All | 50 | S4 | 0.4486 | 0.5267 | 0.3880 | 0.5136 | 0.6943 | 0.4241 |
| K | 8 | S0 | 0.1457 | 0.2429 | 0.1750 | 0.1673 | 0.3215 | 0.1019 |
| K | 8 | S1 | 0.4860 | 0.7500 | 0.4000 | 0.4010 | 0.5312 | 0.3344 |
| K | 8 | S2 | 0.6356 | 0.7812 | 0.6250 | 0.5870 | 0.7669 | 0.5502 |
| K | 8 | S4 | 0.5936 | 0.6250 | 0.5750 | 0.6368 | 0.8750 | 0.5711 |
| Q | 10 | S0 | 0.0914 | 0.2333 | 0.1000 | 0.0611 | 0.0611 | 0.0500 |
| Q | 10 | S1 | 0.3617 | 0.5558 | 0.3600 | 0.4178 | 0.6111 | 0.2954 |
| Q | 10 | S2 | 0.3735 | 0.5685 | 0.3000 | 0.4844 | 0.9356 | 0.3892 |
| Q | 10 | S4 | 0.6441 | 0.8625 | 0.6200 | 0.7367 | 1.0000 | 0.6465 |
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

![Dev precision–recall and style comparison](w4_dev_adjudicated.png)

## Paired comparisons

Each row compares the system with the preceding row. Mean intervals resample queries. Difference intervals resample the paired query differences. Two-sided paired randomization uses unadjusted p-values. Both procedures use 10,000 draws and seed 0.

| System | Mean nDCG@10, 95% bootstrap CI | Difference, 95% bootstrap CI | p |
|---|---|---:|---:|
| S0 | 0.0986 [0.0447, 0.1617] | — | — |
| S1 | 0.3789 [0.2889, 0.4693] | +0.2804 [+0.1996, +0.3649] | 0.00010 |
| S2 | 0.4762 [0.3863, 0.5651] | +0.0972 [+0.0280, +0.1735] | 0.01230 |
| S4 | 0.4486 [0.3454, 0.5555] | -0.0275 [-0.1257, +0.0724] | 0.59464 |


Expanding the original pool changed both retrieved gains and the ideal ranking. Unjudged documents below rank ten still limit MAP and R@100.

See the [evaluation protocol](../../docs/report_evaluation_section.md) and [error analysis](../../docs/report_error_analysis.md).
