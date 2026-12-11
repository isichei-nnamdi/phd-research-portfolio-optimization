# Final-Run Protocol for RQ2 and RQ3 (fixed 11 December 2026, before any final run)

This protocol implements the pre-specified plan of Progress Report 2, Section 3.4.6 (dated 16 November 2026).
Where the plan left an implementation detail open, the choice is fixed here **before** any final result has been
seen. No choice below may be changed after results are inspected; any deviation must be reported as such.

## 1. Data (plan item a)

- **Calendar:** the panel is restricted to NGX trading days, defined as dates on which at least one panel stock has
  an observed closing price. Public holidays, on which every price is missing, are removed. Returns are computed
  between consecutive trading days; a stock without a price on a trading day has a missing return that day and the
  next.
- **Return screen:** daily simple returns with |r| > 20% (impossible under the ±10% price limit) are set to missing,
  as in RQ1.
- **Universe:** the 38 stocks with valid prices; GSK excluded. Histories for Access Bank before March 2022, Diamond
  Bank, 11 Plc and Union Bank could not be obtained in time and remain missing (reported as a limitation).
  Returns are price-only.
- **Point-in-time membership** as in the prototype.

## 2. Evaluation design (plan item b)

- Test years **2016–2025** (10 annual folds). The 2026 confirmation year is **not** used here; it is reserved for
  a single run of the final models once 2026 data are complete.
- GAT and Random Forest: training labels to year y−2, validation year y−1, test year y (as in the prototype).
- PPO: trained on all months to the end of year y−1, tested on year y; each fold starts from cash.
- Months with fewer than five eligible stocks are excluded (expected to be none after the calendar fix).

## 3. Pre-selection, RQ2 (plan item c)

- **Features:** the prototype's six (previous-day return; 20- and 60-session momentum; 20- and 60-session
  volatility; log volume z-score), plus two liquidity features: the zero-return share over the previous 60
  sessions (at least 40 observations) and log(1 + Amihud ratio × 10⁶) averaged over the previous 60 sessions (at
  least 40 observations). All computed strictly before the signal date; standardised with training-fold moments
  and clipped to [−8, 8].
- **Target:** next-month return percentile rank among eligible stocks (unchanged).
- **Graph candidates (three, as in the plan):**
  - G-weekly: Pearson correlation of weekly returns over the previous 52 weeks (at least 26 overlapping weeks);
  - G-monthly: correlation of monthly returns over the previous 36 months (at least 18 overlapping months);
  - G-sector: the prototype's daily graph (60 sessions, at least 30 observations) plus edges between all
    stocks of the same sector.
  For the correlation-based edges: |ρ| ≥ 0.30 and at most five strongest neighbours per stock (as in the
  prototype); edges symmetric; self-loops on every node. A pair with fewer than the minimum overlapping observations gets no edge, so the earliest training months (2012) have sparse or self-loop-only graphs.
- **Graph selection:** in each fold, the candidate with the highest mean monthly rank IC on the **validation
  year** (seed-averaged predictions) is the fold's GAT. The prototype daily graph (G-daily) is also run and
  reported for reference, but is not a candidate.
- **Graph-free comparison:** the same network and training with every edge removed except self-loops.
- **Architecture and training:** unchanged from the prototype (two GAT layers, 16 hidden units, 2 then 1 heads,
  ELU, dropout 0.15, Adam 0.003, weight decay 1e-4, at most 60 epochs, early stopping after 8).
- **Seeds:** 42, 43, 44, 45 and 46; the score of a stock is the mean of the five seeds' scores.
- **Baselines:** 60-session momentum; Random Forest (unchanged settings, seed 42 + test year) on the same
  eight features.
- **Test of H02:** monthly IC differences, selected GAT minus each of momentum, Random Forest and graph-free
  network; Newey–West t-tests (3 lags); Holm adjustment across the three comparisons. Quintile spreads are
  reported with the same tests.

## 4. Allocation and integration, RQ3 and Objective 5 (plan item d)

- **PPO training:** unchanged architecture and hyperparameters except: 100,000 timesteps per fold per seed;
  seeds 42–46; the eight features above in the state.
- **Reward:** variance-penalised net return, R = r_net − (λ/2)·r_net², with risk aversion λ = 4, where
  r_net is the next-month portfolio return net of 10 basis points per unit traded.
- **Convergence check:** mean episode reward is logged throughout training and reported for every fold and
  seed.
- **Seed aggregation:** the five seeds' weights are averaged at each test month (the average of capped,
  fully invested weight vectors is itself capped and fully invested).
- **Integration (Objective 5):** at each test month, PPO's weights are restricted to the K stocks ranked highest
  by the fold's GAT and renormalised under the 20% cap. K ∈ {8, 10, 15} is chosen per fold as the value with
  the highest Sharpe ratio of the equally weighted GAT top-K portfolio in the validation year (using the
  fold's GAT validation predictions). The policy is not retrained on the restricted universe, so no in-sample
  stage-one scores enter PPO training.
- **Strategies reported:** PPO (full universe), Integrated (GAT top-K + PPO), GAT top-K equal weight,
  minimum-variance and equal-weight portfolios, all net of 10 basis points per unit traded; cost sensitivity at
  5, 10, 25 and 50 basis points. Turnover is Σ|Δw| (purchases plus sales).
- **Test of H03:** Sharpe-ratio differences (Jobson–Korkie with Memmel correction; Ledoit–Wolf HAC with 3 lags;
  circular block bootstrap, 10,000 resamples, block length 3) for PPO vs minimum variance, PPO vs equal weight,
  Integrated vs minimum variance, Integrated vs equal weight, and Integrated vs GAT top-K equal weight; Holm
  adjustment across these five comparisons.

## 5. Reporting (plan item f)

Every variant above is reported, with confidence intervals and minimum detectable effects, whatever the results.
