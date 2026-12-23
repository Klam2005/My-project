"""Serve the trained Direction 1 item similarities and user history by ID."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import sparse


POPULAR = "Most Popular"
STATIC = "ItemCF"
TEMPORAL = "Time-decay ItemCF"


@dataclass(frozen=True)
class Profile:
    uid: str
    row: int | None
    seen: frozenset[int]
    known: bool


class Recommender:
    def __init__(self, folder: Path):
        self.database = (folder / "catalog.sqlite").resolve().as_uri() + "?mode=ro&immutable=1"
        self.history = sparse.load_npz(folder / "user_item_train.npz").tocsr()
        self.weighted = sparse.load_npz(folder / "user_item_time_weighted.npz").tocsr()
        self.similarity = sparse.load_npz(folder / "item_neighbors.npz").tocsr()
        with closing(self.connect()) as conn:
            self.popular = tuple(row[0] for row in conn.execute(
                "SELECT idx FROM product ORDER BY positive_users DESC, idx"
            ))

    def connect(self):
        conn = sqlite3.connect(self.database, uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def profile(self, uid: str) -> Profile:
        with closing(self.connect()) as conn:
            match = conn.execute("SELECT row_index,seen FROM profile WHERE user_id=?", (uid,)).fetchone()
        if match is None:
            return Profile(uid, None, frozenset(), False)
        return Profile(uid, match["row_index"], frozenset(np.frombuffer(match["seen"], dtype="<i4").tolist()), True)

    def positive_items(self, profile: Profile) -> list[int]:
        if profile.row is None:
            return []
        offsets = self.history.indptr[profile.row:profile.row + 2]
        return self.history.indices[offsets[0]:offsets[1]].tolist()

    def products(self, item_ids) -> dict[int, dict]:
        ids = tuple(dict.fromkeys(int(i) for i in item_ids))
        if not ids:
            return {}
        with closing(self.connect()) as conn:
            found = {}
            for start in range(0, len(ids), 400):
                part = ids[start:start + 400]
                marks = ",".join("?" for _ in part)
                records = conn.execute(f"SELECT * FROM product WHERE idx IN ({marks})", part)
                found.update((int(row["idx"]), dict(row)) for row in records)
            return found

    def recommend(self, profile: Profile, method: str, k: int) -> list[dict]:
        if method not in (POPULAR, STATIC, TEMPORAL) or not 1 <= k <= 100:
            raise ValueError("Lựa chọn mô hình hoặc số sản phẩm chưa hợp lệ.")
        # Same sparse dot product, float types, seen filter and tie break as notebook 03.
        selected: list[int] = []
        scores: dict[int, float] = {}
        best_history: dict[int, tuple[float, int]] = {}
        if method != POPULAR and profile.row is not None:
            matrix = self.weighted if method == TEMPORAL else self.history
            past = matrix.getrow(profile.row)
            result = (past @ self.similarity).tocsr()
            mask = np.array([v > 0 and i not in profile.seen
                             for i, v in zip(result.indices, result.data)], dtype=bool)
            cols, vals = result.indices[mask], result.data[mask]
            order = np.lexsort((cols, -vals))[:k]
            selected = cols[order].tolist()
            scores = dict(zip(selected, vals[order].astype(float).tolist()))
            # The explanation identifies the strongest contributing positive history item.
            target = set(selected)
            for src, weight in zip(past.indices, past.data):
                a, b = self.similarity.indptr[src:src + 2]
                for idx, value in zip(self.similarity.indices[a:b], self.similarity.data[a:b]):
                    if idx in target:
                        contribution = float(weight) * float(value)
                        if idx not in best_history or contribution > best_history[idx][0]:
                            best_history[idx] = (contribution, int(src))
        used = set(selected) | profile.seen
        for idx in self.popular:
            if len(selected) >= k:
                break
            if idx not in used:
                selected.append(idx)
                used.add(idx)
        catalog = self.products(selected + [item for _, item in best_history.values()])
        rows = []
        for rank, idx in enumerate(selected, 1):
            src = best_history.get(idx)
            evidence = catalog[src[1]] if src else {}
            source = method if idx in scores else (POPULAR if method == POPULAR else "Popular fallback")
            rows.append(dict(catalog[idx], rank=rank, source=source, cf_score=scores.get(idx),
                             evidence_asin=evidence.get("asin", ""), evidence_title=evidence.get("title") or ""))
        return rows
