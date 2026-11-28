# Holdout ledger

Every run that computes any number from games starting 2026-10-01 or later with
outcomes attached gets a row here, in the same commit as its output. That
includes failed runs and smoke runs. An empty table means the holdout has not
been opened.

| # | when (UTC) | commit of frozen model | script | what was computed | result file |
|---|---|---|---|---|---|
| 1 | 2026-11-17 19:12:20 | fb396483f28e1aabe8ec64e60783d99020216611e73c4eb1756b17afc3167908 | scripts/run_holdout.py | primary P1-P4, A1-A2 and all secondaries | results/holdout.json |
| 2 | 2026-11-17 19:22:00 | fb396483f28e1aabe8ec64e60783d99020216611e73c4eb1756b17afc3167908 | inline diagnostic (session) | POST-HOC, not confirmatory: why A2 lost - A2 positions by sport and week; S11 static offer by sport; pooled S11 across splits | printed in session, summarised in the report |
| 3 | 2026-11-17 19:58:00 | fb396483f28e1aabe8ec64e60783d99020216611e73c4eb1756b17afc3167908 | scripts/flow_price.py | POST-HOC CORRECTION, prices and flow only (no outcome read): S13 re-measured on quote midpoints because the registered average-price measure is biased by bid-ask bounce | results/s13_midpoint.json |
| 4 | 2026-11-24 06:58:00 | fb396483f28e1aabe8ec64e60783d99020216611e73c4eb1756b17afc3167908 | inline diagnostic (session) | POST-HOC, not confirmatory: S11 positions by sport and split and by tennis series, read to decide which sports to list for a hand-placed $200 test. Soccer, basketball and football were positive in all three splits; tennis was +1.53% pooled [-0.17, +3.12] and -3.1% on validation; esports -1.66%. Used to leave tennis and esports off the hand-placed list. A choice made after seeing outcomes, so it adds no evidence. | printed in session; data/analysis/s11_all_splits.parquet |
| 5 | 2026-11-28 20:30:00 | fb396483f28e1aabe8ec64e60783d99020216611e73c4eb1756b17afc3167908 | scripts/year_split.py | POST-HOC, asked for by Nick: S11 price band chosen on 2025 alone (189 whole-cent bands from 1c to 20c with 100+ positions), scored on 2026. 2026 was already seen when S11 was found, so not a clean holdout. Best 2025 band 15-16c (+7.75% on 159) gave +0.16% [-2.48, +2.63] on 1,081 in 2026; median band +1.44% in 2026; 87% of bands positive in 2026; 2025-2026 correlation across bands 0.42; widest band 1-20c +1.85% then +0.86% [+0.03, +1.68]; frozen 3-10c ranked 129th of 189 on 2025 and gave +2.06% / +2.05%. | printed in session |
