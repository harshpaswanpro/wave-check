"""The two checks, and what happened to countries that passed or failed them."""
from __future__ import annotations

from statistics import quantiles

LAST = 2026
STARTS = (2023, 2024, 2025)   # three starting years with two clean years of history behind them


def change(m: dict, year: int) -> float | None:
    """Change in applications from the year before."""
    old = m.get(year - 1, (0, 0))[0]
    return m.get(year, (0, 0))[0] / old - 1 if old else None


def visa_share(m: dict, year: int) -> float:
    """Grants over applications. Some decisions land in the next year, so it can pass 100%."""
    asked, given = m.get(year, (0, 0))
    return given / asked if asked else 0.0


def check(m: dict, year: int, cfg: dict) -> dict:
    """Use only what was known at the end of `year`."""
    moves = [change(m, year - 1), change(m, year)]
    if None in moves:
        raise ValueError(f"need two years of history before {year}")
    calm = min(moves) >= -cfg["max_fall"]
    visas = visa_share(m, year) >= cfg["min_visa_share"]
    return {"worst_move": round(min(moves), 4), "visa_share": round(visa_share(m, year), 4), "calm": calm, "visas": visas, "passed": calm and visas}


def pool(uk: dict, year: int, cfg: dict) -> list[str]:
    """Countries big enough to judge, which need an English test."""
    skip = set(cfg["no_english_test"])
    return sorted(c for c, m in uk.items() if c not in skip and m.get(year, (0, 0))[0] >= cfg["min_applications"] and m.get(year - 2, (0, 0))[0] > 0
                  and m.get(year - 2)[0] >= 300)


def history(uk: dict, cfg: dict) -> list[dict]:
    """Every country and starting year, with the change that followed."""
    out = []
    for y in STARTS:
        for c in pool(uk, y, cfg):
            nxt = change(uk[c], y + 1)
            out.append({"country": c, "year": y, **check(uk[c], y, cfg), "next_change": round(nxt, 4), "big_drop": nxt < -cfg["big_drop"]})
    return out


def score(rows: list[dict]) -> dict:
    """Big drops after a pass and after a fail."""
    out = {}
    for name, want in (("passed", True), ("failed", False)):
        g = [r for r in rows if r["passed"] is want]
        q = quantiles([r["next_change"] for r in g], n=4, method="inclusive")
        out[name] = {"cases": len(g), "drops": sum(r["big_drop"] for r in g), "share": round(sum(r["big_drop"] for r in g) / len(g), 4), "low": round(q[0], 4), "middle": round(q[1], 4), "high": round(q[2], 4)}
    return out


def fastest(uk: dict, year: int, cfg: dict, n: int = 5) -> list[str]:
    return sorted(pool(uk, year, cfg), key=lambda c: -change(uk[c], year))[:n]


def study(uk: dict, canada: dict, cfg: dict) -> dict:
    rows = history(uk, cfg)
    sc = score(rows)
    total = {y: sum(m.get(y, (0, 0))[0] for m in uk.values()) for y in range(2021, LAST + 1)}
    boards = {}
    for c in cfg["boards"]:
        if c not in uk:
            raise ValueError(f"config.yml: no UK data for {c}")
        boards[c] = {"applications": [uk[c][y][0] for y in range(2021, LAST + 1)], "visa_shares": [round(visa_share(uk[c], y), 4) for y in range(2021, LAST + 1)],
                     "then": check(uk[c], LAST - 1, cfg), "now": check(uk[c], LAST, cfg), "change": round(change(uk[c], LAST), 4),
                     "canada": [canada[c][y][0] for y in range(2021, LAST + 1)]}
    now = []
    for c in pool(uk, LAST, cfg):
        k = check(uk[c], LAST, cfg)
        r = sc["passed" if k["passed"] else "failed"]
        a = uk[c][LAST][0]
        now.append({"country": c, "applications": a, "change": round(change(uk[c], LAST), 4), **k, "plan_low": round(a * (1 + r["low"])), "plan_high": round(a * (1 + r["high"]))})
    now.sort(key=lambda r: (not r["passed"], -r["applications"]))
    grid = []
    for size in (1000, 2000, 3000):
        for fall in (0.0, .05, .10):
            for share in (.90, .95):
                s = score(history(uk, {**cfg, "min_applications": size, "max_fall": fall, "min_visa_share": share}))
                grid.append({"min_applications": size, "max_fall": fall, "min_visa_share": share, **{f"{a}_{b}": s[a][b] for a in ("passed", "failed") for b in ("cases", "share")}})
    return {"total": total, "boards": boards, "score": sc, "by_year": {y: score([r for r in rows if r["year"] == y]) for y in STARTS},
            "fastest": [{"country": c, "before": round(change(uk[c], LAST - 1), 4), "after": round(change(uk[c], LAST), 4)} for c in fastest(uk, LAST - 1, cfg)],
            "misses": [{"country": r["country"], "year": r["year"] + 1, "change": r["next_change"]} for r in rows if r["passed"] and r["big_drop"]],
            "now": now, "history": rows, "grid": grid}
