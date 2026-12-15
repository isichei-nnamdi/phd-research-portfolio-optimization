# Evaluation Method and Mathematics: Preparation Notes

These notes prepare you for questions on **how the models were evaluated** and **the mathematics behind
the work**. They follow the notation and numbers of Progress Report 2 (Chapter Three for methods,
Chapter Four for results). Read Part A first; it is the answer to the most likely question. The README in
this folder covers the slides and the plain-language glossary; this file goes deeper.

---

## Part A. The evaluation method in one minute (say this)

> "Every result is out of sample. I use walk-forward validation with seven annual folds, test years 2019 to
> 2025. For each test year *y*, the graph model and the Random Forest learn from data up to year *y*−2, use
> year *y*−1 only to decide when to stop training, and are then scored on year *y*, which they have never
> seen. The PPO agent trains on everything up to *y*−1. Features use only information available before
> each decision date, scaling uses the training sample only, and a stock can only be chosen while it was
> actually in the NGX-30. Stock selection is scored by the information coefficient and the quintile spread;
> allocation by Sharpe ratio, CAGR, drawdown and turnover, net of 10 basis points of trading cost. Each
> hypothesis is tested formally: Newey–West tests for the selection measures, Jobson–Korkie–Memmel and
> Ledoit–Wolf tests and a block bootstrap for Sharpe ratios, with Holm's correction for multiple
> comparisons. And because a non-rejection means little if the test is weak, I report the minimum
> detectable effect of every test."

---

## Part B. Walk-forward design

### B1. The folds

For test year $y \in \{2019,\dots,2025\}$, with $m+1$ the month a prediction is about:

$$
\mathcal{D}^{\text{train}}_y=\{\tau:\text{year}(m+1)\le y-2\},\quad
\mathcal{D}^{\text{val}}_y=\{\tau:\text{year}(m+1)=y-1\},\quad
\mathcal{D}^{\text{test}}_y=\{\tau:\text{year}(m+1)=y\}.
$$

| Fold (test year) | GAT / RF train on | Validation | PPO trains on | Test months |
|---|---|---|---|---|
| 2019 | 2012–2017 | 2018 | 2012–2018 | 11 |
| 2020 | 2012–2018 | 2019 | 2012–2019 | 9 |
| … | expanding | previous year | expanding | … |
| 2025 | 2012–2023 | 2024 | 2012–2024 | 9 |

Test months by year: 11, 9, 12, 11, 6, 10, 9 = **68**. Sixteen months were lost to the prototype's
calendar bug (public holidays treated as trading days); this was fixed in the final runs.

**Why this design?**
- **Time order is respected.** Random cross-validation would train on the future and test on the past,
  which leaks information because returns are dependent over time.
- **Expanding window.** Each fold uses all earlier data, because the NGX sample is short; this is the
  standard rolling-origin design for forecasting.
- **Separate validation year.** Early stopping needs data the model is not trained on; using the test
  year for it would be leakage.
- **Seven folds, not one split.** One test period can be lucky; seven years cover different regimes (COVID
  in 2020, the 2023 devaluation).

### B2. Safeguards against look-ahead bias (expect "how do you know there is no leakage?")

1. Features at signal date $\tau$ use data **strictly before** $\tau$ (e.g. $x^{(1)}_{i,\tau}=r_{i,\tau-1}$).
2. Feature standardisation uses the **training fold's** mean and standard deviation only; values are clipped to $[-8,8]$.
3. **Point-in-time membership**: stock $i$ is eligible only if it was in the NGX-30 at $\tau$ (Eq. *active*), which also avoids survivorship bias.
4. The graph uses returns from the **previous 60 sessions** only.
5. The minimum-variance covariance uses the **previous 36 months** only.
6. The sentiment score uses headlines from the **30 days before** the month starts.
7. Each PPO fold **starts from cash** and is trained only on months before the test year.

---

## Part C. Performance measures

### C1. Information coefficient (IC)

$$IC_t=\rho_S\big(s_{\cdot,t},\,r_{\cdot,t+1}\big)$$

The Spearman rank correlation between this month's scores and next month's returns. Without ties,
$\rho_S = 1-\dfrac{6\sum d_i^2}{n(n^2-1)}$, where $d_i$ is the difference between a stock's two ranks.

*Worked example.* Five stocks are ranked 1–5 by the model; their return ranks turn out to be 2, 1, 3, 5,
4. Then $d=(-1,1,0,-1,1)$, $\sum d^2=4$ and $\rho_S=1-\frac{24}{5\cdot 24}=0.80$.

**Why Spearman, not Pearson?** Selection only needs the *order* to be right. Ranks are also robust to
the fat tails and outliers found in RQ1. **What is a good IC?** Around 0.05 is economically useful in
equity practice; the GAT's 0.042 is positive but small, and the Random Forest's is 0.066.

### C2. Quintile spread

$$SP_\tau=\frac{1}{|Q^{\text{top}}_\tau|}\sum_{i\in Q^{\text{top}}_\tau}R_{i,m+1}-\frac{1}{|Q^{\text{bot}}_\tau|}\sum_{i\in Q^{\text{bot}}_\tau}R_{i,m+1}$$

The top fifth of stocks by score minus the bottom fifth, $\lceil 0.2N_\tau\rceil$ stocks each. IC
measures the whole ranking; the spread measures what an investor would earn from the extremes. They can
disagree, which is why the GAT has the lower IC (0.042 against 0.066) but the slightly higher spread
(1.87 against 1.75 per cent a month).

### C3. Portfolio measures

With monthly net returns $R_1,\dots,R_T$ and wealth $W_t=\prod_{s\le t}(1+R_s)$:

$$\text{CAGR}=W_T^{12/T}-1,\qquad \hat\sigma_{\text{ann}}=\sqrt{12}\,\text{sd}(R_t),\qquad
\widehat{SR}_{\text{ann}}=\frac{12\bar R}{\hat\sigma_{\text{ann}}}=\sqrt{12}\,\frac{\bar R}{\text{sd}(R_t)},$$

$$\text{MDD}=\min_t\Big(\frac{W_t}{\max_{s\le t}W_s}-1\Big),\qquad TO_t=\sum_i|w_{i,t}-w_{i,t-1}|.$$

- Monthly mean and standard deviation are annualised by 12 and $\sqrt{12}$ because, for roughly
  independent months, variance grows in proportion to time.
- Turnover counts purchases plus sales; a cost of $c$ per unit traded lowers the return by $c\,TO_t$.
- **Zero risk-free rate.** All strategies are compared on the same basis. Nigerian Treasury-bill yields
  will be used in the final analysis. Note that subtracting the same $r_f$ from every strategy changes all
  Sharpe ratios but hardly changes the comparisons.

---

## Part D. Hypothesis tests

### D1. H₀₁ (RQ1): returns are normal, serially uncorrelated and homoskedastic

- **Jarque–Bera.** $JB=\frac{n}{6}\big(\hat S^2+\frac{\hat K^2}{4}\big)\sim\chi^2_2$. It combines skewness
  $\hat S$ and excess kurtosis $\hat K$, both zero under normality.
- **Ljung–Box.** $Q(m)=n(n+2)\sum_{k=1}^{m}\frac{\hat\rho_k^2}{n-k}\sim\chi^2_m$, with $m=10$: are the first
  ten autocorrelations jointly zero?
- **ARCH-LM.** Regress $\varepsilon_t^2$ on five of its own lags; $LM=nR^2\sim\chi^2_5$. Predictable squared
  returns mean volatility clusters.
- **Decision rule.** Holm-adjust across the 37 stocks (those with at least 500 daily returns); reject H₀₁
  if a majority of stocks reject. **Result:** normality rejected for 37/37, ARCH for 37/37, serial
  correlation for 21/37. **H₀₁ rejected.**

**Supporting models.**
- **GARCH(1,1).** $\sigma_t^2=\omega+\alpha\varepsilon_{t-1}^2+\beta\sigma_{t-1}^2$. Persistence is
  $\alpha+\beta$, and the half-life of a shock is $h=\ln 0.5/\ln(\alpha+\beta)$. For example, $\alpha+\beta=0.906$
  gives $h\approx7$ days. The report's median daily half-life is about seven trading days.
- **GJR-GARCH.** Adds $\gamma\,\mathbf 1[\varepsilon_{t-1}<0]\varepsilon_{t-1}^2$: $\gamma>0$ means bad news
  raises volatility more than good news (a leverage effect).
- **Variance ratio.** $VR(q)=\frac{\text{Var}(q\text{-period return})}{q\,\text{Var}(1\text{-period return})}$
  equals 1 under a random walk. Values above 1 mean positive autocorrelation, which stale prices create.
- **Liquidity.**
  - Zero-return share: $ZR_i=\frac{1}{T_i}\sum_t\mathbf 1[r_{i,t}=0]$.
  - Amihud illiquidity: $ILLIQ_i=\frac{1}{T_i}\sum_t\frac{|r_{i,t}|}{P_{i,t}V_{i,t}}\times10^6$, the
    price move per million naira traded.
- **Epps effect.** Correlations measured on daily data understate true co-movement when prices are stale.
  They rise with the sampling interval (daily → weekly → monthly), and this is the evidence the report uses.
- **Currency conversion.** $r^{USD}_t=(1+r^{NGN}_t)\frac{S_{t-1}}{S_t}-1$, where $S_t$ is naira per dollar.
  A naira fall (higher $S_t$) lowers dollar returns.

### D2. H₀₂ (RQ2): the GAT is no better than the baselines

Each month form $d_\tau=IC^{GAT}_\tau-IC^{b}_\tau$ (and the same for the spread). Test $\mathbb E[d]=0$ with
the **Newey–West (HAC) t-statistic**:

$$t_{HAC}=\frac{\bar d}{\sqrt{\hat\Omega/M}},\qquad
\hat\Omega=\hat\gamma_0+2\sum_{l=1}^{L}\Big(1-\frac{l}{L+1}\Big)\hat\gamma_l,\quad L=3.$$

- **Paired test.** Both models are scored on the same stocks in the same month, so differencing removes
  the month's common market conditions.
- **Why HAC?** The monthly differences may be autocorrelated and may have changing variance. The ordinary
  $t$-test uses only $\hat\gamma_0$ (the variance); Newey–West adds the autocovariances $\hat\gamma_l$,
  with **Bartlett weights** $1-\frac{l}{L+1}$ that shrink with the lag and keep $\hat\Omega$ positive.
- **Why three lags?** A common rule of thumb is $L\approx 4(M/100)^{2/9}$, which gives about 3 for
  $M=68$. Momentum-type signals persist for a quarter or so.

**Holm's procedure.** Sort the $k$ p-values from smallest to largest, multiply the $j$-th by $(k-j+1)$,
and make the results non-decreasing. *Worked example from the H₀₂ table (IC):* raw $p$ = 0.059 (against
momentum) and 0.247 (against the Random Forest). The smallest becomes $0.059\times2=0.118$; the next is
$0.247\times1=0.247$. Neither is below 0.05. **H₀₂ not rejected.**

**Why Holm, not Bonferroni?** Both control the probability of any false rejection (the family-wise
error rate). Holm is uniformly more powerful: only the smallest p-value gets the full Bonferroni penalty.

**If asked "but p = 0.059 is almost significant".** Before correction it is not significant at 5 per cent
either. After correction it is 0.118. The honest reading is weak evidence that the GAT beats momentum on
IC, not a significant result.

### D3. H₀₃ (RQ3): PPO's Sharpe ratio equals the benchmarks'

**Jobson–Korkie test with Memmel's correction.**

$$z_{JK}=\frac{\widehat{SR}_p-\widehat{SR}_b}{\sqrt{\hat\vartheta}},\qquad
\hat\vartheta=\frac1T\Big[2-2\hat\rho+\tfrac12\big(\widehat{SR}_p^2+\widehat{SR}_b^2-2\widehat{SR}_p\widehat{SR}_b\hat\rho^2\big)\Big].$$

- The key term is $2-2\hat\rho$. When two strategies' returns are highly correlated ($\hat\rho\to1$), the
  variance of the difference is tiny, so even small Sharpe differences become detectable. This is why
  PPO against equal weight has an MDE of only 0.017.
- **Weakness:** it assumes independent, normally distributed returns, and RQ1 shows NGX returns are
  neither.

**Ledoit–Wolf HAC test** (the robust test you rely on). Write the Sharpe difference as a function of
moments, $\hat\Delta=\frac{\hat\mu_p}{\sqrt{\hat\gamma_p-\hat\mu_p^2}}-\frac{\hat\mu_b}{\sqrt{\hat\gamma_b-\hat\mu_b^2}}$,
where $\gamma=\mathbb E[r^2]$. Then use the **delta method**:

$$\widehat{\text{se}}(\hat\Delta)=\sqrt{\nabla f(\hat u)^\top\hat\Psi\,\nabla f(\hat u)/T},$$

where $\hat\Psi$ is a HAC covariance of $(r_p,r_b,r_p^2,r_b^2)$ (Bartlett weights, three lags). The delta
method says: if the moments are approximately normal with covariance $\Psi$, then a smooth function of
them is approximately normal with variance $\nabla f^\top\Psi\nabla f$. **No normality or independence of
returns is assumed.**

**Circular block bootstrap.** Resample the 68 months in blocks of three consecutive months, wrapping
around the end, 10,000 times. Recompute the Sharpe difference each time and take the 2.5th and 97.5th
percentiles. Blocks preserve short-run dependence; resampling individual months would destroy it.

**Results.** PPO − minimum variance: $+0.048$ ($p_{LW}=0.827$, CI $[-0.372, 0.519]$). PPO − equal weight:
$-0.001$ ($p_{LW}=0.909$, CI $[-0.014, 0.011]$). Holm $p=1.000$ for both. **H₀₃ not rejected.** Turnover:
PPO is significantly lower than minimum variance ($t=-6.84$) and slightly higher than equal weight
($t=9.86$).

### D4. H₀₄ (RQ4): sentiment adds nothing

- **Test.** $d_m=R^{B}_m-R^{M}_m$ (blend minus price-only momentum), HAC $t$-test over the 60 months of
  2021–2025. **Result:** $t=-0.28$, $p\approx0.78$, an annual difference of $-1.39$ points. **H₀₄ not
  rejected.**
- **Blend.** $q^B_i=(1-\omega)q^M_i+\omega q^S_i$ with $\omega=0.5$.
- **VADER compound score.** $c_h=x_h/\sqrt{x_h^2+15}\in[-1,1]$.
- **Robustness grid.** Sixteen combinations ($\omega\in\{0.25,0.5,0.75,1\}$ × look-backs of 14, 30, 60 and
  90 days) with a Bonferroni threshold of $|t|>2.96$, because sixteen tests were run.

---

## Part E. Power and minimum detectable effect (MDE)

$$\text{MDE}=(z_{0.975}+z_{0.80})\,\widehat{\text{se}}=(1.96+0.84)\,\widehat{\text{se}}\approx2.80\,\widehat{\text{se}}.$$

**Meaning.** The smallest true difference that a two-sided 5 per cent test would detect 80 per cent of
the time.

**Where 2.80 comes from.** To reject, the estimate must exceed $1.96\,\text{se}$. For that to happen 80 per
cent of the time, the true effect must sit $0.84\,\text{se}$ further out, because 0.84 is the 80th
percentile of the standard normal.

**Worked example.** GAT − momentum IC: se = 0.037, so MDE = 2.80 × 0.037 = **0.104**. The observed 0.072 is
below it, so non-rejection is expected even if the effect is real. With 120 months, the standard error
shrinks by $\sqrt{68/120}=0.75$, giving an MDE of about 0.079.

| Comparison | Observed | MDE (68 months) |
|---|---|---|
| GAT − momentum, IC | 0.072 | 0.104 |
| GAT − Random Forest, IC | −0.024 | 0.058 |
| PPO − minimum variance, Sharpe | 0.048 | 0.611 |
| PPO − equal weight, Sharpe | −0.001 | 0.017 |
| Blend − momentum, annual return | −1.39 pp | 13.8 pp |

**The key sentence.** "Non-rejection here means *absence of evidence of large improvements*, not evidence
of no improvement. The one exception is PPO against equal weight, where the test is powerful: the
prototype agent genuinely behaves like the equally weighted portfolio."

---

## Part F. The mathematics of the models

### F1. Stage 1: Graph Attention Network (RQ2)

**Features** (six, from data before $\tau$): the previous day's return; 20- and 60-session momentum
($P_{\tau-1}/P_{\tau-21}-1$ and $P_{\tau-1}/P_{\tau-61}-1$); 20- and 60-session volatility; and log volume
standardised over 20 sessions.

**Target.** $y_{i,\tau}=\text{rank}(R_{i,m+1})/N_\tau$, a percentile rank between 0 and 1. *Why ranks?* They
remove the market-wide movement that hits every stock, so the model learns **relative** performance,
which is all that selection needs. They also neutralise fat tails.

**Graph.** Link $i$ and $j$ if $|\hat\rho_{ij}|\ge0.30$ and $j$ is among $i$'s five most correlated stocks
(60-session daily returns). Edges are symmetric and every node has a self-loop. The threshold removes
noise; the cap of five stops the bank cluster from dominating.

**Attention** (the heart of a GAT):

$$\alpha_{ij}=\frac{\exp\big(\text{LeakyReLU}(\mathbf a^\top[W\mathbf h_i\,\|\,W\mathbf h_j])\big)}
{\sum_{k\in\mathcal N(i)}\exp\big(\text{LeakyReLU}(\mathbf a^\top[W\mathbf h_i\,\|\,W\mathbf h_k])\big)},
\qquad \mathbf h_i'=\sigma\Big(\sum_{j\in\mathcal N(i)}\alpha_{ij}W\mathbf h_j\Big).$$

In words:
1. Each stock's features are transformed by a learned matrix $W$.
2. For each neighbour $j$, a learned vector $\mathbf a$ scores how relevant $j$ is to $i$.
3. A softmax turns the scores into weights $\alpha_{ij}$ that sum to 1 over the neighbours.
4. The new representation of $i$ is the weighted average of its neighbours' transformed features.

Unlike a fixed-weight graph network, the model **learns** which neighbours matter.

**Architecture.**
- Layer 1: two heads, concatenated, 16 units each, ELU activation.
- Layer 2: one head with 16 units.
- A linear output gives the score $\hat y_i$.
- Dropout 0.15 throughout.

Two layers mean information travels up to two links away.

**Training.**
- Loss: mean squared error between scores and target ranks, $\mathcal L=\frac{1}{|\mathcal M|}\sum(\hat y-y)^2$.
- Optimiser: Adam (learning rate 0.003, weight decay $10^{-4}$).
- At most 60 epochs; training stops when the validation loss has not improved for 8 epochs, and the best
  weights are kept.

*Why MSE on ranks rather than a ranking loss?* It is simple, stable and matches the Random Forest's
objective, so the comparison is fair. Ranking losses are a possible extension.

**Baselines.**
- **Momentum** ranks stocks on $x^{(3)}$, 60-session momentum.
- **Random Forest**: 150 trees with a minimum leaf of 5, considering 80 per cent of features at each
  split, on the same features and target. Each tree is fitted to a bootstrap sample, and averaging many
  decorrelated trees reduces variance.

### F2. Stage 2: PPO allocation (RQ3)

- **Markov decision process, one step per month.** The state $s_\tau$ contains each stock's standardised
  features, its membership flag and its current weight, plus the universe's 20-session average return and
  the share of stocks eligible to trade.
- **Action to weights.** The scores $u\in[-1,1]^N$ go through a softmax over eligible stocks,
  $\tilde w_i=\frac{e_i\exp(u_i)}{\sum_j e_j\exp(u_j)}$. This guarantees the weights are positive and sum
  to 1 (long-only and fully invested).
- **Weight cap.** Weights above 20 per cent are capped and the excess redistributed in proportion,
  repeating until $0\le w_i\le0.20$.
- **Reward** (prototype). $\mathcal R_{\tau+1}=\sum_i w_{i,\tau}R_{i,m+1}-c\sum_i|w_{i,\tau}-w_{i,\tau-1}|$,
  with $c=0.001$: the net return after costs.

**PPO objective.** With the probability ratio $\rho_t(\theta)=\pi_\theta(a_t|s_t)/\pi_{\theta_{old}}(a_t|s_t)$:

$$L^{CLIP}=\hat{\mathbb E}_t\Big[\min\big(\rho_t\hat A_t,\;\text{clip}(\rho_t,1-\epsilon,1+\epsilon)\hat A_t\big)\Big],\quad\epsilon=0.2.$$

- The **advantage** $\hat A_t$ says whether an action was better ($>0$) or worse ($<0$) than expected.
  The update raises the probability of good actions and lowers that of bad ones.
- The **clip** stops any single update from changing an action's probability by more than about 20 per
  cent. This keeps learning stable, the main advantage of PPO over plain policy gradients.
- **Full objective.** $L^{CLIP}-c_v(V_\theta(s_t)-\hat V_t)^2+c_e\mathcal H[\pi_\theta]$: a value-function
  error term ($c_v=0.5$) and an entropy bonus ($c_e=0.01$) that keeps the agent exploring.

**GAE.**
$$\hat A_t=\sum_{l\ge0}(\gamma\lambda)^l\delta_{t+l},\qquad\delta_t=\mathcal R_{t+1}+\gamma V(s_{t+1})-V(s_t),$$
with $\gamma=0.99$ and $\lambda=0.95$. $\delta_t$ is the one-step "surprise". GAE averages surprises over
future steps; $\lambda$ trades bias (small $\lambda$) against variance (large $\lambda$).

**Hyperparameters** (prototype).
- Learning rate $3\times10^{-4}$.
- Rollout 128, mini-batch 64, 5 epochs per update.
- Networks of 32×32.
- **2,048 timesteps per fold.** This is small, and the report says so: the final runs use 100,000 per
  run with five seeds.

**Benchmarks.**
- **Minimum variance:** $\min_w w^\top\hat\Sigma w$ subject to $\mathbf 1^\top w=1$, $0\le w_i\le0.20$, using
  36 months of covariance with $10^{-5}$ added to the diagonal, solved by SLSQP.
  - *Why not mean–variance?* Expected returns are estimated so poorly that mean–variance weights become
    extreme and unstable; minimum variance needs only the covariance.
- **Equal weight:** $1/N$, the hardest benchmark to beat in the literature, because it has no estimation
  error at all.

---

## Part G. Questions you may be asked, with answers

1. **"Why did you not use cross-validation?"** Shuffled cross-validation trains on future months to predict
   past ones. Returns are time-dependent, so that would leak information. Walk-forward validation mimics
   real use.
2. **"Are the Sharpe ratios valid when returns are non-normal?"** As descriptive measures, yes. For
   *testing*, I do not rely on normality: the Ledoit–Wolf test and the block bootstrap are robust to fat
   tails and dependence. The Jobson–Korkie test is reported for comparison with the literature.
3. **"Why test the IC difference month by month instead of comparing the two means?"** The paired
   difference removes the common component of each month, giving a much more precise test.
4. **"What does Newey–West correct for?"** Autocorrelation and changing variance in the monthly differences;
   the ordinary $t$-test would understate the standard error.
5. **"Your PPO equals equal weight. Did it learn anything?"** With 2,048 timesteps and a reward of raw
   net return, the near-uniform policy is the natural outcome. The powerful test (MDE 0.017) confirms the
   agent behaves like 1/N. That is why the final plan increased training to 100,000 steps per seed, added
   seeds and introduced a variance-penalised reward.
6. **"Why is the minimum-variance portfolio's turnover so high?"** Its weights depend on a re-estimated
   covariance matrix every month, and small changes in estimates move the optimal weights a lot.
7. **"How did you choose the hyperparameters?"** Standard published defaults, fixed before testing; no
   tuning on test data. The validation year is used only for early stopping (and in the final runs, for
   the pre-specified choices).
8. **"Why a correlation graph when prices are stale?"** RQ1 showed daily correlations are depressed (the
   Epps effect). That is exactly why the plan adds weekly and monthly correlation graphs and a sector
   graph, and a graph-free network to test whether the graph helps at all.
9. **"What would make you reject H₀₂ in the final analysis?"** The same pre-specified HAC test with Holm's
   correction on the extended 120-month sample, with the graph chosen on validation data, never on test
   data.
10. **"Isn't 0.042 too small to matter?"** It is small and not significantly different from the baselines.
    I make no claim that it is. The contribution is an honest evaluation, with power analysis showing which
    effect sizes this market's data can and cannot detect.

---

## Part H. If asked what has happened since the report

The final runs were carried out under the pre-specified plan (protocol fixed 11 December 2026), on the
corrected calendar: **120 test months, 2016–2025**, with five seeds and 2026 held back untouched.

| Measure | Result |
|---|---|
| Graph models: mean IC (selected graph; graph-free GAT; Random Forest) | 0.024; 0.076; 0.061 |
| H₀₂ | Still not rejected. A graph chosen on validation data did not persist into the test year. |
| PPO Sharpe (equal weight 1.05) | 1.06, an almost uniform policy |
| Integrated GAT top-K + PPO Sharpe | 1.12 |
| H₀₃ | Still not rejected. All Holm-adjusted $p=1.00$; detectable Sharpe differences 0.14 to 0.58. |

**Say:** "The final runs confirm the prototype's conclusions under a stricter design: the graph adds no
value on this thin market, and the agent converges towards equal weights. These are now being written up."
Only raise this if asked; today's examination is of the report as submitted.
