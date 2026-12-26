"""Final-run GAT pre-selection (docs/final_run_protocol.md, section 3).

Trains, for each test year 2016-2025, every graph variant (weekly, monthly, sector; daily for reference; and the
graph-free network) with five seeds, and the Random Forest. Writes validation- and test-year scores to
results/final/gat_scores.csv; selection, seed averaging and tests are done by evaluate_final.py.
"""

from __future__ import annotations

import multiprocessing as mp
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch_geometric.nn import GATConv
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / "data" / "processed" / "model_inputs_final"
OUT = ROOT / "results" / "final"
sys.path.insert(0, str(ROOT / "scripts"))
from rq4_journal_analysis import SECTOR_OF  # noqa: E402

FEATURES = ["ret_1d", "mom_20d", "mom_60d", "vol_20d", "vol_60d", "volume_z_20d", "zero_ret_60d", "log_amihud_60d"]
TEST_YEARS = range(2016, 2026)
SEEDS = [42, 43, 44, 45, 46]
VARIANTS = ["weekly", "monthly", "sector", "daily", "none"]   # candidates: weekly, monthly, sector
THRESHOLD, MAX_NEIGHBOURS = 0.30, 5


class StockGAT(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int = 16):
        super().__init__()
        self.layer1 = GATConv(input_dim, hidden_dim, heads=2, dropout=0.15)
        self.layer2 = GATConv(hidden_dim * 2, hidden_dim, heads=1, concat=False, dropout=0.15)
        self.output = nn.Linear(hidden_dim, 1)

    def forward(self, x, edge_index):
        x = torch.nn.functional.elu(self.layer1(x, edge_index))
        x = torch.nn.functional.dropout(x, p=0.15, training=self.training)
        x = torch.nn.functional.elu(self.layer2(x, edge_index))
        return self.output(x).squeeze(-1)


def correlation_edges(history: pd.DataFrame, nodes: np.ndarray, min_obs: int) -> set:
    corr = history.corr(min_periods=min_obs).fillna(0.0).to_numpy()
    edges = set()
    for i in np.flatnonzero(nodes):
        cand = [(abs(corr[i, j]), j) for j in np.flatnonzero(nodes) if j != i and abs(corr[i, j]) >= THRESHOLD]
        for _, j in sorted(cand, reverse=True)[:MAX_NEIGHBOURS]:
            edges |= {(i, j), (j, i)}
    return edges


def build_graphs(snapshots, tickers, daily, weekly, monthly) -> dict:
    """Edge index per (variant, signal_date), built once from data strictly before the signal date."""
    sectors = np.array([SECTOR_OF[t] for t in tickers])
    graphs = {}
    for signal_date, group in snapshots.groupby("signal_date"):
        nodes = group.set_index("ticker").reindex(tickers)["active_at_signal"].fillna(False).to_numpy(bool)
        loops = {(i, i) for i in np.flatnonzero(nodes)}
        d = correlation_edges(daily.loc[daily.index < signal_date, tickers].tail(60), nodes, 30)
        w = correlation_edges(weekly.loc[weekly.index < signal_date, tickers].tail(52), nodes, 26)
        m = correlation_edges(monthly.loc[monthly.index < signal_date, tickers].tail(36), nodes, 18)
        s = {(i, j) for i in np.flatnonzero(nodes) for j in np.flatnonzero(nodes) if i != j and sectors[i] == sectors[j]}
        for name, edges in [("daily", d), ("weekly", w), ("monthly", m), ("sector", d | s), ("none", set())]:
            e = sorted(edges | loops)
            graphs[(name, signal_date)] = torch.tensor(e, dtype=torch.long).t().contiguous() if e else torch.empty((2, 0), dtype=torch.long)
    return graphs


def month_batches(frame: pd.DataFrame, tickers: list[str]) -> list[dict]:
    batches = []
    for signal_date, g in frame.groupby("signal_date"):
        g = g.set_index("ticker").reindex(tickers)
        mask = g["active_at_signal"].fillna(False).to_numpy(bool)
        labels = g["label_rank"].to_numpy(np.float32)
        observed = np.isfinite(labels) & mask & g["feature_valid"].fillna(False).to_numpy(bool)
        batches.append({"signal_date": signal_date, "target_month": g["target_month"].dropna().iloc[0],
                        "x": torch.tensor(g[FEATURES].fillna(0).to_numpy(np.float32)),
                        "y": torch.tensor(np.nan_to_num(labels, nan=0.5)), "observed": torch.tensor(observed),
                        "returns": g["label_next_month_return"].to_numpy(), "tickers": tickers})
    return batches


def standardise(fold: pd.DataFrame, train: pd.DataFrame) -> pd.DataFrame:
    mu, sd = train[FEATURES].mean(), train[FEATURES].std().replace(0, 1).fillna(1)
    out = fold.copy()
    out[FEATURES] = ((fold[FEATURES] - mu) / sd).replace([np.inf, -np.inf], np.nan).fillna(0).clip(-8, 8)
    return out


def train_one(task):
    test_year, variant, seed = task
    torch.set_num_threads(1)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    tr, va, te = DATA[test_year]
    model = StockGAT(len(FEATURES))
    opt = torch.optim.Adam(model.parameters(), lr=0.003, weight_decay=1e-4)
    best, best_loss, stale = None, float("inf"), 0
    for _ in range(60):
        model.train()
        for b in tr:
            if b["observed"].sum() < 5:
                continue
            opt.zero_grad()
            loss = nn.functional.mse_loss(model(b["x"], GRAPHS[(variant, b["signal_date"])])[b["observed"]], b["y"][b["observed"]])
            loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            losses = [nn.functional.mse_loss(model(b["x"], GRAPHS[(variant, b["signal_date"])])[b["observed"]], b["y"][b["observed"]]).item()
                      for b in va if b["observed"].sum() >= 5]
        val_loss = float(np.mean(losses)) if losses else float("inf")
        if val_loss < best_loss:
            best_loss, best, stale = val_loss, {k: v.detach().clone() for k, v in model.state_dict().items()}, 0
        else:
            stale += 1
            if stale >= 8:
                break
    model.load_state_dict(best)
    model.eval()
    rows = []
    with torch.no_grad():
        for split, batches in (("validation", va), ("test", te)):
            for b in batches:
                scores = model(b["x"], GRAPHS[(variant, b["signal_date"])]).numpy()
                for i in np.flatnonzero(b["observed"].numpy()):
                    rows.append((test_year, split, f"gat_{variant}", seed, b["target_month"], b["tickers"][i],
                                 float(b["returns"][i]), float(scores[i])))
    return rows


def init_worker(data, graphs):
    global DATA, GRAPHS
    DATA, GRAPHS = data, graphs


def main() -> None:
    snap = pd.read_csv(IN / "monthly_stock_snapshots.csv", parse_dates=["signal_date"])
    snap["year"] = snap["target_month"].str[:4].astype(int)
    daily = pd.read_csv(IN / "simple_returns_daily.csv", index_col=0, parse_dates=True)
    weekly = pd.read_csv(IN / "simple_returns_weekly.csv", index_col=0, parse_dates=True)
    monthly = pd.read_csv(IN / "simple_returns_monthly.csv", index_col=0, parse_dates=True)
    tickers = daily.columns.tolist()
    usable = snap[snap.feature_valid & snap.label_next_month_return.notna() & snap.active_at_signal]
    print("building graphs ...", flush=True)
    graphs = build_graphs(snap, tickers, daily, weekly, monthly)

    data, rf_rows = {}, []
    for y in TEST_YEARS:
        train = usable[usable.year <= y - 2]
        fold = standardise(usable[usable.year.isin([y - 1, y]) | (usable.year <= y - 2)], train)
        data[y] = (month_batches(fold[fold.year <= y - 2], tickers), month_batches(fold[fold.year == y - 1], tickers),
                   month_batches(fold[fold.year == y], tickers))
        ftrain = fold[fold.year <= y - 2]
        rf = RandomForestRegressor(n_estimators=150, min_samples_leaf=5, max_features=0.8, random_state=42 + y, n_jobs=-1)
        rf.fit(ftrain[FEATURES], ftrain["label_rank"])
        for split, yr in (("validation", y - 1), ("test", y)):
            part = fold[fold.year == yr]
            raw = usable[usable.year == yr].set_index(["target_month", "ticker"])
            for (tm, t), score, mom in zip(part[["target_month", "ticker"]].itertuples(index=False), rf.predict(part[FEATURES]),
                                           raw.loc[list(zip(part.target_month, part.ticker)), "mom_60d"]):
                ret = raw.loc[(tm, t), "label_next_month_return"]
                rf_rows.append((y, split, "random_forest", 0, tm, t, ret, score))
                rf_rows.append((y, split, "momentum", 0, tm, t, ret, mom))

    tasks = [(y, v, s) for y in TEST_YEARS for v in VARIANTS for s in SEEDS]
    print(f"training {len(tasks)} GAT models on {mp.cpu_count()} cores ...", flush=True)
    rows = list(rf_rows)
    with mp.Pool(mp.cpu_count(), initializer=init_worker, initargs=(data, graphs)) as pool:
        for k, result in enumerate(pool.imap_unordered(train_one, tasks), 1):
            rows.extend(result)
            if k % 25 == 0:
                print(f"  {k}/{len(tasks)} done", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["test_year", "split", "model", "seed", "target_month", "ticker", "label", "score"]) \
        .to_csv(OUT / "gat_scores.csv", index=False)
    print("written", OUT / "gat_scores.csv")


if __name__ == "__main__":
    main()
