"""Extended NGX market characterisation (RQ4) for the journal version of the IndabaX 2026 paper.

Extends the conference analysis (22 stocks, 2015-2025) to the 39-stock point-in-time NGX-30
panel (2012-2025) and adds: thin-trading measures (zero-return days, Amihud), daily price-limit
clustering, asymmetric GJR-GARCH with Student-t errors, Lo-MacKinlay variance-ratio tests,
correlation by sampling frequency (non-synchronous trading), rolling correlation, a
Fama-MacBeth liquidity-return test, and naira- vs US-dollar-denominated composite returns.

Data cleaning (documented in the paper):
  * GSK is excluded: the source file is a GSK plc depositary-receipt series, not the NGX stock.
  * Daily simple returns with |r| > 20% are set to missing as suspected unadjusted corporate
    actions or data errors (the NGX daily price limit is +/-10%).

Outputs: results/tables/rq4_journal/*.csv
Run:     .venv/Scripts/python.exe scripts/rq4_journal_analysis.py
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from arch import arch_model
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.stats.sandwich_covariance import cov_hac
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "tables" / "rq4_journal"
OUT.mkdir(parents=True, exist_ok=True)

EXCLUDE = ["GSK"]
ERROR_THRESHOLD = 0.20
MIN_OBS = 500

SECTOR_OF = {
    **{t: "Financial" for t in ["ZENITHBANK", "GTCO", "ACCESSCORP", "FBNH", "UBA", "STANBIC", "FIDELITYBK", "FCMB", "ETI", "WEMABANK", "STERLINGNG"]},
    **{t: "Consumer" for t in ["NESTLE", "DANGSUGAR", "NB", "INTBREW", "BUAFOODS", "FLOURMILLS", "CADBURY", "UNILEVE", "PZ", "HONYFLOUR", "GSK"]},
    **{t: "Oil & Gas" for t in ["SEPLAT", "OANDO", "TOTAL", "CONOIL", "ARADEL"]},
    **{t: "Industrial" for t in ["DANGCEM", "BUACEMENT", "WAPCO", "GEREGU", "PRESCO", "JBERGER"]},
    **{t: "ICT" for t in ["MTNN", "AIRTELAFRI"]},
    **{t: "Conglomerate & Agro" for t in ["TRANSCORP", "NASCON", "OKOMUOIL", "LIVESTOCK"]},
}
BANKS = ["ZENITHBANK", "GTCO", "ACCESSCORP", "FBNH", "UBA", "STANBIC", "FIDELITYBK", "FCMB", "ETI", "WEMABANK", "STERLINGNG"]


def load():
    prices = pd.read_csv(ROOT / "data/processed/ngx_prices_wide.csv", index_col=0, parse_dates=True)
    volume = pd.read_csv(ROOT / "data/processed/ngx_volume_wide.csv", index_col=0, parse_dates=True)
    prices, volume = prices.drop(columns=EXCLUDE), volume.drop(columns=EXCLUDE)
    ret = prices.pct_change(fill_method=None)
    flagged = ret.abs() > ERROR_THRESHOLD
    flags = ret[flagged].stack().dropna().rename("return").reset_index()
    flags.columns = ["date", "ticker", "return"]
    ret = ret.mask(flagged)
    members = pd.read_csv(ROOT / "data/processed/model_inputs/membership_used.csv", parse_dates=["Entry_Date", "Exit_Date"])
    members = members[~members.Symbol.isin(EXCLUDE)]
    # Daily NGN per USD (scripts/build_daily_fx.py). The macro panel's NGN_USD.csv is an interpolated
    # annual average and misses the timing of devaluations, so it is not used for currency conversion.
    fx = pd.read_csv(ROOT / "data/external/ngn_usd_daily.csv", index_col=0, parse_dates=True)["NGN_USD"]
    return prices, volume, ret, flags, members, fx


def variance_ratio(x: np.ndarray, q: int) -> tuple[float, float]:
    """Lo-MacKinlay (1988) variance ratio with heteroskedasticity-robust z*."""
    x = x[~np.isnan(x)]
    n = len(x)
    mu = x.mean()
    d = x - mu
    var1 = (d ** 2).sum() / (n - 1)
    sums = np.convolve(x, np.ones(q), "valid") - q * mu
    m = q * (n - q + 1) * (1 - q / n)
    vr = (sums ** 2).sum() / m / var1
    denom = (d ** 2).sum() ** 2
    theta = sum((2 * (q - j) / q) ** 2 * n * ((d[j:] ** 2) * (d[:-j] ** 2)).sum() / denom for j in range(1, q))
    return vr, np.sqrt(n) * (vr - 1) / np.sqrt(theta)


def nw_t(series: pd.Series, lags: int = 3) -> tuple[float, float]:
    y = series.dropna().to_numpy()
    model = sm.OLS(y, np.ones((len(y), 1))).fit()
    se = float(np.sqrt(cov_hac(model, nlags=lags)[0, 0]))
    return float(y.mean()), float(y.mean() / se)


def stock_table(prices, volume, ret):
    rows = []
    for t in ret.columns:
        r = ret[t].dropna()
        if len(r) < MIN_OBS:
            continue
        lr = np.log1p(r)
        p = prices[t].dropna()
        v = volume[t].reindex(r.index)
        dollar = (prices[t] * volume[t]).reindex(r.index)
        amihud = (r.abs() / dollar.where(dollar > 0)).dropna() * 1e6
        var95 = r.quantile(0.05)
        row = {
            "ticker": t, "sector": SECTOR_OF[t], "first": r.index[0].date(), "last": r.index[-1].date(), "n": len(r),
            "ann_ret": r.mean() * 252, "ann_vol": r.std() * np.sqrt(252), "skew": stats.skew(r), "exkurt": stats.kurtosis(r),
            "jb_p": stats.jarque_bera(r).pvalue, "var95": var95, "cvar95": r[r <= var95].mean(),
            "limit_share": ((r.abs() >= 0.095) & (r.abs() <= 0.105)).mean(),
            "zero_ret": (r == 0).mean(), "zero_vol": (v == 0).mean(), "vol_cv": v.std() / v.mean(),
            "med_mean": v.median() / v.mean(), "amihud": amihud.mean(),
            "ac1": lr.autocorr(1), "lb10_p": acorr_ljungbox(lr, lags=[10])["lb_pvalue"].iloc[0],
            "adf_p": adfuller(np.log(p), autolag="AIC")[1],
        }
        for q in (2, 5, 10):
            row[f"vr{q}"], row[f"vr{q}_z"] = variance_ratio(lr.to_numpy(), q)
        # Gaussian QML (robust standard errors), as in the conference paper; Student-t only for tail index.
        y = r * 100
        fit = lambda **kw: arch_model(y, mean="Constant", vol="GARCH", p=1, q=1, **kw).fit(disp="off", options={"maxiter": 2000})
        g, j, tt = fit(), fit(o=1), fit(dist="t")
        weekly = np.log1p(r).resample("W-FRI").sum(min_count=1).dropna() * 100
        w = arch_model(weekly, mean="Constant", vol="GARCH", p=1, q=1).fit(disp="off", options={"maxiter": 2000})
        row.update({
            "g_alpha": g.params["alpha[1]"], "g_beta": g.params["beta[1]"],
            "g_persist": g.params["alpha[1]"] + g.params["beta[1]"], "t_nu": tt.params["nu"],
            "gjr_alpha": j.params["alpha[1]"], "gjr_gamma": j.params["gamma[1]"], "gjr_gamma_p": j.pvalues["gamma[1]"],
            "gjr_beta": j.params["beta[1]"],
            "gjr_persist": j.params["alpha[1]"] + j.params["beta[1]"] + j.params["gamma[1]"] / 2,
            "lr_stat": 2 * (j.loglikelihood - g.loglikelihood), "aic_gjr_better": j.aic < g.aic,
            "w_persist": w.params["alpha[1]"] + w.params["beta[1]"],
            "converged": g.convergence_flag == 0 and j.convergence_flag == 0,
        })
        row["half_life"] = np.log(0.5) / np.log(row["g_persist"]) if 0 < row["g_persist"] < 1 else np.inf
        rows.append(row)
    return pd.DataFrame(rows)


def correlations(prices, ret):
    lr = np.log1p(ret)
    out = {}
    freq = {"daily": (lr, 250), "weekly": (lr.resample("W-FRI").sum(min_count=1), 52),
            "monthly": (lr.resample("ME").sum(min_count=10), 24)}
    pairs = []
    for name, (r, minp) in freq.items():
        c = r.corr(min_periods=minp)
        iu = np.triu_indices_from(c, 1)
        vals = pd.Series(c.values[iu], index=pd.MultiIndex.from_arrays([c.index[iu[0]], c.columns[iu[1]]])).dropna()
        bank = vals[[a in BANKS and b in BANKS for a, b in vals.index]]
        nonbank = vals[[a not in BANKS or b not in BANKS for a, b in vals.index]]
        out[name] = {"pairs": len(vals), "mean": vals.mean(), "median": vals.median(), "share_gt_030": (vals > 0.30).mean(),
                     "share_lt_005": (vals < 0.05).mean(), "bank_mean": bank.mean(), "other_mean": nonbank.mean(),
                     "max_pair": " - ".join(vals.idxmax()), "max": vals.max()}
        if name == "daily":
            c.to_csv(OUT / "correlation_matrix_daily.csv")
        pairs.append(vals.rename(name))
    pd.concat(pairs, axis=1).to_csv(OUT / "correlation_pairs_by_frequency.csv")
    return pd.DataFrame(out).T


def active_mask(index, columns, members):
    mask = pd.DataFrame(False, index=index, columns=columns)
    for _, m in members.iterrows():
        if m.Symbol in mask.columns:
            mask.loc[(mask.index >= m.Entry_Date) & (mask.index <= m.Exit_Date), m.Symbol] = True
    return mask


def rolling_correlation(ret, mask, window=126):
    r = ret.where(mask)
    dates, avg = [], []
    for end in range(window, len(r), 5):
        w = r.iloc[end - window:end]
        w = w.loc[:, w.count() >= window * 0.8]
        if w.shape[1] < 10:
            continue
        c = w.corr().to_numpy()
        avg.append(c[np.triu_indices_from(c, 1)].mean())
        dates.append(r.index[end - 1])
    return pd.Series(avg, index=dates, name="avg_corr")


def composite(ret, mask, fx):
    ngn = ret.where(mask).mean(axis=1).dropna()
    rate = fx.reindex(ngn.index).ffill()
    usd = (1 + ngn) * (rate.shift(1) / rate) - 1
    return pd.DataFrame({"ngn": ngn, "usd": usd.dropna()}).dropna()


def benchmarks():
    out = {}
    for name, f in [("S&P 500", "sp500_benchmark.csv"), ("MSCI EM (EEM)", "msci_em_benchmark.csv")]:
        b = pd.read_csv(ROOT / "data/raw/benchmarks" / f, skiprows=[1, 2], index_col=0, parse_dates=True)
        out[name] = b["Close"].astype(float).pct_change().dropna()
    return out


def perf(r: pd.Series) -> dict:
    years = len(r) / 252
    return {"cagr": (1 + r).prod() ** (1 / years) - 1, "ann_mean": r.mean() * 252, "ann_vol": r.std() * np.sqrt(252),
            "sharpe": r.mean() / r.std() * np.sqrt(252), "skew": stats.skew(r), "exkurt": stats.kurtosis(r),
            "max_dd": ((1 + r).cumprod() / (1 + r).cumprod().cummax() - 1).min(), "days": len(r)}


PERIODS = {"2012-2015": ("2012", "2015"), "2016-2019": ("2016", "2019"), "2020-Jun 2023": ("2020", "2023-06-13"),
           "Jun 2023-2025": ("2023-06-14", "2025"), "Full 2012-2025": ("2012", "2025")}


def fama_macbeth(prices, volume, ret, mask):
    dollar = (prices * volume).where(volume > 0)
    amihud = (ret.abs() / dollar) * 1e6
    month = ret.index.to_period("M")
    feats = {
        "log_amihud": np.log(amihud.groupby(month).mean()),
        "zero_ret": (ret == 0).astype(float).where(ret.notna()).groupby(month).mean(),
        "ret_lag": (1 + ret).groupby(month).prod(min_count=10) - 1,
        "vol_lag": ret.groupby(month).std(),
    }
    fwd = ((1 + ret).groupby(month).prod(min_count=10) - 1).shift(-1)
    active = mask.groupby(month).last()
    coefs = []
    for m in fwd.index[:-1]:
        df = pd.DataFrame({k: v.loc[m] for k, v in feats.items()} | {"y": fwd.loc[m]})
        df = df[active.loc[m].astype(bool)].astype(float).replace([np.inf, -np.inf], np.nan).dropna()
        if len(df) < 15:
            continue
        x = df.drop(columns="y")
        x = (x - x.mean()) / x.std()
        fit = sm.OLS(df["y"], sm.add_constant(x)).fit()
        coefs.append(fit.params.rename(m))
    coefs = pd.DataFrame(coefs)
    rows = [{"variable": c, "mean_coef_pct": nw_t(coefs[c])[0] * 100, "nw_t": nw_t(coefs[c])[1], "months": coefs[c].count()}
            for c in coefs.columns]
    return pd.DataFrame(rows)


def main():
    prices, volume, ret, flags, members, fx = load()
    flags.to_csv(OUT / "flagged_returns.csv", index=False)

    st = stock_table(prices, volume, ret)
    st.to_csv(OUT / "stock_level_statistics.csv", index=False)

    corr = correlations(prices, ret)
    corr.to_csv(OUT / "correlation_by_frequency.csv")

    mask = active_mask(ret.index, ret.columns, members)
    comp = composite(ret, mask, fx)
    comp.to_csv(OUT / "composite_daily_returns.csv")
    roll = rolling_correlation(ret, mask)
    roll_vol = comp["ngn"].rolling(126).std() * np.sqrt(252)
    pd.DataFrame({"avg_corr": roll, "composite_vol": roll_vol.reindex(roll.index)}).to_csv(OUT / "rolling_correlation.csv")

    bench = benchmarks()
    rows = []
    for label, (a, b) in PERIODS.items():
        for name, series in [("NGX EW composite (NGN)", comp["ngn"]), ("NGX EW composite (USD)", comp["usd"]), *bench.items()]:
            s = series.loc[a:b]
            rows.append({"period": label, "market": name, **perf(s)})
    pd.DataFrame(rows).to_csv(OUT / "composite_vs_benchmarks_by_period.csv", index=False)

    annual = pd.DataFrame({k: (1 + v).groupby(v.index.year).prod() - 1
                           for k, v in [("ngn", comp["ngn"]), ("usd", comp["usd"]), *bench.items()]})
    annual["fx_change"] = fx.groupby(fx.index.year).last().pct_change().reindex(annual.index)
    annual.loc[2012, "fx_change"] = fx.loc["2012"].iloc[-1] / fx.loc["2012"].iloc[0] - 1
    annual.to_csv(OUT / "annual_returns.csv")

    year = ret.index.year
    dollar = (prices * volume).where(volume > 0)
    yearly = pd.DataFrame({
        "zero_ret_median": (ret == 0).astype(float).where(ret.notna() & mask).groupby(year).mean().median(axis=1),
        "zero_vol_mean": (volume == 0).astype(float).where(volume.notna() & mask).groupby(year).mean().mean(axis=1),
        "amihud_median": ((ret.abs() / dollar) * 1e6).where(mask).groupby(year).mean().median(axis=1),
        "limit_share": ((ret.abs() >= 0.095) & (ret.abs() <= 0.105)).astype(float).where(ret.notna() & mask).groupby(year).mean().mean(axis=1),
    })
    yearly.to_csv(OUT / "liquidity_by_year.csv")

    fm = fama_macbeth(prices, volume, ret, mask)
    fm.to_csv(OUT / "fama_macbeth_liquidity.csv", index=False)

    # Corr in stress: windows in top quintile of composite volatility vs the rest.
    rc = pd.read_csv(OUT / "rolling_correlation.csv", index_col=0, parse_dates=True).dropna()
    hi = rc.composite_vol >= rc.composite_vol.quantile(0.8)
    stress = {"avg_corr_high_vol": rc.avg_corr[hi].mean(), "avg_corr_rest": rc.avg_corr[~hi].mean(),
              "corr_of_corr_and_vol": rc.avg_corr.corr(rc.composite_vol)}

    s = st.copy()
    summary = {
        "stocks": len(s), "flagged_returns": len(flags),
        "jb_reject_1pct": int((s.jb_p < 0.01).sum()),
        "median_exkurt": s.exkurt.median(), "positive_skew": int((s["skew"] > 0).sum()),
        "mean_ann_vol": s.ann_vol.mean(), "median_ann_vol": s.ann_vol.median(),
        "median_zero_ret": s.zero_ret.median(), "min_zero_ret": s.zero_ret.min(), "max_zero_ret": s.zero_ret.max(),
        "median_zero_vol": s.zero_vol.median(), "max_zero_vol": s.zero_vol.max(), "mean_vol_cv": s.vol_cv.mean(),
        "median_med_mean": s.med_mean.median(), "n_med_mean_lt_030": int((s.med_mean < 0.30).sum()),
        "limit_share_mean": s.limit_share.mean(),
        "garch_converged": int(s.converged.sum()),
        "median_g_persist": s.g_persist.median(), "n_g_persist_gt_090": int((s.g_persist > 0.90).sum()),
        "median_nu": s.t_nu.median(), "n_nu_lt_4": int((s.t_nu < 4).sum()),
        "median_w_persist": s.w_persist.median(), "n_w_persist_gt_090": int((s.w_persist > 0.90).sum()),
        "median_half_life": s.half_life.replace(np.inf, np.nan).median(), "n_igarch": int((s.g_persist >= 0.999).sum()), "n_gamma_pos_sig": int(((s.gjr_gamma > 0) & (s.gjr_gamma_p < 0.05)).sum()),
        "n_gamma_neg_sig": int(((s.gjr_gamma < 0) & (s.gjr_gamma_p < 0.05)).sum()),
        "n_gjr_aic_better": int(s.aic_gjr_better.sum()), "median_gamma": s.gjr_gamma.median(),
        "adf_nonreject_5pct": int((s.adf_p > 0.05).sum()), "mean_ac1": s.ac1.mean(),
        "n_ac1_sig": int((s.ac1.abs() > 2 / np.sqrt(s.n)).sum()), "n_ac1_pos_sig": int((s.ac1 > 2 / np.sqrt(s.n)).sum()),
        "n_lb_reject_5pct": int((s.lb10_p < 0.05).sum()),
        **{f"n_vr{q}_reject": int((s[f"vr{q}_z"].abs() > 1.96).sum()) for q in (2, 5, 10)},
        **{f"n_vr{q}_gt1_reject": int((s[f"vr{q}_z"] > 1.96).sum()) for q in (2, 5, 10)},
        "corr_zero_ret_vs_ac1": s.zero_ret.corr(s.ac1, method="spearman"),
        "corr_zero_ret_vs_kurt": s.exkurt.corr(s.zero_ret, method="spearman"),
        **stress,
    }
    pd.Series(summary).to_csv(OUT / "summary.csv", header=["value"])
    print(pd.Series(summary).round(4).to_string())
    print(corr.round(3).to_string())
    print(fm.round(3).to_string())
    print(pd.DataFrame(rows).round(3).to_string())
    print(annual.round(3).to_string())
    print(yearly.round(4).to_string())
    print(flags.to_string())


if __name__ == "__main__":
    main()
