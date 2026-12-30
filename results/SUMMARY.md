# Model scorecard

_Updated 2026-12-30 15:12 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 315 of 400 graded props
- (1) Model 0.6945 vs closing line 0.6894: failing
- (2) Blend-pick avg CLV -2.8%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 6 bets, 2-4, -1.70 units, ROI -28.3%, avg CLV -2.8%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- 1 bets, 1-0, +1.54 units, ROI +154.0% (this is the closing price, so CLV is zero by design: ROI is the whole test)

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 205 bets, 110-95, +8.20 units, ROI +4.0%, avg CLV -2.9%, line moved your way 28%
- Last 7 days: 30 bets, 14-16, -0.91 units, ROI -3.0%, avg CLV -3.1%, line moved your way 0%
- Last 30 days: 181 bets, 96-85, +6.61 units, ROI +3.7%, avg CLV -2.9%, line moved your way 25%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1402 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6841 |
| FanDuel no-vig, morning | 0.6832 |
| FanDuel no-vig, closing | 0.6839 |
| 50/50 blend of model + morning line | 0.6828 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
