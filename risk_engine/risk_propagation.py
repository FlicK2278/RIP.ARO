from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class RPIConfig:
    group_col: str = "supplier"
    max_depth: int = 3
    hop_decay: float = 0.8


def _build_adj(edges: list[dict]) -> dict[str, list[tuple[str, float]]]:
    adj: dict[str, list[tuple[str, float]]] = {}
    for e in edges:
        src = str(e["from"])
        dst = str(e["to"])
        w = float(e["weight"])
        adj.setdefault(src, []).append((dst, w))
    return adj


def _downstream_paths(
    adj: dict[str, list[tuple[str, float]]],
    src: str,
    max_depth: int,
    hop_decay: float,
) -> dict[str, float]:
    """
    Returns downstream exposure contributions per node (sum of path weights with hop decay).
    Avoids cycles by path-visited set.
    """
    contributions: dict[str, float] = {}

    def dfs(node: str, depth: int, weight_so_far: float, visited: set[str]) -> None:
        if depth > max_depth:
            return
        for nxt, w in adj.get(node, []):
            if nxt in visited:
                continue
            new_weight = weight_so_far * w
            decay = hop_decay ** (depth - 1)
            contributions[nxt] = contributions.get(nxt, 0.0) + (new_weight * decay)
            dfs(nxt, depth + 1, new_weight, visited | {nxt})

    dfs(src, depth=1, weight_so_far=1.0, visited={src})
    return contributions


def compute_rpi_scores(df: pd.DataFrame, deps_path: str | Path, config: RPIConfig | None = None) -> pd.DataFrame:
    """
    Risk Propagation Index (RPI), 0-100: cascading risk to downstream suppliers.

    rpi_score = clip((mdi_score / 100) * exposure * 100, 0, 100) = clip(mdi_score * exposure, 0, 100)
    """
    if config is None:
        config = RPIConfig()

    if df.empty:
        return df.copy()

    deps = json.loads(Path(deps_path).read_text(encoding="utf-8"))
    edges = deps.get("edges", [])
    adj = _build_adj(edges)

    suppliers = sorted(df[config.group_col].unique().tolist())
    exposure_map: dict[str, float] = {}
    downstream_map: dict[str, dict[str, float]] = {}
    for s in suppliers:
        contrib = _downstream_paths(adj, s, max_depth=config.max_depth, hop_decay=config.hop_decay)
        downstream_map[s] = contrib
        exposure_map[s] = float(sum(contrib.values()))

    out = df.copy()
    out["rpi_exposure"] = out[config.group_col].map(exposure_map).fillna(0.0).astype(float)
    out["rpi_score"] = np.clip(out["mdi_score"].astype(float) * out["rpi_exposure"], 0.0, 100.0)

    return out


def downstream_impacts_for_supplier(
    supplier: str, mdi_score: float, deps_path: str | Path, config: RPIConfig | None = None, top_k: int = 5
) -> list[dict]:
    """
    Utility for the dashboard: compute downstream nodes most impacted by this supplier's current risk.
    """
    if config is None:
        config = RPIConfig()

    deps = json.loads(Path(deps_path).read_text(encoding="utf-8"))
    edges = deps.get("edges", [])
    adj = _build_adj(edges)
    contrib = _downstream_paths(adj, supplier, max_depth=config.max_depth, hop_decay=config.hop_decay)

    items = []
    for dst, weight in contrib.items():
        items.append(
            {
                "downstream_supplier": dst,
                "exposure_weight": float(weight),
                "estimated_risk_points": float(np.clip(mdi_score * weight, 0.0, 100.0)),
            }
        )
    items.sort(key=lambda x: x["estimated_risk_points"], reverse=True)
    return items[:top_k]

