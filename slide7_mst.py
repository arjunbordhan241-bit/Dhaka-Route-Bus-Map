#!/usr/bin/env python3
"""
Slide 7 — Minimum Spanning Tree (Kruskal's & Prim's Algorithms)
================================================================
Builds the unique undirected road-segment graph from data/stops.json and
data/routes.json, weighted by Haversine distance (km), then computes the MST
using both:
  1. Kruskal's algorithm (Union-Find / Disjoint Set)
  2. Prim's algorithm    (Priority Queue / heapq)

Verifies both algorithms produce the exact same total spanning weight and
reports the % of total network kept and the number of redundant edges.
"""

from collections import defaultdict
import heapq
import json
import math
from pathlib import Path
from typing import Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
STOPS_PATH = ROOT / "data" / "stops.json"
ROUTES_PATH = ROOT / "data" / "routes.json"


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_unique_graph():
    stops_list = json.loads(STOPS_PATH.read_text(encoding="utf-8"))
    routes_list = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))
    stops = {s["id"]: s for s in stops_list}

    edge_weights: Dict[Tuple[str, str], float] = {}
    for route in routes_list:
        seq = route["stops"]
        for u, v in zip(seq, seq[1:]):
            key = (u, v) if u < v else (v, u)
            if key not in edge_weights:
                edge_weights[key] = haversine_km(
                    stops[u]["lat"], stops[u]["lng"], stops[v]["lat"], stops[v]["lng"]
                )

    edges = [(w, u, v) for (u, v), w in edge_weights.items()]
    adj = defaultdict(list)
    for w, u, v in edges:
        adj[u].append((w, v))
        adj[v].append((w, u))

    return stops, edges, adj


class UnionFind:
    """Disjoint Set Union with path compression and union by rank."""

    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal_mst(stop_ids: List[str], edges: List[Tuple[float, str, str]]):
    """1. Kruskal's algorithm using sorted edges + Union-Find."""
    uf = UnionFind(stop_ids)
    mst_edges = []
    total = 0.0
    for w, u, v in sorted(edges):
        if uf.union(u, v):
            mst_edges.append((w, u, v))
            total += w
    return total, mst_edges


def prim_mst(stop_ids: List[str], adj):
    """2. Prim's algorithm using a binary min-heap (heapq)."""
    start = stop_ids[0]
    visited: Set[str] = {start}
    pq: List[Tuple[float, str, str]] = [(w, start, v) for w, v in adj[start]]
    heapq.heapify(pq)
    mst_edges = []
    total = 0.0

    while pq and len(visited) < len(stop_ids):
        w, u, v = heapq.heappop(pq)
        if v in visited:
            continue
        visited.add(v)
        mst_edges.append((w, u, v))
        total += w
        for nw, nxt in adj[v]:
            if nxt not in visited:
                heapq.heappush(pq, (nw, v, nxt))

    return total, mst_edges


def main():
    stops, edges, adj = load_unique_graph()
    stop_ids = list(stops.keys())
    total_network_km = sum(w for w, _, _ in edges)

    k_total, k_edges = kruskal_mst(stop_ids, edges)
    p_total, p_edges = prim_mst(stop_ids, adj)

    assert math.isclose(k_total, p_total, rel_tol=1e-9), "Kruskal and Prim MST totals differ!"

    pct_kept = (k_total / total_network_km * 100.0) if total_network_km else 0.0
    redundant_edges = len(edges) - len(k_edges)

    print("=== Slide 7: Minimum Spanning Tree (Kruskal's & Prim's) ===")
    print(f"Nodes (hubs):         {len(stop_ids)}")
    print(f"Unique road edges:    {len(edges)}")
    print(f"Total network length: {total_network_km:.2f} km\n")
    print(f"Kruskal's MST:        {k_total:.2f} km ({len(k_edges)} edges)")
    print(f"Prim's MST:           {p_total:.2f} km ({len(p_edges)} edges)")
    print(f"Exact match verified: YES")
    print(f"Network retained:     {pct_kept:.1f}% of total road length")
    print(f"Redundant edges:      {redundant_edges} extra links\n")
    print("Top 5 longest links kept in the MST:")
    for w, u, v in sorted(k_edges, reverse=True)[:5]:
        print(f"  - {stops[u]['name']} <-> {stops[v]['name']}: {w:.2f} km")


if __name__ == "__main__":
    main()
