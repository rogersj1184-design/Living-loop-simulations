# Test 15 PART B results (auto-generated): self-tracking x loop, onset ages, tracking-strength dial

Loop levels: open g=0; mid g=3.7d (0.111/0.222/0.370); closed(full) g=0.5. Self-tracking = drift estimate used to anticipate; beta=1 'on'.

## 1. The 2x2 factorial (loop x self-tracking from conception), per harshness. Cell means of L / alive / error / recovered
| harshness | open, off | open, tracking | closed, off | closed, tracking |
|---|---|---|---|---|
| mild | L 0.000 / alive 0.00 / E 0.973 / rec 0.00 | L 0.300 / alive 0.66 / E 0.462 / rec 0.03 | L 0.952 / alive 1.00 / E 0.072 / rec 1.00 | L 0.983 / alive 1.00 / E 0.026 / rec 1.00 |
| medium | L 0.000 / alive 0.00 / E 0.987 / rec 0.00 | L 0.000 / alive 0.00 / E 0.972 / rec 0.00 | L 0.789 / alive 0.88 / E 0.215 / rec 0.86 | L 0.889 / alive 0.91 / E 0.095 / rec 0.91 |
| harsh | L 0.000 / alive 0.00 / E 0.993 / rec 0.00 | L 0.000 / alive 0.00 / E 0.990 / rec 0.00 | L 0.000 / alive 0.00 / E 0.957 / rec 0.00 | L 0.000 / alive 0.00 / E 0.949 / rec 0.00 |

### Main effects and interaction (creature-level bootstrap 2000, same indices in all cells; effect 'present' if the CI excludes 0)
| harshness | outcome | loop main effect | tracking main effect | interaction (tracking effect closed - tracking effect open) |
|---|---|---|---|---|
| mild | live | +0.817 [+0.807, +0.826] | +0.166 [+0.156, +0.175] | -0.269 [-0.289, -0.251] |
| mild | alive | +0.668 [+0.648, +0.688] | +0.332 [+0.312, +0.352] | -0.664 [-0.704, -0.624] |
| mild | surv | +0.570 [+0.559, +0.582] | +0.390 [+0.378, +0.402] | -0.781 [-0.803, -0.757] |
| mild | err | -0.668 [-0.676, -0.661] | -0.279 [-0.286, -0.271] | +0.465 [+0.449, +0.480] |
| mild | rec | +0.986 [+0.978, +0.993] | +0.014 [+0.007, +0.022] | -0.028 [-0.044, -0.014] |
| medium | live | +0.839 [+0.815, +0.863] | +0.050 [+0.044, +0.057] | +0.100 [+0.087, +0.114] |
| medium | alive | +0.893 [+0.867, +0.919] | +0.017 [+0.009, +0.025] | +0.034 [+0.018, +0.050] |
| medium | surv | +0.892 [+0.873, +0.910] | +0.026 [+0.022, +0.031] | -0.003 [-0.013, +0.008] |
| medium | err | -0.825 [-0.841, -0.807] | -0.067 [-0.072, -0.063] | -0.105 [-0.114, -0.097] |
| medium | rec | +0.881 [+0.852, +0.907] | +0.025 [+0.016, +0.034] | +0.050 [+0.032, +0.068] |
| harsh | live | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.001] |
| harsh | alive | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| harsh | surv | +0.047 [+0.042, +0.052] | +0.005 [+0.004, +0.006] | +0.001 [-0.001, +0.004] |
| harsh | err | -0.039 [-0.043, -0.035] | -0.005 [-0.007, -0.004] | -0.006 [-0.009, -0.004] |
| harsh | rec | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |

Read-only check (model exists but is not wired to action): max abs difference in L from open/off = 0.0000 (identical by construction).

## 2. Onset (critical period). Mean L [alive at end / recovered] by onset age; 'cohort' = creatures alive at tick 240 in the no-tracking cell of the same loop level (behaving identically until 240 in every onset condition)

### mild
| loop level | onset: off | from conception (0) | 5% (t20) | 15% (t60) | 30% (t120) | 60% (t240) |
|---|---|---|---|---|---|---|
| open (all creatures) | 0.000 [0.00/0.00] | 0.300 [0.66/0.03] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| open (cohort alive at 240) | n=0: too few survivors |
| mid (all creatures) | 0.516 [0.93/0.25] | 0.965 [1.00/1.00] | 0.957 [1.00/1.00] | 0.940 [1.00/1.00] | 0.910 [1.00/1.00] | 0.801 [0.93/0.93] |
| mid (cohort alive at 240, n=464) | 0.556 [1.00/0.27] | 0.965 [1.00/1.00] | 0.957 [1.00/1.00] | 0.940 [1.00/1.00] | 0.914 [1.00/1.00] | 0.863 [1.00/1.00] |
| full (all creatures) | 0.952 [1.00/1.00] | 0.983 [1.00/1.00] | 0.981 [1.00/1.00] | 0.978 [1.00/1.00] | 0.973 [1.00/1.00] | 0.964 [1.00/1.00] |
| full (cohort alive at 240, n=500) | 0.952 [1.00/1.00] | 0.983 [1.00/1.00] | 0.981 [1.00/1.00] | 0.978 [1.00/1.00] | 0.973 [1.00/1.00] | 0.964 [1.00/1.00] |

### medium
| loop level | onset: off | from conception (0) | 5% (t20) | 15% (t60) | 30% (t120) | 60% (t240) |
|---|---|---|---|---|---|---|
| open (all creatures) | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| open (cohort alive at 240) | n=0: too few survivors |
| mid (all creatures) | 0.433 [0.75/0.24] | 0.875 [0.91/0.90] | 0.846 [0.88/0.88] | 0.809 [0.86/0.86] | 0.766 [0.84/0.84] | 0.646 [0.77/0.72] |
| mid (cohort alive at 240, n=384) | 0.563 [0.98/0.32] | 0.967 [1.00/1.00] | 0.959 [1.00/1.00] | 0.941 [1.00/1.00] | 0.915 [1.00/1.00] | 0.841 [1.00/0.93] |
| full (all creatures) | 0.789 [0.88/0.86] | 0.889 [0.91/0.91] | 0.885 [0.91/0.91] | 0.867 [0.90/0.89] | 0.853 [0.89/0.89] | 0.816 [0.88/0.86] |
| full (cohort alive at 240, n=442) | 0.893 [0.99/0.97] | 0.976 [1.00/0.99] | 0.972 [1.00/0.99] | 0.965 [1.00/0.99] | 0.954 [1.00/0.99] | 0.923 [1.00/0.97] |

### harsh
| loop level | onset: off | from conception (0) | 5% (t20) | 15% (t60) | 30% (t120) | 60% (t240) |
|---|---|---|---|---|---|---|
| open (all creatures) | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| open (cohort alive at 240) | n=0: too few survivors |
| mid (all creatures) | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| mid (cohort alive at 240) | n=0: too few survivors |
| full (all creatures) | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| full (cohort alive at 240) | n=0: too few survivors |

## 3. Sharpness of each factor alone (L; same rule; width w in units of the whole dial range; FLAT = rise < 0.05, no transition exists)
| harshness | what is varied | loop context | call | c0 [CI] | width w [95% CI] | dBIC lin-logistic | rise |
|---|---|---|---|---|---|---|---|
| mild | LOOP GAIN alone (Part A, tracking off) | n/a | STEEP-CONTINUOUS | 0.113 [0.113,0.113] | 0.118 [0.118,0.118] | 387530 | 1.00 |
| mild | SELF-TRACKING STRENGTH beta alone | open | SHARP | 1.000 [0.988,1.025] | 0.029 [0.016,0.036] | 920 | 0.60 |
| mild | SELF-TRACKING STRENGTH beta alone | mid | SMOOTH | -0.050 [-0.050,-0.050] | 0.968 [0.968,0.968] | 3512 | 0.90 |
| mild | SELF-TRACKING STRENGTH beta alone | full | SMOOTH | 0.250 [0.250,0.250] | 1.375 [1.375,1.375] | 11 | 0.05 |
| mild | ONSET AGE (t_on/400) | open | SHARP | 0.000 [0.000,0.012] | 0.006 [0.004,0.006] | 903 | 0.60 |
| mild | ONSET AGE (t_on/400) | mid | SMOOTH | 0.600 [0.588,0.613] | 0.480 [0.427,0.539] | 2860 | 0.47 |
| mild | ONSET AGE (t_on/400) | full | SMOOTH | 0.475 [0.475,0.487] | 2.197 [2.197,2.197] | -6 | 0.07 |
| medium | LOOP GAIN alone (Part A, tracking off) | n/a | STEEP-CONTINUOUS | 0.225 [0.213,0.225] | 0.132 [0.118,0.132] | 13372 | 0.82 |
| medium | SELF-TRACKING STRENGTH beta alone | open | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -7 | 0.00 |
| medium | SELF-TRACKING STRENGTH beta alone | mid | SMOOTH | -0.050 [-0.050,-0.038] | 1.223 [1.088,1.375] | 276 | 0.95 |
| medium | SELF-TRACKING STRENGTH beta alone | full | SMOOTH | 0.300 [-0.050,0.475] | 1.546 [0.861,2.197] | -5 | 0.17 |
| medium | ONSET AGE (t_on/400) | open | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -6 | 0.00 |
| medium | ONSET AGE (t_on/400) | mid | SMOOTH | 0.537 [0.525,0.562] | 0.539 [0.480,0.681] | 72 | 0.43 |
| medium | ONSET AGE (t_on/400) | full | SMOOTH | 0.213 [-0.050,0.425] | 1.546 [0.968,2.197] | -4 | 0.18 |
| harsh | LOOP GAIN alone (Part A, tracking off) | n/a | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -7 | 0.00 |
| harsh | SELF-TRACKING STRENGTH beta alone | open | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -7 | 0.00 |
| harsh | SELF-TRACKING STRENGTH beta alone | mid | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -7 | 0.00 |
| harsh | SELF-TRACKING STRENGTH beta alone | full | FLAT (no effect) | 0.938 [-0.050,0.938] | 0.010 [0.010,2.197] | -7 | 0.00 |
| harsh | ONSET AGE (t_on/400) | open | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -6 | 0.00 |
| harsh | ONSET AGE (t_on/400) | mid | FLAT (no effect) | -0.050 [-0.050,-0.050] | 2.197 [2.197,2.197] | -6 | 0.00 |
| harsh | ONSET AGE (t_on/400) | full | FLAT (no effect) | 0.000 [-0.050,0.000] | 0.006 [0.006,2.197] | -6 | 0.00 |

## Is self-tracking a sharper on/off than loop closure? (tracking-alone = beta dial at OPEN loop; compare width CIs with the loop gain-axis curve at the same harshness)
- mild: loop w 0.118 [0.118,0.118] vs tracking w 0.029 [0.016,0.036] -> tracking sharper; tracking-alone full-beta L 0.300 vs loop alone (g=0.5) 0.952
- medium: not comparable (flat curve: loop rise 0.82, tracking rise 0.00)
- harsh: not comparable (flat curve: loop rise 0.00, tracking rise 0.00)

## POST-HOC (not pre-registered): gain-axis threshold at five drift levels (d = 0.03, 0.045, 0.06, 0.08 and 0.10)
| d | predicted Gamma* = 3.7 d | logistic c0 (L) [95% CI] | width w | rise |
|---|---|---|---|---|
| 0.03 | 0.111 | 0.113 [0.113, 0.113] | 0.118 | 1.00 |
| 0.045 | 0.167 | 0.175 [0.175, 0.175] | 0.132 | 0.96 |
| 0.06 | 0.222 | 0.225 [0.213, 0.225] | 0.132 | 0.82 |
| 0.08 | 0.296 | 0.338 [0.313, 0.400] | 0.300 | 0.11 |
| 0.1 | 0.370 | -0.050 [-0.050, -0.050] | 2.197 | 0.00 |
Linear fit of c0 on d over the livable levels: c0 = 4.43 d + -0.026 (theory: 3.7 d)