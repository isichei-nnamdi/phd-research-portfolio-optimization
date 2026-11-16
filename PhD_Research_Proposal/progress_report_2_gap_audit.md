# Gap Audit: Progress Report 1 against the NSUK SPGS Guidelines (2023/24)

Basis: *Guidelines on Postgraduate Research Reports* (SPGS, NSUK), general five-chapter structure, British English.
Audited: `main.tex` / `main.pdf` (Progress Report 1, 6 October 2026, 54 pages) and the proposal sources
(`Chapter1.tex`, `Chapter2_part1.tex`, `Chapter2_part2.tex`, `Chapter3_part1.tex`, `Chapter3_part2.tex`).

Severity: **Critical** = likely reason for the examiners' complaint; **Major** = clear guideline breach;
**Minor** = polish.

---

## 1. Root cause of the examiners' complaint

| Finding | Evidence | Severity |
|---|---|---|
| Chapter 2 of the progress report contains **only the research-gap analysis**. The Conceptual Framework, Empirical Review and Theoretical Framework from the proposal were dropped. | `main.tex` inputs `Chapter2_updated.tex`, which is a patch file: its header says it should *replace the gap section inside* `Chapter2_part2.tex` while keeping everything before it. It was input on its own and became a chapter titled "Research Gap Analysis" (6 pages). | Critical |
| Chapter 3 shrank from the proposal's full methodology to a summary. | Proposal Ch3: about 1,380 lines and 60 numbered equations. Progress report Ch3: 376 lines and 9 equations. Data cleaning, outlier treatment, normalisation, technical indicators, graph construction, MDP formulation, evaluation metrics and baseline strategies are all missing. | Critical |
| The literature base is thin. | The progress report cites **19 distinct sources**. Even the proposal cites only **27** (about 240 citation commands, mostly repeats), and three proposal keys (`fama1970`, `kahneman1979`, `ross1976`) are missing from `references.bib`. Chapter 4 cites 2 sources; Chapter 3 cites 4. A PhD review normally draws on 100 or more sources. | Critical |
| No Chapter Five. | `Thesis_end` is commented out; Ch1 §1.9 calls Chapter 5 "planned". | Major |
| The report does not trace the work from proposal to progress. | Changes since the proposal are not explained: the sample went from 2015–2025 with 30–50 stocks to 2012–2025 with 39 stocks; RL went from DQN + PPO to PPO only; sentiment went from "conditional" to completed. The examiners expected exactly this elaboration. | Critical |

**Conclusion.** The examiners saw a report that *replaced* the proposal rather than *built on* it. Progress Report 2 must
contain the full proposal Chapters 1–3, updated, plus Chapter 4 (results) and Chapter 5.

---

## 2. Preliminary pages (Guidelines §2.2)

| Required, in order | Progress Report 1 | Action |
|---|---|---|
| Cover page (title, name, reg. no., degree, date) | Missing | Add |
| Title page (with partial-fulfilment statement, Department/Faculty or Centre address) | Present | Keep; start Roman numbering at i |
| Declaration (signature, full name, reg. no.) | Missing | Add |
| Certification (signature lines: Chair and Member of Supervisory Committee, HOD, Internal Examiner, Dean of Faculty, External Examiner, Dean SPGS) | Missing | Add (adapt to the Centre's titles, e.g. Director) |
| Dedication | Missing | Add (optional content, but the page is listed) |
| Acknowledgements | Missing | Add |
| Abstract (≤ 350 words, single-spaced, one paragraph: background, purpose, methodology, results, conclusion) | About 373 words; the conclusion/recommendation element is weak | Cut to ≤ 350 and end with an explicit conclusion sentence |
| Table of Contents | Present | Regenerate |
| List of Tables / List of Figures | Present | Keep |
| List of Symbols/Acronyms | Missing (the report uses GAT, PPO, MVO, IC, HAC, VADER, NGX, DSR…) | Add |
| List of Appendices | Missing | Add, with appendices lettered A, B, C |

Keywords: 15 are listed. Six or fewer is the guideline's norm (§2.1(b)); trim to six.

---

## 3. Typing and format (Guidelines §1.3–1.7)

| Item | Status |
|---|---|
| A4, margins 4 / 2 / 2.5 / 2 cm, double spacing, 12 pt Times | Compliant (`geometry`, `setspace`, `mathptmx`) |
| Two-line centred chapter headings ("CHAPTER ONE" / "INTRODUCTION") | Compliant |
| Bold, title-case, flush-left section headings | Compliant |
| Roman then Arabic numbers, centred at the bottom | Compliant |
| Figures, tables and equations numbered within chapters; equation numbers at the right margin | Compliant |
| Block paragraphs | Compliant (no indent, 12 pt gap) |
| No personal pronouns | Compliant (none found in Chapters 1–4) |
| British English used consistently | **Minor breach**: the title page says "OPTIMIZATION"; everything else uses "optimisation". Fix the title. |
| Heading numbering error | **Minor**: "Gap 5" is a subsection (2.4.1) while Gaps 1–4 and 6 are sections |
| Coloured hyperlinks | **Minor**: blue/cyan links print as coloured text; use `hidelinks` for the printed copy |
| Appendices | None. Add appendices for the full stock list, hyperparameters, extra tables and code availability |

---

## 4. Chapter One: Introduction (general structure §3.1)

| Required section | Status | Action |
|---|---|---|
| 1.1 Background to the Study | Present | Keep and update with current data |
| 1.2 Statement of the Problem | Present | Make the gap explicit and end with a clear problem statement |
| 1.3 Research Questions | Present (4 RQs) | Keep the approved wording |
| 1.4 Objectives of the Study | Present but **misaligned**: Objective 1 = RQ4, Objective 2 = RQ1, and so on. Objectives 5–6 (integrated framework, robo-advisor) have no RQ. | Renumber so Objective *k* answers RQ*k* (the guideline says each RQ must have a matching objective). Keep Objectives 5–6 under the overall aim, or tie them to the central question. |
| 1.5 Statement of the Hypothesis | Present but argues *against* hypotheses; only RQ3 has a null | The general structure lists this section and says a hypothesis is preferable to a research question. State a null hypothesis for each RQ (H₀₁–H₀₄) that the analysis actually tests (see §7) |
| 1.6 Significance of the Study | Present (5 subsections) | Keep |
| 1.7 Scope of the Study | Present | Update the period, population and setting to the final panel |
| 1.8 Definition of Operational Terms and Acronyms | **Missing** | Add (GAT, PPO, point-in-time panel, survivorship bias, walk-forward, IC, Sharpe ratio, turnover, zero-return day, etc.) |
| Extras: "Achieved Progress" (1.8) and "Structure of the Dissertation" (1.9) | Not in the guideline structure | Move progress into a dedicated progress section (proposed in §9) and keep a short chapter-structure paragraph at the end of 1.7 or 1.8 |

---

## 5. Chapter Two: Literature Review (general structure §3.2)

| Required section | Status in Progress Report 1 | Source available | Action |
|---|---|---|---|
| 2.1 Conceptual Framework, one subsection per concept in the title | Missing | `Chapter2_part1.tex` (data, indicators, correlation, macro, sentiment, GNN, RL, rebalancing) | Restore it, restructured around the **concepts in the title**: portfolio optimisation; machine learning / deep learning; stock pre-selection; dynamic asset allocation; two-stage framework; emerging/frontier markets and the NGX. Add a conceptual-framework diagram |
| 2.2 Empirical Review | Missing | `Chapter2_part2.tex` §Empirical Review, including the summary table of studies | Restore and extend with the 27 verified 2021–2026 studies from the journal manuscript. Review **critically**, as §2.2 requires: design, data/sample, variables, confounders, weaknesses and suggestions for each closely related study, not a list |
| 2.3 Theoretical Framework | Missing | `Chapter2_part2.tex` (MPT, APT, EMH, behavioural finance, RL theory, GNN theory) | Restore; for each theory, state how it underpins a specific RQ |
| 2.4 Summary (gap) | Only this part was present | `Chapter2_updated.tex` | Keep the six gaps as 2.4 and fix the Gap 5 numbering |

---

## 6. Chapter Three: Research Methodology (general structure §3.3)

| Required section | Status | Action |
|---|---|---|
| 3.1 Research Design (type stated) | Present but brief (DSR, quantitative) | Restore the proposal's framework diagram, philosophy and approach; state the design types: design science research with quantitative, longitudinal, experimental (ablation) components |
| 3.2 Population, Sample and Sampling Technique | Partial ("Study Sample and Data Collection") | Define the **population** (all NGX-listed equities), the **sampling frame** (NGX-30 constituents 2012–2025) and the **technique** (purposive / criterion-based, with point-in-time membership to remove survivorship bias), with inclusion and exclusion criteria |
| 3.3 Methods of Data Collection | Partial | Restore the proposal's data sources, data quality and validation subsections; add instrument reliability (data-source cross-checks) |
| 3.4 Technique for Data Analysis and Model Specification, **for each RQ** | GAT (RQ1), PPO (RQ2) and sentiment (RQ3) are summarised. **RQ4 has no analysis method in either the proposal or Progress Report 1** (Jarque–Bera, ARCH-LM, GARCH/EGARCH/GJR, Amihud, zero-return measures, variance ratios, correlation at three frequencies, Fama–MacBeth, currency adjustment) | Restore the full GAT/MDP/PPO specification from `Chapter3_part2.tex` and **add the RQ4 statistical methods** (available from the journal manuscript). Order: 3.4.1 RQ1 … 3.4.4 RQ4 |
| 3.5 Justification of Methods | **Missing** | Add: why GAT over GCN/LSTM, why PPO over DQN (the proposal had both), why walk-forward, why VADER, why the HAC tests |
| Not required, currently present | "Prototype Limitations and Planned Extensions" | Move to Chapter 5 (Limitations / remaining work) |

---

## 7. Chapter Four: Data Presentation and Analysis (general structure §3.4)

| Required | Status | Action |
|---|---|---|
| 4.1 Data Presentation (tables and figures, described) | Mixed into the RQ sections | Make 4.1 the descriptive presentation of the panel, macro and sentiment data |
| 4.2 Data Analysis and Results, **in ascending order of objectives**, one subsection per RQ/hypothesis, with acceptance or rejection of each null | Order is RQ4, RQ1, RQ2, RQ3. Only RQ3 has a formal test; RQ1 and RQ2 have no significance tests | Present 4.2.1–4.2.4 in objective order (after the realignment in §4). For each, state H₀ and the decision. Add tests for RQ1 (IC t-test / Newey–West on the spread) and RQ2 (Jobson–Korkie/Memmel or bootstrap Sharpe difference, Diebold–Mariano) |
| 4.3 Discussion of Findings: opens with support or non-support of each hypothesis; compares with other studies; theoretical implications | Discussions sit inside each RQ and cite only 2 studies | Make a separate 4.3 that links findings to the Chapter 2 literature and theories |
| Consistency | Panel = **39** stocks here, **38** in the journal manuscript; the PMLR paper is cited with a different title (Ch1 §1.8) from the published one | Reconcile the numbers and use the exact published title |

---

## 8. Chapter Five: Summary, Conclusion and Recommendations (§3.5)

Missing entirely. For a progress report it should contain:
- 5.1 Summary (Chapters 1–4 and findings to date, by RQ)
- 5.2 Conclusion (per hypothesis; mark what is final and what is provisional)
- 5.3 Recommendations
- 5.4 Limitations of the Study
- 5.5 Suggestions for Further Studies

Also add a **Contribution to Knowledge** section. It is optional for this structure but strongly expected at PhD level, and compulsory in some NSUK units.

---

## 9. References, ethics and integrity

| Item | Status | Action |
|---|---|---|
| APA 7th style | Uses `apacite` (APA 6-era layout) | Switch to `biblatex` with `style=apa`, the true APA 7th, or confirm that `apacite` is accepted |
| Reference coverage | 19 sources cited (27 in the proposal) | Merge the proposal bib with the verified journal (65), IndabaX 2026 and IndabaX 2027 bibliographies, then add sources until the review is comprehensive |
| Similarity report ≤ 20% | Not mentioned | Run Turnitin before submission. Text reused from the PMLR paper and the journal manuscript must be cited, or the similarity score will rise |
| Ethics | Secondary market data only | Add a short ethics note: no human participants, public data, licence terms of the data sources |

---

## 10. Proposed outline for Progress Report 2 (general structure)

```
Preliminary pages: Cover, Title, Declaration, Certification, Dedication, Acknowledgements,
Abstract (≤350 words), Table of Contents, List of Tables, List of Figures,
List of Symbols/Acronyms, List of Appendices

CHAPTER ONE  INTRODUCTION
1.1 Background to the Study
1.2 Statement of the Problem
1.3 Research Questions                (RQ1–RQ4, approved wording)
1.4 Aim and Objectives of the Study   (Objective k ↔ RQk; plus framework and artefact objectives)
1.5 Statement of the Hypotheses       (H01–H04)
1.6 Significance of the Study
1.7 Scope of the Study
1.8 Definition of Operational Terms and Acronyms

CHAPTER TWO  LITERATURE REVIEW
2.1 Conceptual Framework   (2.1.1 … one per concept in the title, plus a diagram)
2.2 Empirical Review       (2.2.1 … by theme, critical, with 2021–2026 studies; summary table)
2.3 Theoretical Framework  (2.3.1 MPT, 2.3.2 APT, 2.3.3 EMH/AMH, 2.3.4 Behavioural finance,
                            2.3.5 RL theory, 2.3.6 GNN theory)
2.4 Summary of Literature and Research Gaps

CHAPTER THREE  RESEARCH METHODOLOGY
3.1 Research Design
3.2 Population, Sample and Sampling Technique
3.3 Methods of Data Collection
3.4 Technique for Data Analysis and Model Specification  (3.4.1 RQ1 … 3.4.4 RQ4; 3.4.5 walk-forward
                                                           evaluation and metrics)
3.5 Justification of Methods
3.6 Changes since the Approved Proposal   (table: proposal → now → reason)  [department-specific subsection]

CHAPTER FOUR  DATA PRESENTATION AND ANALYSIS
4.1 Data Presentation
4.2 Data Analysis and Results  (4.2.1 … 4.2.4 by objective, each ending with the H0 decision)
4.3 Discussion of Findings

CHAPTER FIVE  SUMMARY, CONCLUSION AND RECOMMENDATIONS
5.1 Summary
5.2 Conclusion
5.3 Recommendations
5.4 Limitations of the Study
5.5 Contribution to Knowledge
5.6 Suggestions for Further Studies
5.7 Work Completed and Remaining Work Plan   (milestones, publications, timeline)

References (APA 7th)
Appendices A, B, C …
```

## 11. Decisions taken (15 November 2026)

1. **Market characterisation becomes RQ1.** New order, with Objective k answering RQk:

   | New | Old | Question |
   |---|---|---|
   | RQ1 | RQ4 | What distinctive structural and behavioural characteristics of the NGX (return distributions, volatility patterns, liquidity constraints, correlation structure) necessitate specialised portfolio optimisation approaches? |
   | RQ2 | RQ1 | How does GAT-based stock pre-selection compare with conventional technical-analysis and machine-learning baselines on the NGX? |
   | RQ3 | RQ2 | What is the comparative performance of a PPO reinforcement-learning agent against minimum-variance MVO and equal-weight benchmarks on the NGX? |
   | RQ4 | RQ3 | To what extent does Nigerian financial news sentiment improve portfolio performance beyond price-based features alone? |

   Objectives 5 (integrated two-stage framework) and 6 (robo-advisor DSR artefact) serve the overall aim.
   Note: code, folders and the journal paper still use the old labels (e.g. `rq4_ngx_characterisation`).
   The report should use only the new labels, and Section 3.6 should mention the renumbering.

2. **Null hypotheses (draft, to be agreed with the supervisors):**

   | | Null hypothesis | Test and decision rule |
   |---|---|---|
   | H0₁ | Daily returns of NGX equities are normally distributed, serially uncorrelated and free of conditional heteroskedasticity. | Jarque–Bera, Ljung–Box / Lo–MacKinlay variance ratio, ARCH-LM, for each stock at 5%, with Holm correction; H0₁ is rejected if rejected for most stocks. |
   | H0₂ | There is no significant difference between the out-of-sample predictive ability (monthly rank information coefficient) of GAT pre-selection and that of the 60-session momentum and Random Forest baselines. | Newey–West t-test on the monthly IC differences, 5% level. |
   | H0₃ | There is no significant difference between the out-of-sample Sharpe ratio of the PPO portfolio and those of the minimum-variance MVO and equal-weight portfolios. | Jobson–Korkie test with Memmel correction, plus a Ledoit–Wolf (2008) bootstrap Sharpe-difference test, 5% level. |
   | H0₄ | Adding news-sentiment features does not significantly change out-of-sample portfolio returns relative to the price-only model. | Newey–West (HAC) t-test on the monthly return difference, 5% level. **Already tested: not rejected.** 2021–2025, GSK excluded: t = −0.28, p ≈ 0.78 (was t = −0.82 with GSK). |

   H0₂ and H0₃ tests have **not been run yet**; the prototype results report point estimates only.

3. **Certification page.** Use the guideline's seven signatories: Chairman, Supervisory Committee; Member,
   Supervisory Committee; Head of Department; Internal Examiner; Dean of Faculty; External Examiner; Dean, SPGS.

4. **References.** Switch to `biblatex` with `style=apa` (APA 7th) and the `biber` backend. This matches
   Guidelines §4.1 ("latest edition" of APA for Natural and Applied Sciences and as the default). Installed:
   biber 2.21 and biblatex-apa.

5. **Panel size: verified.**
   - `data/processed/model_inputs/membership_used.csv` lists **39** NGX-30 members, 2012–2025: 30 current,
     8 left through rebalancing, 1 delisted.
   - The GSK price file is `GSK plc DRC Stock Price History.csv`, a depositary-receipt series that runs to
     December 2025, although GSK left the NGX-30 in September 2018. It is not the NGX-listed stock.
   - The journal analysis therefore uses 38 stocks with valid prices (37 for stock-level statistics, since
     Aradel listed in 2024).
   - The thesis pipeline (`ngx_returns_wide.csv`, 39 columns) still includes the GSK series. GSK's point-in-time
     membership ends in 2018, so it can enter only the GAT/PPO *training* windows of the 2019–2025
     walk-forward folds, not the test months.
   - **Reporting convention:** a universe of 39 NGX-30 constituents; 38 with valid NGX price data. Either
     re-run the RQ2–RQ4 prototypes without GSK, or state its training-window inclusion as a limitation.
