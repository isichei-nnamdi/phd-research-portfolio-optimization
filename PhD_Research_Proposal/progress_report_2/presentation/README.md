# Presenting the Second Progress Report: Study Guide

This guide prepares you to present `presentation.pdf` (13 slides) in 5 to 7 minutes. It gives the story of the talk, what to say on each slide, a plain-language explanation of every number and term on the slides, the questions examiners are likely to ask, and practical delivery tips.

---

## 1. Before you start

**Files**

| File | Use |
|---|---|
| `presentation.pdf` | The file you present. Each click reveals the next point. |
| `presentation_handout.pdf` | One page per slide, everything visible. Print it as your own notes, or share it with the panel. |
| `presentation.tex` | The LaTeX source of the slides. |
| `make_slide_figures.py` | Rebuilds the charts from `results/tables`. |

**How to present.** Open `presentation.pdf` in a PDF viewer (Adobe Reader, SumatraPDF or the browser) and press **Ctrl+L** (Adobe) or **F5** (SumatraPDF) for full screen. Use the arrow keys or a clicker. Each press of the right arrow reveals one point; the point you are talking about is shown in teal, and points you have not reached yet appear faded. Do not worry if you click too far: press the left arrow to step back.

**How the slides guide the eye.** Points appear one at a time, so the examiners read what you are saying, not what is coming next. When you see the teal highlight move, say the next point.

**Rebuilding the slides** (only if you change something):

```
.venv\Scripts\python.exe PhD_Research_Proposal\progress_report_2\presentation\make_slide_figures.py
cd PhD_Research_Proposal\progress_report_2\presentation
pdflatex presentation
pdflatex presentation
```

---

## 2. The story in one minute

Learn this paragraph by heart. Everything else hangs on it.

> Machine learning has improved investment portfolios in big, liquid markets. The Nigerian Exchange is different: prices often do not move for days, they are capped at 10% a day, and the naira can lose half its value in a year. So I asked: does a two-stage machine-learning system, one model to choose the stocks and another to decide how much to put in each, work here? First I measured what makes the NGX different. Then I tested each stage against simple benchmarks, honestly, on years the models had never seen. The market really is different. The models are promising but not yet significantly better, and news sentiment adds nothing. And because the tests can only detect large improvements, I have a pre-registered plan to give the models a fair final test.

The talk follows a classic arc: **problem → question → method → four findings → what it means → what comes next.**

---

## 3. Timing plan (target 6 minutes)

| Slide | Title | Time | Clicks |
|---|---|---|---|
| 1 | Title | 0:15 | 0 |
| 2 | The problem | 0:40 | 5 |
| 3 | Research questions | 0:30 | 1 |
| 4 | From the proposal to today | 0:30 | 0 |
| 5 | The approach | 0:35 | 4 |
| 6 | RQ1: stale prices | 0:35 | 3 |
| 7 | RQ1: co-movement and currency | 0:35 | 3 |
| 8 | RQ2: stock selection | 0:35 | 3 |
| 9 | RQ3: allocation | 0:30 | 3 |
| 10 | RQ4: news sentiment | 0:25 | 2 |
| 11 | What the evidence says | 0:35 | 3 |
| 12 | Contributions and plan | 0:30 | 2 |
| 13 | Closing | 0:10 | 0 |
| | **Total** | **≈ 6:25** | |

If you are running short of time, shorten slides 4 and 5 (say one sentence each). Never rush slides 11 and 12: they show the panel that you understand your results.

---

## 4. Slide by slide

For each slide: **what is on it**, **what to say** (a script you can adapt, not memorise word for word), **what every number means**, and **the bridge** to the next slide.

### Slide 1: Title

**On the slide.** Thesis title, your name and registration number (PHD24DST0004), programme, date, supervisors, NSUK and CCS logos.

**Say.** "Good morning. I am Nnamdi Augustus Isichei. This is my second progress report on machine-learning-enhanced portfolio optimisation for the Nigerian Stock Exchange, supervised by Prof. Oduwole and Dr. Chaku."

**Bridge.** "Let me start with the problem."

### Slide 2: The problem

**On the slide.** Three ways the NGX differs from the markets where ML was developed; the research gap; the central question.

**Say.**
- "Machine learning has improved portfolios in the US, China and large emerging markets. But the NGX is different in three ways."
- *(click)* "First, prices go stale: many stocks go days without their price changing."
- *(click)* "Second, prices are capped: a stock cannot move more than 10% in a day."
- *(click)* "Third, the currency is unstable: the naira lost more than half its value after the exchange-rate unification in June 2023."
- *(click)* "So there is a gap: nobody has tested whether these methods work on the NGX, or what NGX data require of them."
- *(click)* "My central question is whether a two-stage ML framework can build better portfolios here."

**What the terms mean.**
- *Portfolio*: a collection of stocks an investor holds, with a share of the money in each.
- *Stale price*: the recorded price stays the same because trades happen at the same price, or are too small to move it. Data then show a return of zero even when the stock's value has changed.
- *Price cap (price limit)*: the NGX rule that a stock's price cannot rise or fall more than 10% from the previous day's close.
- *Exchange-rate unification (June 2023)*: Nigeria merged its official exchange-rate windows, and the naira fell sharply against the dollar.

**Bridge.** "I break this question into four parts."

### Slide 3: Research questions and hypotheses

**On the slide.** RQ1–RQ4 with their null hypotheses.

**Say.** "RQ1 asks what features of the NGX a machine-learning system must respect. RQ2 asks whether a Graph Attention Network picks stocks better than simple rules. RQ3 asks whether a reinforcement-learning agent allocates money better than classical methods. RQ4 asks whether news sentiment adds value. Each comes with a null hypothesis, the 'nothing special is happening' position, which I try to reject with formal tests." *(click)* "All tests are at the 5% level and corrected for multiple comparisons."

**What the terms mean.**
- *Null hypothesis (H₀)*: the default claim of "no effect" or "no difference". Evidence must be strong to reject it. Rejecting H₀ means the data show a real difference; not rejecting it means the data are not strong enough to show one.
- *5% level*: we reject H₀ only if results this extreme would happen less than 5% of the time by pure chance.
- *Corrected for multiple comparisons (Holm correction)*: when you run several tests, one may look significant by luck. The correction raises the bar to prevent that.
- *Graph Attention Network (GAT)*: a neural network that treats stocks as connected points (a network) and learns which neighbouring stocks matter most for each stock.
- *Reinforcement learning (RL), PPO*: an agent learns a rule for setting portfolio weights by trial and error, rewarded by returns after costs. PPO (Proximal Policy Optimisation) is a stable, widely used algorithm for this.
- *Sentiment*: whether news headlines about a company sound positive or negative.

**Bridge.** "The examiners at the first review asked me to show how the work has grown from the proposal, so here is that in one table."

### Slide 4: From the proposal to today

**On the slide.** Proposal (defended 2 June 2026) versus now.

**Say.** "At the proposal I planned 30 to 50 hand-picked stocks from 2015. I now use 38 of the 42 stocks that were in the NGX-30 index between 2012 and 2025, including companies that later left the index, and the longer period follows the defence feedback. Instead of one train-test split, I test seven separate years. I dropped DQN because portfolio weights are continuous. And instead of reporting averages, I test every claim formally. So far this has produced one published paper, a journal manuscript, a conference paper, and a working robo-advisor prototype."

**What the terms mean.**
- *NGX-30*: the index of the 30 largest and most liquid stocks on the NGX.
- *Including former members (survivorship-aware)*: if you only study today's members, you ignore companies that failed or were dropped, which makes the market look better than it was. This is *survivorship bias*.
- *38 of 42*: 42 stocks were members at some point; 3 have no available price history (Diamond Bank, 11 Plc, Union Bank) and 1 (GSK) had a wrong data series, so 38 are analysed.
- *Train-test split*: models learn on one period and are judged on another they have not seen.
- *DQN*: Deep Q-Network, an RL method that chooses among a fixed list of actions; it does not suit choosing weights like 13.7% or 6.2%.
- *PMLR*: Proceedings of Machine Learning Research, where the first paper was published (volume 319).

**Bridge.** "Here is how the system works and how I test it."

### Slide 5: The approach

**On the slide.** Diagram: NGX data → Stage 1 GAT → Stage 2 PPO → monthly portfolio, informed by market features (RQ1) and optionally news (RQ4); four design points.

**Say.** "Stage one, the GAT, ranks the stocks each month. Stage two, the PPO agent, decides the weights. RQ1 informs the design, and RQ4 tests whether news should feed in."
- *(click)* "Every model is compared with benchmarks a practitioner would actually use."
- *(click)* "Testing is walk-forward: a model trained on data up to 2018 is tested on 2019, retrained, tested on 2020, and so on. It never sees the year it is tested on."
- *(click)* "That gives 68 test months from 2019 to 2025."
- *(click)* "And every trade pays a transaction cost, because trading is expensive on the NGX."

**What the terms mean.**
- *Momentum (benchmark)*: buy the stocks that rose most over the last 60 trading days.
- *Random Forest (benchmark)*: a standard machine-learning model made of many decision trees; a strong non-graph competitor.
- *Equal weight (benchmark)*: put the same amount in every stock. Simple, and famously hard to beat.
- *Minimum variance (benchmark)*: the classical (Markowitz) portfolio with the lowest possible volatility.
- *Walk-forward testing*: repeated "train on the past, test on the next year" so results are genuinely out of sample, as in real investing.
- *68 test months*: the number of months with valid tests from 2019 to 2025 (16 were lost to a calendar issue, fixed in the plan on slide 12).
- *Transaction cost*: brokerage and market-impact cost of buying and selling; here 10 basis points (0.1%) per unit traded.

**Bridge.** "First, what did I find about the market itself?"

### Slide 6: RQ1 finding 1, stale prices

**On the slide.** Line chart: share of trading days with no price change, banks (dashed navy) versus other sectors (gold), 2012–2025.

**Say.**
- "On a typical NGX stock, the price does not change on 44% of trading days."
- *(click)* "Until 2017 banks and other stocks looked similar. From 2018 they split: banks still trade, with no price change on about one day in five, while other sectors have no change on about 80% of days. The NGX has become a two-tier market."
- *(click)* "Returns are also non-normal for all 37 stocks tested, and their volatility changes over time."
- *(click)* "So the first null hypothesis is rejected: NGX data break the assumptions of classical portfolio methods."

**Reading the chart.** Each point is the median stock in that group in that year. The shaded area marks the period from 2018 when the two lines separate. End labels show the 2025 values: other sectors 82%, banks 19%.

**What the terms mean.**
- *Median*: the middle value; half the stocks are above it and half below. It is not distorted by a few extreme stocks.
- *Non-normal returns*: the bell-curve assumption fails. NGX returns have fat tails (extreme days happen far more often than a bell curve predicts) and are positively skewed (big jumps up are more common than big falls). Tested with the **Jarque–Bera test**: rejected for all 37 stocks.
- *Changing volatility (ARCH effects)*: calm periods and turbulent periods cluster together. Tested with the **ARCH-LM test**: present in all 37 stocks.
- *37 stocks*: Aradel Holdings (listed 2024) has too short a history for these tests.

**Bridge.** "Stale prices have a hidden consequence."

### Slide 7: RQ1 finding 2, hidden co-movement and currency risk

**On the slide.** Left: average correlation between stocks measured daily (0.08), weekly (0.15) and monthly (0.23). Middle: Sharpe ratios 2012–2025. Right: three design rules.

**Say.**
- "When prices are stale, daily data make stocks look unrelated. Measured daily, the average correlation is 0.08; measured monthly it is 0.23. Daily data hide about two-thirds of how much stocks move together."
- *(click)* "Second, currency. In naira, the NGX looks excellent: a Sharpe ratio of 1.62. Converted to US dollars, it falls to 0.44, below the S&P 500's 0.80. Most of the naira return just compensates for the falling naira."
- *(click)* "From this I derive design rules: estimate relationships from weekly or monthly data, keep trading under control, and report results in both naira and dollars."

**What the numbers mean.**
- *Correlation*: how strongly two stocks move together, from −1 (opposite) through 0 (unrelated) to +1 (in lockstep). 0.08 means almost unrelated; 0.23 means a clear positive link.
- *Why it rises with the interval (the Epps effect)*: if a stock's price only catches up with news days later, daily changes look unrelated to other stocks, but over a month the catch-up is complete and the relationship shows.
- *Sharpe ratio*: return per unit of risk (average return divided by volatility). Higher is better. Rough guide: below 0.5 modest, around 1 good, above 1.5 excellent.
- *1.62 in naira vs 0.44 in dollars*: the same portfolio judged in two currencies. The composite earned 28.2% a year in naira but only 8.4% in dollars, with volatility rising from 16% to 27%.
- *S&P 500 (0.80)*: the main US stock index, the global benchmark. *MSCI EM (0.33)*: an emerging-markets index fund.
- *NGX composite*: an equal-weighted portfolio of the NGX-30 members on each day.

**Bridge.** "Now the models. First, choosing stocks."

### Slide 8: RQ2, graph-based stock selection

**On the slide.** Bar chart of the average monthly ranking accuracy (IC) of GAT (0.042), Random Forest (0.066) and momentum (−0.030), with 95% confidence intervals.

**Say.**
- "Each month each model ranks the stocks. The GAT ranks them with positive accuracy, and its top fifth beat its bottom fifth by 1.9% a month, the largest gap of the three."
- *(click)* "But the Random Forest is the only model whose accuracy is statistically above zero."
- *(click)* "The GAT is not significantly better than either baseline, so H₀₂ is not rejected."
- *(click)* "The reason links back to RQ1: the GAT's network of stocks is built from daily correlations, and we just saw that daily data hide most of the relationships. The graph has little to work with."

**Reading the chart.** Bar height is the average IC over 68 test months. The black vertical line is the 95% confidence interval: the range where the true average plausibly lies. If the line crosses zero (GAT, momentum), we cannot be sure the model beats random ranking; the Random Forest's line stays above zero.

**What the numbers mean.**
- *Information coefficient (IC)*: the rank correlation between the model's ranking of stocks at month-end and their actual returns the next month. 0 means no better than random; in finance an IC of 0.05 is already useful, because it is applied to many stocks every month.
- *Top-minus-bottom spread (1.9% a month)*: the average next-month return of the highest-ranked fifth of stocks minus that of the lowest-ranked fifth.
- *p-values*: GAT versus momentum p = 0.12 and versus Random Forest p = 0.25, after correction; both above 0.05, so not significant.
- *Momentum negative (−0.030)*: on the NGX in this period, last quarter's winners did not keep winning.

**Bridge.** "Second stage: deciding how much to put in each stock."

### Slide 9: RQ3, reinforcement-learning allocation

**On the slide.** Left: growth of one naira after costs for PPO (teal), equal weight (grey dashed) and minimum variance (gold). Right: average monthly trading.

**Say.**
- "The three strategies end up with similar wealth. The Sharpe ratio is 1.07 for the PPO agent, 1.07 for equal weight and 1.02 for minimum variance."
- *(click)* "None of these differences is statistically significant."
- *(click)* "The clear difference is trading: the agent changes about 5% of the portfolio a month, the classical minimum-variance portfolio about 33%. On an expensive market, that matters."
- *(click)* "Notice that the teal line sits right on top of the grey one: with its short training, the agent learned to copy equal weighting. That tells me exactly what to fix."

**What the numbers mean.**
- *Growth of 1 naira*: if you invested ₦1 at the start of the test months, what it would be worth at the end (about ₦3.6–3.8), after costs.
- *Turnover (5.3% vs 32.9% vs 3.4%)*: the share of the portfolio bought and sold in a typical month (excluding the first month of each year, when every strategy buys from cash). Lower turnover means lower costs.
- *Not significant*: tests of equal Sharpe ratios (Jobson–Korkie with Memmel correction, and Ledoit–Wolf) give p = 0.83 against minimum variance and p = 0.91 against equal weight.
- *Short training*: the agent trained for 2,048 steps per year; the plan raises this to at least 100,000.

**Bridge.** "Finally, does the news help?"

### Slide 10: RQ4, news sentiment

**On the slide.** Growth of one naira, 2021–2025, for momentum alone (navy), momentum plus news sentiment (gold dashed) and equal weight (grey).

**Say.**
- "I scored 1,947 news headlines and added their tone to a momentum strategy. Adding sentiment lowered the annual return by 1.4 percentage points."
- *(click)* "That difference is statistically zero, p = 0.78, and the sentiment version trades more."
- *(click)* "The root cause is coverage: in a typical month only about 7 of 36 stocks have any recent news. Sentiment cannot help a portfolio when most stocks have no news at all."

**What the numbers mean.**
- *VADER*: a widely used, transparent dictionary-based tool that scores a sentence from −1 (very negative) to +1 (very positive).
- *8.4x vs 7.9x vs 5.0x*: growth of ₦1 over 2021–2025 before costs; annual growth was 53.0% for momentum and 51.2% with sentiment. Both beat equal weight in return, but equal weight had the best risk-adjusted result (Sharpe 1.64).
- *p = 0.78*: the difference is well within what chance alone produces.
- *2021–2025*: the only period with enough news (coverage above 42% of trading days).

**Bridge.** "Let me bring the four results together, and be precise about what they mean."

### Slide 11: What the evidence says, and what it cannot yet say

**On the slide.** Scorecard of H₀₁–H₀₄ with decisions, and the smallest effect each test could detect.

**Say.**
- "One hypothesis is rejected: the NGX breaks the classical assumptions. Three are not rejected."
- *(click)* "One of these is strong evidence: the test of PPO against equal weight could detect a difference in Sharpe ratio as small as 0.02, so we can be confident the agent really behaves like equal weighting."
- *(click)* "The others are weak tests. With 68 months, the GAT would have needed to beat the Random Forest by 0.06 in IC, and the agent to beat minimum variance by 0.6 in Sharpe ratio, to be detected."
- *(click)* "So 'not rejected' here means no evidence of a large improvement, not proof that machine learning cannot help."

**What the numbers mean.**
- *Smallest effect the test could detect (minimum detectable effect, MDE)*: the smallest true difference that a test would catch 80% of the time at the 5% level. If the real improvement is smaller than this, the test will usually miss it. It depends on how many months you have and how noisy the data are.
- *Statistical power*: the probability that a test detects an effect that really exists. Low power means a real improvement could be missed.
- *14 points a year (sentiment)*: sentiment would have to add about 14 percentage points of annual return to be detectable.

**Bridge.** "That leads to what I have contributed and how I will finish."

### Slide 12: Contributions and plan

**On the slide.** Contributions (left), the pre-registered plan (right), timeline to Q2 2027.

**Say.**
- "My contributions so far: the first machine-learning-oriented, survivorship-aware map of the NGX; the first formal tests of graph selection, RL allocation and news sentiment on an African market; and three papers."
- *(click)* "To give the models a fair final test, I have written the plan down before running it. Fixing a calendar issue and starting in 2016 takes the tests from 68 to about 120 months. The graph will use weekly and monthly data, with a check that removes the graph entirely. The agent will train 50 times longer and choose only among the GAT's top stocks, which is the two-stage system itself. And 2026, which no model has seen, is kept back as a final confirmation."
- *(click)* "The final experimentation runs through the first quarter of 2027: data fixes and final runs in January, the integrated system in February and the untouched 2026 confirmation test in March. The second quarter is for completion: the robo-advisor and writing in April, pre-defence in May and submission in June 2027."

**What the terms mean.**
- *Pre-registered plan*: decisions fixed before seeing the final results, so the results cannot be tuned to look good. Examiners value this highly.
- *Calendar issue*: the data included public holidays, which removed 16 test months; fixing it recovers them.
- *Graph-free check*: the same network with the stock connections removed. If the GAT beats it, the graph genuinely adds value.
- *Confirmation year*: a "hold-out" period used only once, at the end, for an honest final test.

**Bridge.** "Let me close."

### Slide 13: Closing

**On the slide.** "On a thin market, ML adds value by respecting the data", followed by thank you.

**Say.** "On a thin market like the NGX, machine learning adds value less through clever prediction than by respecting the data: inputs that allow for stale prices, controlled trading, and evaluation in more than one currency. Thank you. I welcome your questions and comments."

Then stop talking and wait. Do not fill the silence.

---

## 5. Glossary (plain language)

| Term or symbol | Plain meaning |
|---|---|
| **NGX** | Nigerian Exchange, formerly the Nigerian Stock Exchange |
| **NGX-30** | Index of the 30 largest and most liquid NGX stocks |
| **Return** | Percentage gain or loss over a period |
| **Volatility** | How much returns swing up and down; measured by the standard deviation |
| **CAGR** | Compound annual growth rate: the steady yearly growth that gives the same final wealth |
| **Sharpe ratio** | Return per unit of risk (average return ÷ volatility); higher is better |
| **Maximum drawdown** | Largest fall from a peak to a trough; the worst loss an investor would have suffered |
| **Turnover** | Share of the portfolio bought and sold at a rebalancing; drives trading costs |
| **Basis point (bp)** | 0.01%; 10 bp = 0.1% |
| **Correlation** | How strongly two returns move together, from −1 to +1 |
| **Information coefficient (IC)** | Rank correlation between a model's predicted ranking and actual next-month returns |
| **Quintile spread** | Return of the top fifth of ranked stocks minus the bottom fifth |
| **Zero-return day** | A day on which a stock's closing price did not change |
| **Amihud illiquidity ratio** | How much the price moves per naira traded; higher = less liquid |
| **Fat tails / kurtosis** | Extreme days happen more often than a bell curve predicts |
| **Skewness** | Asymmetry of returns; positive = more large jumps up than down |
| **GARCH** | Model of volatility that clusters (calm and stormy periods) |
| **Leverage effect** | Volatility rising more after falls than after rises; absent on the NGX |
| **Epps effect** | Correlations look smaller when measured over very short intervals |
| **Survivorship bias** | Overstating performance by studying only companies that survived |
| **Point-in-time** | Using only information available at that date, including which stocks were in the index |
| **Walk-forward test** | Train on the past, test on the next period, roll forward |
| **Out of sample** | Data the model did not see in training |
| **GAT** | Graph Attention Network: learns which related stocks matter for each stock |
| **Random Forest** | Many decision trees averaged; a strong standard ML model |
| **Momentum** | Strategy of buying recent winners |
| **PPO** | Proximal Policy Optimisation: a stable reinforcement-learning algorithm |
| **DQN** | Deep Q-Network: RL for a fixed list of actions; not suited to continuous weights |
| **Equal weight** | Same amount in every stock |
| **Minimum variance** | Classical portfolio with the lowest possible volatility |
| **VADER** | Dictionary-based tool that scores text sentiment from −1 to +1 |
| **H₀ (null hypothesis)** | The "no effect" claim that a test tries to reject |
| **p-value** | How likely a result this extreme is if H₀ were true; below 0.05 = significant |
| **95% confidence interval** | Range in which the true value plausibly lies |
| **HAC (Newey–West) test** | A test that stays valid when monthly results are correlated over time |
| **Holm correction** | Adjusts p-values when several tests are run together |
| **Jarque–Bera test** | Tests whether returns follow a normal (bell-curve) distribution |
| **ARCH-LM test** | Tests whether volatility clusters |
| **Ljung–Box test** | Tests whether today's return is related to past returns |
| **MDE** | Minimum detectable effect: smallest difference a test could reliably detect |
| **Statistical power** | Chance a test detects an effect that truly exists |
| **Design science research** | Research that builds and rigorously evaluates a useful artefact |

---

## 6. Questions the examiners are likely to ask

Answer in two or three sentences, then stop. If you do not know, say so and say how you would find out.

**1. "Three of your four hypotheses were not rejected. Has the study failed?"**
No. The study asks whether these methods work on a thin frontier market, and a carefully tested "not yet" is a valid answer. Each null result has a mechanism I can explain (stale correlations, short training, sparse news), the tests have honest power analysis, and the plan addresses each mechanism. The agent's lower turnover is also a significant, practical result.

**2. "Isn't 68 months too few?"**
Yes, for detecting small effects, and the power analysis on slide 11 quantifies this. The pre-registered plan recovers 16 lost months and starts the tests in 2016, giving about 120 months, plus 2026 as an untouched confirmation year.

**3. "How do you know you are not tuning the models until they look good?"**
The final changes were written down on 16 November 2026, before any final run, and are justified by the data audit and RQ1 findings rather than test results. Model choices are made on validation years only, every variant tried is reported, and 2026 is used once at the end.

**4. "Why did you change from DQN and PPO to PPO only?"**
Portfolio weights are continuous numbers. DQN chooses from a fixed list of actions, so it would either force coarse weights or need an enormous list. PPO handles continuous weights directly and trains stably.

**5. "Why is the Random Forest better than your GAT?"**
On this market, a stock's own features carry more information than its neighbours'. The GAT's graph was built from daily correlations, which RQ1 shows hide about two-thirds of co-movement, so the network has few genuine links. The plan builds the graph from weekly and monthly data and adds a graph-free version to isolate the graph's value.

**6. "Why did the agent just copy equal weighting?"**
With only 2,048 training steps per year, it barely moved from its starting policy, which spreads weight evenly. The plan raises training to at least 100,000 steps, checks convergence, uses a risk-adjusted reward and averages five random seeds.

**7. "Why exclude GSK and three other stocks? Does that bias the results?"**
GSK's only available price file belonged to a different instrument (a GSK plc depositary receipt), so it was wrong data. Diamond Bank, 11 Plc and Union Bank have no available history because they delisted or merged. Because firms that delist often perform poorly first, some survivorship bias may remain; I state this as a limitation and am seeking their histories.

**8. "Your currency result changed from the first report. Why?"**
The original exchange-rate series was an annual average spread evenly across each year, which put devaluations in the wrong months. I replaced it with a cleaned daily series. The main conclusion holds (in dollars, the NGX underperforms the S&P 500), and the corrected numbers are in the report and the journal manuscript.

**9. "Why VADER and not a finance-specific model like FinBERT?"**
VADER is transparent and reproducible and needs no labelled Nigerian data, which does not exist, so it is a clean baseline. The problem is coverage, not the scorer: most stocks have no recent news. One finance-specific robustness check is in the plan.

**10. "What is your contribution to knowledge?"**
The first survivorship-aware, ML-oriented characterisation of the NGX; the first formal out-of-sample tests of graph-based selection, RL allocation and news sentiment on an African market; and a reproducible pipeline and evaluation protocol. Three papers so far, one published.

**11. "What does a practitioner learn from this?"**
Compare any model-based strategy with simple equal weighting after costs before adopting it; do not judge risk from daily data alone on the NGX; and judge returns in real or dollar terms, not only nominal naira.

**12. "Why use a zero risk-free rate in the Sharpe ratio?"**
It puts strategies and currencies on the same basis for comparison. The final analysis will use Nigerian Treasury bill yields for naira results.

---

## 7. Delivery tips

1. **Rehearse aloud with a timer three times.** Aim for 6 minutes; that leaves a buffer.
2. **Talk to the panel, not the screen.** Glance at the slide only to click.
3. **One idea per click.** Click, pause half a second, then speak. The highlight does the pointing for you.
4. **Lead with the message, then the number.** Say "Daily data hide most of the co-movement: 0.08 daily versus 0.23 monthly", not the reverse.
5. **Round in speech.** Say "about 44%" and "roughly a third"; the exact numbers are on the slides.
6. **Own the null results confidently.** Use the words "honestly tested", "not yet", "and here is why". Never apologise for them.
7. **Slow down on slide 11.** It shows you understand statistics; it will impress examiners more than any single result.
8. **End on the closing message, then stop.** Silence after "thank you" is normal.
9. **Bring the printed handout** (`presentation_handout.pdf`) with this guide's key numbers pencilled in.

### Numbers to know by heart

| Fact | Number |
|---|---|
| Stocks analysed / NGX-30 members 2012–2025 | 38 / 42 |
| Typical days with no price change | 44% |
| Non-bank vs bank, 2025 | 82% vs 19% |
| Correlation daily → monthly | 0.08 → 0.23 |
| Sharpe in naira → dollars (S&P 500) | 1.62 → 0.44 (0.80) |
| Test months now → planned | 68 → about 120 |
| IC: GAT, Random Forest, momentum | 0.042, 0.066, −0.030 |
| Sharpe: PPO, equal weight, min. variance | 1.07, 1.07, 1.02 |
| Monthly turnover: PPO vs min. variance | 5% vs 33% |
| Sentiment effect | −1.4 points a year, p = 0.78 |
| News coverage | about 7 of 36 stocks a month |
| Proposal defence | 2 June 2026 |
