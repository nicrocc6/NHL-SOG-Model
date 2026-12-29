# Model scorecard

_Updated 2026-12-29 15:44 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 247 of 400 graded props
- (1) Model 0.6907 vs closing line 0.6871: failing
- (2) Blend-pick avg CLV -2.8%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 6 bets, 2-4, -1.70 units, ROI -28.3%, avg CLV -2.8%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- no graded pregame picks yet

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 197 bets, 107-90, +10.37 units, ROI +5.3%, avg CLV -2.9%, line moved your way 29%
- Last 7 days: 33 bets, 15-18, -1.51 units, ROI -4.6%, avg CLV -3.0%, line moved your way 0%
- Last 30 days: 173 bets, 93-80, +8.78 units, ROI +5.1%, avg CLV -2.9%, line moved your way 26%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1334 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6828 |
| FanDuel no-vig, morning | 0.6824 |
| FanDuel no-vig, closing | 0.6832 |
| 50/50 blend of model + morning line | 0.6818 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
