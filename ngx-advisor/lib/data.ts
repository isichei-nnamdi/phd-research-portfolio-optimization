// ── Prototype results reported in Progress Report 2 (December 2026) ─────────────

export const RESEARCH_METRICS = {
  panel:       { stocks: 38, years: 14, tradingDays: 3653, startYear: 2012, endYear: 2025 },
  // Pooled over 68 test months: results/tables/gat_walkforward_metrics.csv (weighted by months)
  gat:         { ic: 0.042, quintileSpread: 1.87, folds: 7, rfIC: 0.066, momIC: -0.030 },
  // Pooled 68 test months at 10 bps one-way cost: results/tables/ppo_walkforward_cost_sensitivity.csv
  ppo:         { sharpe: 1.071, cagr: 25.57, turnover: 15.1, maxDD: -39.88, winRate: 61.8 },
  mvo:         { sharpe: 1.024, cagr: 26.39, turnover: 39.8, maxDD: -40.51 },
  ew:          { sharpe: 1.072, cagr: 25.43, turnover: 13.4, maxDD: -39.64 },
  // RQ4, 2021-2025: results/tables/sentiment_increment_metrics_2021_2025.csv
  sentiment:   { tStat: -0.282, pValue: 0.78, ci: [-11.1, 8.3] as [number, number] },
  publication: { venue: 'PMLR Vol. 319', event: 'IndabaX Nigeria 2026', year: 2026 },
};
