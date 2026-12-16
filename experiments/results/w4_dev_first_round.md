# W2 dev evaluation with expanded first-round judgments

Provisional results before independent adjudication. The rankings are fixed across both columns. Coverage counts judged pairs among returned top-ten hits, pooled across queries. Empty rankings have no hits in this denominator.

| System | Empty / 50 | Coverage, 756 | Coverage, 1,141 | Old nDCG@10 | New nDCG@10 | Change |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 23 | 116/121 | 121/121 | 0.1155 | 0.0971 | -0.0183 |
| S1 | 0 | 491/500 | 500/500 | 0.4208 | 0.3585 | -0.0623 |
| S2 | 0 | 495/500 | 500/500 | 0.5281 | 0.4486 | -0.0795 |
| S4 | 0 | 128/500 | 500/500 | 0.3629 | 0.4783 | +0.1153 |

## Mean metrics by query style

| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| All | 50 | S0 | 0.0971 | 0.1455 | 0.0760 | 0.0913 | 0.1160 | 0.0656 |
| All | 50 | S1 | 0.3585 | 0.4774 | 0.2800 | 0.3861 | 0.5559 | 0.2798 |
| All | 50 | S2 | 0.4486 | 0.5815 | 0.3160 | 0.4889 | 0.7473 | 0.3743 |
| All | 50 | S4 | 0.4783 | 0.5508 | 0.4120 | 0.5439 | 0.7143 | 0.4455 |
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
| T | 8 | S0 | 0.2312 | 0.3125 | 0.1500 | 0.1741 | 0.1741 | 0.1209 |
| T | 8 | S1 | 0.6040 | 0.7188 | 0.4250 | 0.6330 | 0.8750 | 0.4711 |
| T | 8 | S2 | 0.5554 | 0.7188 | 0.3750 | 0.5299 | 0.8750 | 0.4366 |
| T | 8 | S4 | 0.5494 | 0.6458 | 0.4750 | 0.6438 | 0.8750 | 0.4974 |
| A | 7 | S0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| A | 7 | S1 | 0.1219 | 0.2857 | 0.2000 | 0.1325 | 0.3026 | 0.1428 |
| A | 7 | S2 | 0.6223 | 0.8571 | 0.4000 | 0.4693 | 0.7857 | 0.4536 |
| A | 7 | S4 | 0.8960 | 0.9286 | 0.6571 | 0.9597 | 1.0000 | 0.8209 |
| X | 7 | S0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0952 | 0.0074 |
| X | 7 | S2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.1429 | 0.0158 |
| X | 7 | S4 | 0.1411 | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1369 |

![Dev precision–recall and style comparison](w4_dev_curves.png)

## Paired comparisons

Each row compares the system with the preceding row. Mean intervals resample queries. Difference intervals resample the paired query differences. Two-sided paired randomization uses unadjusted p-values. Both procedures use 10,000 draws and seed 0.

| System | Mean nDCG@10, 95% bootstrap CI | Difference, 95% bootstrap CI | p |
|---|---|---:|---:|
| S0 | 0.0971 [0.0435, 0.1599] | — | — |
| S1 | 0.3585 [0.2711, 0.4481] | +0.2614 [+0.1851, +0.3399] | 0.00010 |
| S2 | 0.4486 [0.3599, 0.5366] | +0.0901 [+0.0192, +0.1668] | 0.02510 |
| S4 | 0.4783 [0.3704, 0.5873] | +0.0296 [-0.0786, +0.1433] | 0.62044 |

Completing the pool changes both the gains of retrieved documents and the ideal ranking used to normalize them. The score change measures sensitivity to judgments. Documents below rank ten can still be unjudged, especially for MAP and R@100.
