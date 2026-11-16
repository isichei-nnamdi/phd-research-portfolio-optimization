# Chapter 3–4 Model Evaluation: Prototype Protocol and Evidence

## Status

This document records the first reproducible GAT/PPO prototype runs. It is not dissertation-final evidence: the price inputs are not total-return adjusted, only one seed is used, PPO has a short fixed training budget, and not all 12 months per test year contribute to reported cross-sectional ranking metrics.

## Walk-Forward Protocol

- Universe: point-in-time NGX-30 membership from `scripts/ngx_data_downloader.py`, restricted to the 39 symbols for which processed return data are available. The membership file lists 42 symbols; DIAMONB, MOBIL, and UBN do not have processed returns. GSK is then excluded (`EXCLUDED_TICKERS` in `prepare_model_data.py` and `analyze_sentiment_increment.py`) because its only price file is a GSK plc depositary-receipt series, not the NGX stock, leaving 38 assets. Results with GSK included (runs before 15 November 2026) are archived in `results/archive/2026-11-15_with_gsk/`.
- Test windows: seven annual windows, 2019 through 2025.
- For test year $y$: supervised training labels end in year $y-2$; year $y-1$ is validation for GAT early stopping; year $y$ is held out for testing. PPO is fit on data ending in year $y-1$ and evaluated only on year $y$.
- GAT target: next-calendar-month cross-sectional return percentile rank, ranked only among point-in-time active stocks with observed labels.
- GAT predictors: lagged daily return, 20- and 60-session price momentum, 20- and 60-session return volatility, and standardized log-volume. Features are shifted to exclude information from the signal date onward; normalization parameters are fit using each fold's training sample.
- Graph: trailing 60-session return correlations, using observations strictly before the signal date; edges connect active stocks with absolute correlation at least 0.30 and up to five strongest neighbors per node, plus self-loops.
- GAT architecture: two GAT layers (16 hidden units, 2 first-layer attention heads, dropout 0.15), optimized with Adam (learning rate 0.003, weight decay 1e-4) and MSE on return-rank targets. Validation loss selects the epoch, with a maximum 60 epochs and patience 8.
- GAT baselines: 60-session momentum ranking and a 150-tree Random Forest regression with minimum leaf size 5.
- Ranking metrics: monthly Spearman information coefficient and equal-weight top/bottom quintile next-month return spread. The annual CSV reports the number of months that met the minimum five-stock cross-section.
- PPO action: continuous asset scores mapped to long-only weights that sum to one, with a 20% per-asset cap. State includes lagged stock features, active flags, previous weights, a market-return summary, and eligible-universe fraction.
- PPO reward: next-month portfolio simple return less 10 bps per unit of one-way turnover (one-way turnover is half the sum of absolute weight changes). PPO uses MlpPolicy, CPU, 5,000 timesteps per annual fold, and seed `42 + test_year`.
- Allocation baselines: equal weight and long-only minimum-variance MVO with a 20% cap, using only trailing daily return observations available at the signal date. Net performance is reported after the same 10 bps one-way turnover cost; cost sensitivity is evaluated at 5, 10, 25, and 50 bps.

## Current RQ2 Results

PPO, MVO, and equal-weight policies completed the annual held-out folds. There are 68 usable monthly observations total (11, 9, 12, 11, 6, 10, and 9 by year). Pooled over the stitched test months at the assumed 10 bps one-way turnover cost (38-asset universe, GSK excluded), prototype PPO CAGR is 25.57% (Sharpe 1.071), long-only minimum-variance MVO is 26.39% (Sharpe 1.024), and equal weight is 25.43% (Sharpe 1.072). At the 50 bps sensitivity, PPO CAGR is 24.71%, MVO 24.05%, and equal weight 24.67%. MVO has substantially higher mean monthly turnover (39.8%) than PPO (15.1%) or equal weight (13.4%).

These pooled results concatenate separate annual policies and are not a single uninterrupted buy-and-hold wealth path. Short annual test lengths (6–12 months), one random seed per fold, and only 2,048 PPO timesteps per fold mean there is insufficient evidence to claim PPO superiority. The cost sensitivity is assumption-based.

See `results/tables/ppo_walkforward_annual_metrics.csv`, `results/tables/ppo_walkforward_monthly_returns.csv`, and `results/tables/ppo_walkforward_cost_sensitivity.csv` for the full results.

Across annual folds (38-asset universe, GSK excluded), mean monthly Spearman IC was approximately 0.038 for GAT, -0.023 for momentum, and 0.062 for Random Forest. Mean monthly top-minus-bottom quintile spreads were approximately 1.70%, 0.93%, and 1.58%, respectively. These are simple averages of the annual metric rows, not pooled inferential estimates. The GAT is not uniformly best: Random Forest has the higher average IC, and annual GAT spreads vary in sign/size. No statistical significance claim is made.

## Current RQ2 Results

See `results/tables/ppo_walkforward_annual_metrics.csv`, `results/tables/ppo_walkforward_monthly_returns.csv`, and `results/tables/ppo_walkforward_cost_sensitivity.csv`. PPO, MVO, and equal-weight policies have been evaluated on annual held-out folds. Interpret short folds (6–12 months) cautiously; no statistical superiority claim is warranted yet.

## Significance Tests (H02, H03)

Script: `scripts/significance_tests.py` (outputs `results/tables/significance_h02_*.csv`, `significance_h03_allocation.csv`).
Monthly metrics are pooled over the 68 test months, so the GAT mean IC (0.042) differs slightly from the simple
average of annual means (0.038). Newey–West standard errors use 3 lags; Holm adjustment covers the two
baseline comparisons within each hypothesis.

| H02 (monthly, GAT minus baseline) | Mean difference | HAC t | p | Holm p |
|---|---|---|---|---|
| IC: GAT − Momentum | 0.072 | 1.92 | 0.059 | 0.118 |
| IC: GAT − Random Forest | −0.024 | −1.17 | 0.247 | 0.247 |
| Spread: GAT − Momentum | 1.25% | 0.76 | 0.453 | 0.906 |
| Spread: GAT − Random Forest | 0.12% | 0.10 | 0.920 | 0.920 |

H02 is not rejected. As a supplementary result, mean IC against zero: Random Forest 0.066 (t = 3.25, p = 0.002),
GAT 0.042 (t = 1.83, p = 0.072), Momentum −0.030 (p = 0.31).

| H03 (annualised Sharpe, net of 10 bps) | PPO | Baseline | Difference | JK–Memmel p | LW HAC p | 95% block-bootstrap CI |
|---|---|---|---|---|---|---|
| PPO vs MVO | 1.071 | 1.024 | 0.048 | 0.857 | 0.827 | [−0.372, 0.519] |
| PPO vs Equal weight | 1.071 | 1.072 | −0.001 | 0.934 | 0.909 | [−0.014, 0.011] |

H03 is not rejected. Mean turnover in rebalancing months (excluding the 7 fold-start months): PPO 5.3%,
MVO 32.9%, equal weight 3.4%. PPO's turnover is significantly lower than MVO's (t = −6.84) and slightly higher
than equal weight's (t = 9.86). The very narrow interval against equal weight shows that the prototype PPO policy
(2,048 timesteps per fold) stays close to uniform weights.

## Sentiment Ablation (H04) after Excluding GSK

GSK's depositary-receipt series entered the sentiment ablation in every month because that analysis does not apply
point-in-time membership. Excluding it changes the 2021–2025 headline result: price-only momentum CAGR 53.0%,
momentum plus sentiment 51.2%, increment −1.39 pp a year (95% HAC CI −11.1 to +8.3; t = −0.28, p ≈ 0.78), previously
−3.45 pp (t = −0.82). Over 2012–2025 the increment is −0.06 pp (t = −0.03). H04 is not rejected. The robustness grid is
negative in 15 of 16 cells for 2021–2025, with four nominally significant negative cells and none past Bonferroni.

## Data and Method Limitations

1. Processed prices are closing-price panels, not verified dividend-adjusted total returns. Corporate actions and delisting proceeds are not fully reconciled; large gains/drawdowns require raw-event review.
2. NGX sessions are represented by business-day indices. Exchange holidays are present as missing rows; evaluation counts are based on observations that survive the model cross-section filters.
3. The current GAT graph is a trailing correlation graph, not a sector/fundamental graph. Graph thresholds and features are initial protocol choices and should be locked before additional validation.
4. There is one model seed per GAT fold and one PPO seed per fold. Repeat-seed uncertainty and paired confidence intervals have not been computed.
5. PPO's 5,000 timesteps per fold is a prototype budget. Training convergence and policy sensitivity to seed/reward/cost need assessment.
6. The PPO reward and MVO use unadjusted price-based simple returns, subject to the corporate-action limitation above. Cost scenarios are assumptions, not confirmed NGX fees.
7. Current ticker-specific news is sparse; YouTube comments are entirely after the current price panel and cannot enter this historical comparison.

## Reproduction

```powershell
.\.venv\Scripts\python.exe scripts\prepare_model_data.py
.\.venv\Scripts\python.exe scripts\train_gat_walkforward.py
.\.venv\Scripts\python.exe scripts\train_ppo_walkforward.py
```
