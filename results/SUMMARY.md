# Model scorecard

_Updated 2026-12-27 13:27 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 148 of 400 graded props
- (1) Model 0.6985 vs closing line 0.6918: failing
- (2) Blend-pick avg CLV -2.7%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 4 bets, 1-3, -2.12 units, ROI -52.9%, avg CLV -2.7%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- no graded pregame picks yet

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 184 bets, 100-84, +8.52 units, ROI +4.6%, avg CLV -2.9%, line moved your way 31%
- Last 7 days: 30 bets, 11-19, -6.25 units, ROI -20.8%, avg CLV -2.9%, line moved your way 10%
- Last 30 days: 160 bets, 86-74, +6.93 units, ROI +4.3%, avg CLV -2.8%, line moved your way 28%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1235 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6831 |
| FanDuel no-vig, morning | 0.6826 |
| FanDuel no-vig, closing | 0.6835 |
| 50/50 blend of model + morning line | 0.6820 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
