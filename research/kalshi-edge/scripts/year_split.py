"""Post-hoc: choose the S11 price band on 2025 only, score it on 2026. 2026 had already been seen when S11 was found, so this is a check, not a clean holdout.  python scripts/year_split.py"""
import sys, itertools, numpy as np, pandas as pd, duckdb
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from kalshi_edge import rules
from pathlib import Path
DATA = Path("data")
h = pd.concat([pd.read_parquet(DATA/"analysis/h10.parquet"), pd.read_parquet(DATA/"holdout/h10.parquet")], ignore_index=True)
con = duckdb.connect(); con.execute("set threads=3")
hi = con.execute(f"select ticker, max(px_high) filter (where mins_in < 45) as hi_in from read_parquet('{DATA}/ingame_min/*.parquet') group by ticker").df()
h = h.merge(hi, on="ticker", how="left")
from run_holdout import maker_fee_series
h["maker_rate"] = np.where(h.series.isin(maker_fee_series()), 0.0175, 0.0)
h["year"] = pd.to_datetime(h.t_start).dt.year
base = dict(rules.STATIC_LONGSHOT_OFFER)
def run(df, lo, hi_):
    rules.STATIC_LONGSHOT_OFFER.update(ask_lo=lo, ask_hi=hi_)
    try: return rules.static_longshot_offer(df)
    finally: rules.STATIC_LONGSHOT_OFFER.update(base)
def ret(p): return (100*p.pnl.sum()/p.cost.sum()) if len(p) else float("nan")
def ci(p, b=4000):
    e = p.groupby("event_ticker").agg(c=("cost","sum"), q=("pnl","sum"))
    i = np.random.default_rng(2).integers(0, len(e), (b, len(e))); r = e.q.values[i].sum(1)/e.c.values[i].sum(1)*100
    return np.percentile(r, [2.5, 97.5])
tr, te = h[h.year <= 2025], h[h.year >= 2026]
print("snapshot rows: 2025 and earlier", len(tr), "| 2026", len(te), "| 2025 range", tr.t_start.min(), "to", tr.t_start.max())
# sanity: frozen rule reproduces
f_tr, f_te = run(tr, base["ask_lo"], base["ask_hi"]), run(te, base["ask_lo"], base["ask_hi"])
print(f"frozen 3-10c: 2025 {len(f_tr)} pos {ret(f_tr):+.2f}% | 2026 {len(f_te)} pos {ret(f_te):+.2f}%")
# selection using 2025 only: every band of whole cents from 1c to 20c, at least 100 positions in 2025
rows = []
for lo, hi_ in itertools.combinations([x/100 for x in range(1, 21)], 2):
    p = run(tr, lo, hi_)
    if len(p) >= 100: rows.append((lo, hi_, len(p), ret(p)))
g = pd.DataFrame(rows, columns=["lo","hi","n25","ret25"]).sort_values("ret25", ascending=False)
print(len(g), "bands with 100+ positions in 2025; best five by 2025 return:"); print(g.head(5).round(3).to_string(index=False))
lo, hi_ = g.iloc[0].lo, g.iloc[0].hi
p25, p26 = run(tr, lo, hi_), run(te, lo, hi_)
print(f"PICKED ON 2025: {lo*100:.0f}-{hi_*100:.0f}c | 2025 {len(p25)} pos {ret(p25):+.2f}% | 2026 (held out) {len(p26)} pos {ret(p26):+.2f}% CI {ci(p26).round(2)} win {100*(p26.pnl>0).mean():.1f}%")
print("2026 by month:", p26.assign(m=pd.to_datetime(p26.t_start).dt.strftime('%m')).groupby('m').apply(lambda x: f"{len(x)}:{ret(x):+.1f}", include_groups=False).to_dict())
top5 = [run(te, r.lo, r.hi) for r in g.head(5).itertuples()]
print("2026 return of each of the five best 2025 bands:", [f"{ret(x):+.2f}% ({len(x)})" for x in top5])
print("share of all 2025-qualified bands positive in 2026:", round(np.mean([ret(run(te, r.lo, r.hi)) > 0 for r in g.itertuples()]), 3), "of", len(g))
g["ret26"] = [ret(run(te, r.lo, r.hi)) for r in g.itertuples()]
print("median 2026 return over all 189 bands: %+.2f%%; correlation of 2025 and 2026 returns across bands: %.2f" % (g.ret26.median(), g[["ret25","ret26"]].corr().iloc[0,1]))
w = run(te, 0.01, 0.20); w25 = run(tr, 0.01, 0.20)
print(f"widest band 1-20c: 2025 {len(w25)} {ret(w25):+.2f}% | 2026 {len(w)} {ret(w):+.2f}% CI {ci(w).round(2)}")
print("rank of 3-10c among bands by 2025 return:", int((g.ret25 > g[(g.lo==0.03)&(g.hi==0.10)].ret25.iloc[0]).sum())+1, "of", len(g))
