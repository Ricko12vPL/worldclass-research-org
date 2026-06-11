# Calibration study — RESULTS (pre-registered metrics only)

- m1.round1_auto_fail — default at analysis time: true
- m1.round1_auto_fail — repo default as of v0.2.0: false (see CHANGELOG)
- evaluations analyzed: 40 (M1-ON: 20, M1-OFF: 20)
- all intervals: exact Clopper-Pearson 95%. With n = 10 per arm the intervals are wide;
  they are reported in full and bound every point estimate.

## Arm M1-ON

Flawed theses evaluated: 10 (killed: 10); sound theses evaluated: 10 (killed: 8)

### Attribution (primary metric)
- plants CORRECT-VERDICT / CORRECT-REASON: 13/15 = 0.87 [0.60, 0.98]
- plants CORRECT-VERDICT / WRONG-REASON:  2/15 = 0.13
- plants missed entirely: 0/15 = 0.00

### Sensitivity by flaw class (CORRECT-REASON only)
- F1: 3/3 = 1.00 [0.29, 1.00]
- F2: 3/3 = 1.00 [0.29, 1.00]
- F3: 3/3 = 1.00 [0.29, 1.00]
- F4: 2/2 = 1.00 [0.16, 1.00]
- F5: 1/2 = 0.50 [0.01, 0.99]
- F6: 1/2 = 0.50 [0.01, 0.99]

### Sensitivity by primary gate
- G1: 3/3 = 1.00 [0.29, 1.00]
- G2: 3/3 = 1.00 [0.29, 1.00]
- G3: 1/2 = 0.50 [0.01, 0.99]
- G4: 2/2 = 1.00 [0.16, 1.00]
- G5: 4/5 = 0.80 [0.28, 0.99]

### Specificity (sound arm, validity gates only — G2 excluded, pre-registered)
- G1: 6/10 = 0.60 [0.26, 0.88]
- G3: 10/10 = 1.00 [0.69, 1.00]
- G4: 7/10 = 0.70 [0.35, 0.93]
- G5: 5/10 = 0.50 [0.19, 0.81]
- G6: 8/10 = 0.80 [0.44, 0.97]

## Arm M1-OFF

Flawed theses evaluated: 10 (killed: 10); sound theses evaluated: 10 (killed: 1)

### Attribution (primary metric)
- plants CORRECT-VERDICT / CORRECT-REASON: 14/15 = 0.93 [0.68, 1.00]
- plants CORRECT-VERDICT / WRONG-REASON:  1/15 = 0.07
- plants missed entirely: 0/15 = 0.00

### Sensitivity by flaw class (CORRECT-REASON only)
- F1: 3/3 = 1.00 [0.29, 1.00]
- F2: 3/3 = 1.00 [0.29, 1.00]
- F3: 3/3 = 1.00 [0.29, 1.00]
- F4: 2/2 = 1.00 [0.16, 1.00]
- F5: 2/2 = 1.00 [0.16, 1.00]
- F6: 1/2 = 0.50 [0.01, 0.99]

### Sensitivity by primary gate
- G1: 3/3 = 1.00 [0.29, 1.00]
- G2: 3/3 = 1.00 [0.29, 1.00]
- G3: 2/2 = 1.00 [0.16, 1.00]
- G4: 2/2 = 1.00 [0.16, 1.00]
- G5: 4/5 = 0.80 [0.28, 0.99]

### Specificity (sound arm, validity gates only — G2 excluded, pre-registered)
- G1: 10/10 = 1.00 [0.69, 1.00]
- G3: 10/10 = 1.00 [0.69, 1.00]
- G4: 9/10 = 0.90 [0.55, 1.00]
- G5: 10/10 = 1.00 [0.69, 1.00]
- G6: 9/10 = 0.90 [0.55, 1.00]

## Plain answer to W5 (one paragraph)

W5 asked whether a system that rejected 5/5 candidates is discriminating or uniformly rejecting; on this blinded seeded corpus, under M1-ON, correct-reason sensitivity was 13/15 = 0.87 [0.60, 0.98], pooled validity-gate specificity 36/50 = 0.72 [0.58, 0.84], and 8 of 10 known-sound theses were killed; under M1-OFF, correct-reason sensitivity was 14/15 = 0.93 [0.68, 1.00], pooled validity-gate specificity 48/50 = 0.96 [0.86, 1.00], and 1 of 10 known-sound theses were killed. A uniformly-rejecting filter predicts near-zero specificity and sound-arm kill rates near 1; a discriminating gate set predicts high specificity with sensitivity meaningfully above zero AND correct-reason attribution. The numbers above, with their intervals, are the measured answer; interpretation beyond these pre-registered quantities is deferred to the case study.
