# Model scorecard

_Updated 2027-01-01 15:49 ET by the nightly job._

## Keep-or-kill check

Rule: after 400 graded props since 2026-12-22, keep the model only if (1) its log loss beats FanDuel's closing line and (2) blend picks average positive CLV.

- Progress: 392 of 400 graded props
- (1) Model 0.6935 vs closing line 0.6901: failing
- (2) Blend-pick avg CLV -2.9%: failing
- Verdict: too early, keep collecting

## Blend picks (50/50 model + FanDuel no-vig, 2%+ EV at the morning pull) — current rule

- Since the switch (2026-12-22): 11 bets, 4-7, -2.65 units, ROI -24.1%, avg CLV -2.9%, line moved your way 0%
- Before the switch (recomputed, in-sample): 45 bets, 23-22, +2.40 units, ROI +5.3%, avg CLV -2.6%, line moved your way 43%

## Pregame picks (blend at 2%+ EV off the line ~45 min before puck drop)

- 1 bets, 1-0, +1.54 units, ROI +154.0% (this is the closing price, so CLV is zero by design: ROI is the whole test)

## Old rule: raw model at 5%+ EV at the morning pull (kept for comparison)

- All time: 217 bets, 118-99, +11.88 units, ROI +5.5%, avg CLV -2.9%, line moved your way 26%
- Last 7 days: 42 bets, 22-20, +2.77 units, ROI +6.6%, avg CLV -3.1%, line moved your way 0%
- Last 30 days: 184 bets, 99-85, +7.92 units, ROI +4.3%, avg CLV -2.9%, line moved your way 23%

## Your real bets

- 12 bets, 4-8, -3.74 units, ROI -31.2%, avg CLV -2.8%, line moved your way 50%

## Model vs FanDuel on every graded prop

Props graded: 1479 (lower log loss = better probabilities)

| Forecast | Log loss |
|---|---|
| Model | 0.6844 |
| FanDuel no-vig, morning | 0.6837 |
| FanDuel no-vig, closing | 0.6844 |
| 50/50 blend of model + morning line | 0.6831 |

If the model's number drops below FanDuel's closing line over a few hundred props, it is beating the market.
