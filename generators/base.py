"""
base.py — Utilitários e classe base compartilhada por todos os geradores.
"""

from __future__ import annotations

import os
import random
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml


# ---------------------------------------------------------------------------
# Carregamento de configuração
# ---------------------------------------------------------------------------

def load_config(path: str = "config.yaml") -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Classe base
# ---------------------------------------------------------------------------

class BaseGenerator:
    def __init__(self, config: dict[str, Any], context: dict[str, Any]):
        self.config = config
        self.ctx = context
        self.seed: int = config.get("seed", 42)
        self.rng = np.random.default_rng(self.seed)
        random.seed(self.seed)

        self.output_dir = Path(config.get("output_dir", "./output"))
        self.output_format: str = config.get("output_format", "csv")

        start = config["date_range"]["start"]
        end = config["date_range"]["end"]
        self.date_start = pd.Timestamp(start)
        self.date_end = pd.Timestamp(end)

    # ------------------------------------------------------------------
    # Helpers de datas
    # ------------------------------------------------------------------

    def random_date(
        self,
        start: pd.Timestamp | None = None,
        end: pd.Timestamp | None = None,
        size: int = 1,
    ) -> pd.DatetimeIndex | pd.Timestamp:
        start = start or self.date_start
        end = end or self.date_end
        delta_days = max((end - start).days, 1)
        offsets = self.rng.integers(0, delta_days + 1, size=size)
        dates = pd.to_datetime([start + pd.Timedelta(days=int(d)) for d in offsets])
        return dates if size > 1 else dates[0]

    def random_datetime(
        self,
        start: pd.Timestamp | None = None,
        end: pd.Timestamp | None = None,
    ) -> pd.Timestamp:
        dt = self.random_date(start, end)
        hour = int(self.rng.integers(0, 24))
        minute = int(self.rng.integers(0, 60))
        return dt.replace(hour=hour, minute=minute)

    def monthly_dates(
        self,
        start: pd.Timestamp | None = None,
        end: pd.Timestamp | None = None,
    ) -> pd.DatetimeIndex:
        start = start or self.date_start
        end = end or self.date_end
        return pd.date_range(start=start, end=end, freq="MS")

    # ------------------------------------------------------------------
    # Helpers numéricos
    # ------------------------------------------------------------------

    def normal_sample(self, mean: float, std: float, size: int = 1, low: float = 0.0) -> np.ndarray:
        samples = self.rng.normal(loc=mean, scale=std, size=size)
        return np.clip(samples, low, None)

    def choice(self, options: list, weights: list | None = None, size: int = 1):
        if size == 1:
            return random.choices(options, weights=weights, k=1)[0]
        return random.choices(options, weights=weights, k=size)

    # ------------------------------------------------------------------
    # Persistência
    # ------------------------------------------------------------------

    def save(self, df: pd.DataFrame, table_name: str) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        fmt = self.output_format.lower()
        if fmt == "csv":
            path = self.output_dir / f"{table_name}.csv"
            df.to_csv(path, index=False)
        elif fmt in ("parquet", "pq"):
            path = self.output_dir / f"{table_name}.parquet"
            df.to_parquet(path, index=False)
        else:
            raise ValueError(f"Formato desconhecido: {fmt}")
        print(f"  ✓ {table_name}: {len(df):,} linhas → {path}")
        return path

    def generate(self) -> pd.DataFrame:
        raise NotImplementedError
