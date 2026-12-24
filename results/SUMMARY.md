# Model scorecard

_Updated 2026-12-24 18:45 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 83 of 400 graded props
- (1) Model 0.6781 vs closing line 0.6772: failing
- (2) Blend-pick avg CLV -2.4%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 1 bets, 0-1, -1.00 units, ROI -100.0%, avg CLV -2.4%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- no graded pregame picks yet

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 175 bets, 96-79, +9.11 units, ROI +5.2%, avg CLV -2.9%, line moved your way 33%
- Last 7 days: 40 bets, 17-23, -4.58 units, ROI -11.4%, avg CLV -3.0%, line moved your way 19%
- Last 30 days: 151 bets, 82-69, +7.52 units, ROI +5.0%, avg CLV -2.8%, line moved your way 30%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1170 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6808 |
| FanDuel no-vig, morning | 0.6811 |
| FanDuel no-vig, closing | 0.6820 |
| 50/50 blend of model + morning line | 0.6801 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
