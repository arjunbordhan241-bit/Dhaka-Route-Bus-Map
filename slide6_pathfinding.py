#!/usr/bin/env python3
"""
Slide 6 — Shortest Path & Transfer Analysis for Dhaka Bus Route Map
====================================================================
Implements all three routing criteria on data/stops.json & data/routes.json:
  1. Shortest distance (km)      -> Dijkstra's algorithm
  2. Fewest stops                -> Breadth-First Search (BFS)
  3. Fewest bus changes          -> State-graph Dijkstra on (stop, route) states

Note: Runs directly on the repository's verified 23-hub / 15-route JSON dataset.
To run on a custom 63-stop dataset (e.g., with NSU Bashundhara, R01, R07),
replace data/stops.json and data/routes.json with the same schema.
"""

from collections import defaultdict, deque
import heapq
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
STOPS_PATH = ROOT / "data" / "stops.json"
ROUTES_PATH = ROOT / "data" / "routes.json"


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance between two WGS84 coordinates in kilometers."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_network():
    stops_list = json.loads(STOPS_PATH.read_text(encoding="utf-8"))
    routes_list = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))
    stops = {s["id"]: s for s in stops_list}

    # Build undirected weighted adjacency list: stop -> list of (neighbor, km, route_id)
    adj = defaultdict(list)
    stop_to_routes = defaultdict(set)
    for route in routes_list:
        rid = route["id"]
        seq = route["stops"]
        for sid in seq:
            stop_to_routes[sid].add(rid)
        for u, v in zip(seq, seq[1:]):
            d = haversine_km(stops[u]["lat"], stops[u]["lng"], stops[v]["lat"], stops[v]["lng"])
            adj[u].append((v, d, rid))
            adj[v].append((u, d, rid))

    routes = {r["id"]: r for r in routes_list}
    return stops, routes, adj, stop_to_routes


def dijkstra_distance(
    adj, start: str, goal: str
) -> Tuple[float, List[str]]:
    """1. Shortest distance in kilometers using Dijkstra's algorithm."""
    dist: Dict[str, float] = {start: 0.0}
    prev: Dict[str, Optional[str]] = {start: None}
    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, math.inf):
            continue
        if u == goal:
            break
        for v, w, _ in adj[u]:
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    if goal not in dist:
        return math.inf, []
    path = []
    cur: Optional[str] = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return dist[goal], list(reversed(path))


def bfs_fewest_stops(adj, start: str, goal: str) -> List[str]:
    """2. Fewest stops using Breadth-First Search (BFS)."""
    visited = {start}
    prev: Dict[str, Optional[str]] = {start: None}
    q: deque[str] = deque([start])

    while q:
        u = q.popleft()
        if u == goal:
            break
        for v, _, _ in adj[u]:
            if v not in visited:
                visited.add(v)
                prev[v] = u
                q.append(v)

    if goal not in visited:
        return []
    path = []
    cur: Optional[str] = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return list(reversed(path))


def dijkstra_fewest_transfers(
    routes: dict, stop_to_routes: dict, start: str, goal: str
) -> Tuple[int, List[Tuple[str, str]]]:
    """
    3. Fewest bus changes using a state-graph Dijkstra.
    Each state is (stop_id, current_route_id).
    Moving along the same route costs (0 transfers, 1 hop).
    Switching routes at the same stop costs (1 transfer, 0 hops).
    """
    if start == goal:
        return 0, []

    best: Dict[Tuple[str, str], Tuple[int, int]] = {}
    prev: Dict[Tuple[str, str], Optional[Tuple[str, str]]] = {}
    pq: List[Tuple[int, int, str, str]] = []

    for rid in sorted(stop_to_routes[start]):
        state = (start, rid)
        best[state] = (0, 0)
        prev[state] = None
        heapq.heappush(pq, (0, 0, start, rid))

    # Precompute adjacent stops per route
    route_adj: Dict[str, Dict[str, List[str]]] = {}
    for rid, r in routes.items():
        m: Dict[str, List[str]] = defaultdict(list)
        seq = r["stops"]
        for u, v in zip(seq, seq[1:]):
            m[u].append(v)
            m[v].append(u)
        route_adj[rid] = m

    target_state: Optional[Tuple[str, str]] = None

    while pq:
        tr, hops, u, rid = heapq.heappop(pq)
        if (tr, hops) > best.get((u, rid), (10**9, 10**9)):
            continue
        if u == goal:
            target_state = (u, rid)
            break

        # Move along the same bus route (0 transfer cost)
        for v in route_adj[rid].get(u, []):
            cost = (tr, hops + 1)
            nxt = (v, rid)
            if cost < best.get(nxt, (10**9, 10**9)):
                best[nxt] = cost
                prev[nxt] = (u, rid)
                heapq.heappush(pq, (cost[0], cost[1], v, rid))

        # Transfer to another route serving the same hub (1 transfer cost)
        for rid2 in stop_to_routes[u]:
            if rid2 == rid:
                continue
            cost = (tr + 1, hops)
            nxt = (u, rid2)
            if cost < best.get(nxt, (10**9, 10**9)):
                best[nxt] = cost
                prev[nxt] = (u, rid)
                heapq.heappush(pq, (cost[0], cost[1], u, rid2))

    if target_state is None:
        return -1, []

    chain = []
    cur: Optional[Tuple[str, str]] = target_state
    while cur is not None:
        chain.append(cur)
        cur = prev[cur]
    chain.reverse()
    return best[target_state][0], chain


def network_transfer_stats(stops: dict, routes: dict, stop_to_routes: dict):
    """Compute all-pairs minimum transfer summary across all hubs."""
    stop_ids = list(stops.keys())
    total_pairs = 0
    zero_transfer = 0
    max_transfers = 0

    for i, s in enumerate(stop_ids):
        for g in stop_ids[i + 1 :]:
            tr, _ = dijkstra_fewest_transfers(routes, stop_to_routes, s, g)
            if tr >= 0:
                total_pairs += 1
                if tr == 0:
                    zero_transfer += 1
                if tr > max_transfers:
                    max_transfers = tr

    pct_direct = (zero_transfer / total_pairs * 100.0) if total_pairs else 0.0
    return total_pairs, zero_transfer, pct_direct, max_transfers


def main():
    stops, routes, adj, stop_to_routes = load_network()
    origin, dest = "mirpur10", "kuril"

    print("=== Slide 6: Shortest Path & Transfer Analysis ===")
    print(f"Network loaded: {len(stops)} hubs, {len(routes)} routes")
    print(f"Sample query: {stops[origin]['name']} -> {stops[dest]['name']}\n")

    dist_km, d_path = dijkstra_distance(adj, origin, dest)
    print(f"1. Dijkstra (shortest distance): {dist_km:.2f} km across {len(d_path)} stops")
    print("   Path:", " -> ".join(stops[s]["name"] for s in d_path))

    b_path = bfs_fewest_stops(adj, origin, dest)
    print(f"2. BFS (fewest stops): {len(b_path)} stops")
    print("   Path:", " -> ".join(stops[s]["name"] for s in b_path))

    transfers, chain = dijkstra_fewest_transfers(routes, stop_to_routes, origin, dest)
    print(f"3. State-graph Dijkstra (fewest bus changes): {transfers} transfer(s)")
    legs = []
    for sid, rid in chain:
        if not legs or legs[-1][1] != rid:
            legs.append((stops[sid]["name"], rid))
    leg_str = " -> ".join(f"{name} [{routes[rid]['name']}]" for name, rid in legs)
    print("   Boarding plan:", leg_str)

    total_pairs, zero_tr, pct_direct, max_tr = network_transfer_stats(stops, routes, stop_to_routes)
    print(f"\nWhole-network transfer stats ({total_pairs} hub pairs):")
    print(f"  - Direct trips (0 transfers): {zero_tr}/{total_pairs} ({pct_direct:.1f}%)")
    print(f"  - Maximum transfers needed: {max_tr}")


if __name__ == "__main__":
    main()
