# Model scorecard

_Updated 2026-12-28 18:19 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 197 of 400 graded props
- (1) Model 0.6953 vs closing line 0.6933: failing
- (2) Blend-pick avg CLV -2.8%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 6 bets, 2-4, -1.70 units, ROI -28.3%, avg CLV -2.8%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- no graded pregame picks yet

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 191 bets, 104-87, +10.68 units, ROI +5.6%, avg CLV -2.9%, line moved your way 30%
- Last 7 days: 30 bets, 14-16, +0.49 units, ROI +1.6%, avg CLV -2.9%, line moved your way 3%
- Last 30 days: 167 bets, 90-77, +9.09 units, ROI +5.4%, avg CLV -2.8%, line moved your way 27%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1284 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6832 |
| FanDuel no-vig, morning | 0.6832 |
| FanDuel no-vig, closing | 0.6840 |
| 50/50 blend of model + morning line | 0.6823 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
