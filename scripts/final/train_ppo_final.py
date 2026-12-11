"""Final-run PPO allocation (docs/final_run_protocol.md, section 4).

For each test year 2016-2025 and seed 42-46, trains PPO for 100,000 timesteps on all months to the end of the
previous year, with reward r_net - (LAMBDA/2) r_net^2. Saves each seed's test-month weights over the full eligible
universe, the minimum-variance and equal-weight benchmark weights, next-month returns and training-reward logs
to results/final/. Integration with the GAT and all tests are in evaluate_final.py.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import random
from pathlib import Path

import gymnasium as gym
import numpy as np
import pandas as pd
import torch
from gymnasium import spaces
from scipy.optimize import minimize
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback

ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / "data" / "processed" / "model_inputs_final"
OUT = ROOT / "results" / "final"
FEATURES = ["ret_1d", "mom_20d", "mom_60d", "vol_20d", "vol_60d", "volume_z_20d", "zero_ret_60d", "log_amihud_60d"]
TEST_YEARS = range(2016, 2026)
SEEDS = [42, 43, 44, 45, 46]
TIMESTEPS = 100_000
LAMBDA = 4.0           # risk aversion in the reward
COST = 0.001           # 10 basis points per unit traded
MAX_WEIGHT = 0.20


def capped_weights(scores: np.ndarray, eligible: np.ndarray, cap: float = MAX_WEIGHT) -> np.ndarray:
    """Proportional weights over eligible assets, iteratively capped at `cap` and fully invested."""
    w = np.zeros(len(scores))
    idx = np.flatnonzero(eligible)
    if len(idx) == 0:
        return w
    local = np.maximum(np.asarray(scores, float)[idx], 1e-8)
    free, alloc, remaining = np.ones(len(idx), bool), np.zeros(len(idx)), 1.0
    while free.any():
        prop = remaining * local[free] / local[free].sum()
        fi = np.flatnonzero(free)
        over = prop > cap
        if not over.any():
            alloc[fi] = prop
            break
        alloc[fi[over]] = cap
        remaining -= cap * over.sum()
        free[fi[over]] = False
    w[idx] = alloc
    return w


def action_to_weights(action: np.ndarray, eligible: np.ndarray) -> np.ndarray:
    a = np.clip(np.asarray(action, float), -8, 8)
    a = a - (a[eligible].max() if eligible.any() else 0)
    return capped_weights(np.exp(a), eligible)


class Months:
    """Per-month arrays: standardised features, eligibility, next-month returns, market summary."""

    def __init__(self, snap: pd.DataFrame, daily: pd.DataFrame, tickers: list[str], mean, std):
        self.items = []
        for signal_date, g in snap.groupby("signal_date"):
            g = g.set_index("ticker").reindex(tickers)
            elig = (g.active_at_signal.fillna(False) & g.feature_valid.fillna(False)
                    & g.label_next_month_return.notna()).to_numpy(bool)
            x = ((g[FEATURES] - mean) / std).replace([np.inf, -np.inf], np.nan).fillna(0).clip(-8, 8).to_numpy(np.float32)
            recent = daily.loc[daily.index < signal_date].tail(20)
            mkt = float(recent.mean(axis=1).mean()) if not recent.empty else 0.0
            self.items.append({"signal_date": signal_date, "month": g.target_month.dropna().iloc[0], "x": x,
                               "active": g.active_at_signal.fillna(False).to_numpy(float), "eligible": elig,
                               "ret": g.label_next_month_return.fillna(0).to_numpy(float), "mkt": mkt})


def observe(item, prev_w):
    state = np.column_stack([item["x"], item["active"], prev_w]).ravel()
    return np.concatenate([state, [item["mkt"], item["eligible"].mean()]]).astype(np.float32).clip(-10, 10)


class PortfolioEnv(gym.Env):
    def __init__(self, months: Months, n_assets: int):
        super().__init__()
        self.m, self.n = months.items, n_assets
        self.action_space = spaces.Box(-1.0, 1.0, shape=(n_assets,), dtype=np.float32)
        self.observation_space = spaces.Box(-10.0, 10.0, shape=(n_assets * (len(FEATURES) + 2) + 2,), dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.t, self.w = 0, np.zeros(self.n)
        return observe(self.m[0], self.w), {}

    def step(self, action):
        item = self.m[self.t]
        if item["eligible"].sum() < 5:
            w, net = np.zeros(self.n), 0.0
        else:
            w = action_to_weights(action, item["eligible"])
            net = float(w @ item["ret"]) - COST * float(np.abs(w - self.w).sum())
        self.w, self.t = w, self.t + 1
        done = self.t >= len(self.m)
        obs = np.zeros(self.observation_space.shape, np.float32) if done else observe(self.m[self.t], self.w)
        return obs, net - 0.5 * LAMBDA * net ** 2, done, False, {}


class RewardLog(BaseCallback):
    def __init__(self):
        super().__init__()
        self.episode_rewards, self.current = [], 0.0

    def _on_step(self) -> bool:
        self.current += float(self.locals["rewards"][0])
        if self.locals["dones"][0]:
            self.episode_rewards.append(self.current)
            self.current = 0.0
        return True


def min_variance(signal_date, daily: pd.DataFrame, eligible: np.ndarray) -> np.ndarray:
    tickers = daily.columns
    hist = daily.loc[daily.index < signal_date].tail(756)
    monthly = (1 + hist).groupby(hist.index.to_period("M")).prod(min_count=10) - 1
    idx = np.flatnonzero(eligible)
    cov = np.nan_to_num(monthly.iloc[:, idx].tail(36).cov(min_periods=12).to_numpy()) + np.eye(len(idx)) * 1e-5
    res = minimize(lambda w: float(w @ cov @ w), np.full(len(idx), 1 / len(idx)), method="SLSQP",
                   bounds=[(0, MAX_WEIGHT)] * len(idx), constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
                   options={"maxiter": 300, "ftol": 1e-10})
    w = np.zeros(len(tickers))
    w[idx] = res.x if res.success else capped_weights(np.ones(len(idx)), np.ones(len(idx), bool))
    return w


def run_fold_seed(task):
    test_year, seed = task
    torch.set_num_threads(1)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    train_m, test_m, n = DATA[test_year]
    env = PortfolioEnv(train_m, n)
    model = PPO("MlpPolicy", env, policy_kwargs={"net_arch": {"pi": [32, 32], "vf": [32, 32]}},
                learning_rate=3e-4, n_steps=128, batch_size=64, n_epochs=5, gamma=0.99, gae_lambda=0.95,
                clip_range=0.2, ent_coef=0.01, vf_coef=0.5, seed=seed, device="cpu", verbose=0)
    log = RewardLog()
    model.learn(total_timesteps=TIMESTEPS, callback=log, progress_bar=False)
    prev, rows = np.zeros(n), []
    for item in test_m.items:
        if item["eligible"].sum() < 5:
            continue
        action, _ = model.predict(observe(item, prev), deterministic=True)
        w = action_to_weights(action, item["eligible"])
        rows.append({"test_year": test_year, "seed": seed, "month": item["month"], "weights": w.tolist()})
        prev = w
    return test_year, seed, rows, log.episode_rewards


def init_worker(data):
    global DATA
    DATA = data


def main() -> None:
    snap = pd.read_csv(IN / "monthly_stock_snapshots.csv", parse_dates=["signal_date"])
    snap["year"] = snap["target_month"].str[:4].astype(int)
    daily = pd.read_csv(IN / "simple_returns_daily.csv", index_col=0, parse_dates=True)
    tickers = daily.columns.tolist()
    data, bench = {}, []
    for y in TEST_YEARS:
        train = snap[(snap.year <= y - 1) & snap.feature_valid]
        mean, std = train[FEATURES].mean(), train[FEATURES].std().replace(0, 1).fillna(1)
        data[y] = (Months(snap[snap.year <= y - 1], daily, tickers, mean, std),
                   Months(snap[snap.year == y], daily, tickers, mean, std), len(tickers))
        for item in data[y][1].items:          # benchmarks on the test months
            if item["eligible"].sum() < 5:
                continue
            bench.append({"test_year": y, "month": item["month"], "eligible": item["eligible"].tolist(),
                          "ret": item["ret"].tolist(),
                          "mvo": min_variance(item["signal_date"], daily, item["eligible"]).tolist(),
                          "ew": capped_weights(np.ones(len(tickers)), item["eligible"]).tolist()})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "allocation_benchmarks.json").write_text(json.dumps({"tickers": tickers, "months": bench}))

    tasks = [(y, s) for y in TEST_YEARS for s in SEEDS]
    print(f"training {len(tasks)} PPO agents x {TIMESTEPS:,} steps on {mp.cpu_count()} cores ...", flush=True)
    weights, logs = [], {}
    with mp.Pool(mp.cpu_count(), initializer=init_worker, initargs=(data,)) as pool:
        for k, (y, s, rows, rewards) in enumerate(pool.imap_unordered(run_fold_seed, tasks), 1):
            weights.extend(rows)
            logs[f"{y}_{s}"] = rewards
            print(f"  {k}/{len(tasks)} done (fold {y}, seed {s}, {len(rewards)} episodes)", flush=True)
    (OUT / "ppo_weights.json").write_text(json.dumps({"tickers": tickers, "rows": weights}))
    (OUT / "ppo_training_rewards.json").write_text(json.dumps(logs))
    print("written", OUT)


if __name__ == "__main__":
    main()
