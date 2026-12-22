# W3 intent classification on W2 titles

Training uses 548 weakly labeled posts. Holding out 300 human-reviewed, AI-assisted titles also excluded 9 additional posts with matching normalized titles. Accuracy was 80.33%.

| Class | Precision | Recall | F1 | Support | Predicted |
|---|---:|---:|---:|---:|---:|
| bhyt | 1.0000 | 1.0000 | 1.0000 | 11 | 11 |
| hoc_bong | 0.9167 | 0.9362 | 0.9263 | 47 | 48 |
| hoc_phi | 1.0000 | 1.0000 | 1.0000 | 13 | 13 |
| khen_thuong_ky_luat | 1.0000 | 0.9091 | 0.9524 | 44 | 40 |
| tot_nghiep | 0.9167 | 1.0000 | 0.9565 | 11 | 12 |
| thi_dang_ky | 0.9091 | 0.7407 | 0.8163 | 27 | 22 |
| chuong_trinh | 0.9565 | 0.7857 | 0.8627 | 28 | 23 |
| quy_che | 0.7083 | 0.7391 | 0.7234 | 23 | 24 |
| hoat_dong | 0.7586 | 0.4783 | 0.5867 | 46 | 29 |
| khac | 0.5256 | 0.8200 | 0.6406 | 50 | 78 |
| macro avg | 0.8692 | 0.8409 | 0.8465 | 300 | — |
| weighted avg | 0.8332 | 0.8033 | 0.8061 | 300 | — |

![Title confusion matrix and per-class F1](w3_intent_confusion.png)

## Most frequent errors

See the [error analysis](w3_intent_errors.md) for worksheet rows, comparisons with the labeling rules and the effect of the current margin cutoff on titles.

- hoat_dong → khac (21 titles)
- khac → hoat_dong (5 titles)
- chuong_trinh → quy_che (5 titles)
- thi_dang_ky → khac (5 titles)

Reviewers saw the weak labels, so the reference set may retain rule bias. A title-level score cannot establish whether the S7 boost helps short queries. Compare the same S6 candidates with metadata fixed and intent weight set to 0 and 0.1 on dev.
