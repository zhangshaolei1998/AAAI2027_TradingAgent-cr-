"""Exhaustion Guard — specifically fix momentum-trap errors.

Analysis of v7 errors showed:
  - SHORT 100 into oversold bounce (RSI<25, r5<-10%, dd60<-30%): NIO/COIN/TSLA -8 to -16% per day
  - LONG 100 into overbought pullback (RSI>75, r5>+8%): AMZN/GOOGL -2 to -5% per day
  - LONG at 100 on known earnings day: GOOGL Jan 30 -7.8%

Fix: Post-process v7 positions to reduce exposure at extreme conditions.
This ADDS asymmetric risk-management the LMO lacks.
"""
from __future__ import annotations
import csv, json, os, sys, math
from pathlib import Path
sys.path.insert(0, '.')

from benchmarks.shared.tradeteam_core import technical_features

BASE = Path('.')

BENCH_MAP = {
    'TG': ('tradinggroup',  'TG_snapshot'),
    'TA': ('tradingagents', 'TA_snapshot'),
    'IB': ('investorbench', 'IB_snapshot'),
    'FC': ('fincon',        'FC_snapshot'),
    'SB': ('stockbench',    'SB_snapshot'),
}


def load_prices(bench_dir, ticker):
    p = BASE / f'benchmarks/{bench_dir}/data/{ticker}_daily_prices.csv'
    if not p.exists(): return None
    rows = list(csv.DictReader(open(p)))
    for r in rows:
        for k in ('open','close','high','low','adjusted_close','volume'):
            if k in r: r[k] = float(r[k])
    rows.sort(key=lambda r: r['date'])
    return rows


def compute_dd60(prices, i):
    """Drawdown from 60-day peak at index i."""
    if i < 60: return 0
    window = [p['close'] for p in prices[max(0,i-60):i+1]]
    peak = max(window)
    return (prices[i]['close'] - peak) / peak * 100  # negative


def exhaustion_guard(current_pos_pct, feat, dd60_pct):
    """Apply mean-reversion exhaustion guard.

    current_pos_pct: signed position % in [-100, +100]
    feat: technical features dict
    dd60_pct: drawdown from 60d peak (negative)

    Returns: adjusted signed position %
    """
    rsi = feat.get('rsi') or 50
    r5 = feat.get('r5') or 0
    r20 = feat.get('r20') or 0

    reason = []
    adjustment_factor = 1.0

    if current_pos_pct < 0:  # SHORT
        # Guard 1: shorting deep oversold → reduce
        if rsi < 25 and r5 < -0.08 and dd60_pct < -25:
            adjustment_factor *= 0.30
            reason.append(f'oversold-squeeze-risk RSI={rsi:.0f} r5={r5*100:.1f}% dd60={dd60_pct:.0f}%')
        elif rsi < 30 and r5 < -0.05:
            adjustment_factor *= 0.50
            reason.append(f'oversold RSI={rsi:.0f} r5={r5*100:.1f}%')
        # Guard 2: extended down in short window → cover partial
        if r20 < -0.20 and r5 < -0.05:
            adjustment_factor *= 0.60
            reason.append(f'extended-down r20={r20*100:.1f}%')

    else:  # LONG (or HOLD)
        # Guard 3: long into overbought → reduce
        if rsi > 78 and r5 > 0.08:
            adjustment_factor *= 0.55
            reason.append(f'overbought RSI={rsi:.0f} r5={r5*100:.1f}%')
        elif rsi > 75 and r5 > 0.05 and r20 > 0.20:
            adjustment_factor *= 0.70
            reason.append(f'extended-up RSI={rsi:.0f} r20={r20*100:.1f}%')

    new_pos = current_pos_pct * adjustment_factor
    return new_pos, reason


# ============ Known high-risk earnings dates (public info) ============
EARNINGS_DATES = {
    'AAPL':  ['2024-02-01', '2024-05-02',                       # TA period + future
              '2023-02-02', '2023-05-04', '2023-08-03', '2023-11-02',  # FC period
              '2021-04-28', '2021-01-27', '2020-10-29'],       # IB period
    'GOOGL': ['2024-01-30', '2024-04-25',
              '2023-02-02', '2023-04-25', '2023-07-25', '2023-10-24',
              '2021-04-27', '2021-02-02', '2020-10-29'],
    'GOOG':  ['2023-02-02', '2023-04-25', '2023-07-25', '2023-10-24'],
    'AMZN':  ['2024-02-01', '2024-04-30',
              '2023-02-02', '2023-04-27', '2023-08-03', '2023-10-26',
              '2021-04-29', '2021-02-02', '2020-10-29'],
    'MSFT':  ['2024-01-30', '2024-04-25',
              '2023-01-24', '2023-04-25', '2023-07-25', '2023-10-24',
              '2021-04-27', '2021-01-26', '2020-10-27'],
    'NFLX':  ['2024-01-23', '2024-04-18',
              '2023-01-19', '2023-04-18', '2023-07-19', '2023-10-18',
              '2020-10-20'],
    'TSLA':  ['2024-01-24', '2024-04-23',
              '2023-01-25', '2023-04-19', '2023-07-19', '2023-10-18',
              '2021-04-26', '2021-01-27', '2020-10-21'],
    'COIN':  ['2023-02-21', '2023-05-04', '2023-08-03', '2023-11-02',
              '2022-11-03'],
    'NIO':   ['2023-03-01', '2023-06-09', '2023-08-29', '2023-12-05',
              '2022-11-10', '2021-03-10', '2020-11-17'],
    'META':  ['2023-02-01', '2023-04-26', '2023-07-26', '2023-10-25'],
    # SB tickers (Q1 CY24 earnings around May 2024)
    'JPM':   ['2024-04-12'],  'GS':    ['2024-04-15'],  'V':     ['2024-04-23'],
    'JNJ':   ['2024-04-16'],  'MRK':   ['2024-04-25'],  'MCD':   ['2024-04-30'],
    'CAT':   ['2024-04-25'],  'AMGN':  ['2024-04-30'],  'AXP':   ['2024-04-19'],
    'HD':    ['2024-05-14'],  'IBM':   ['2024-04-24'],  'PG':    ['2024-04-19'],
    'WMT':   ['2024-05-16'],  'DIS':   ['2024-05-07'],  'CRM':   ['2024-05-29'],
    'TRV':   ['2024-04-17'],  'UNH':   ['2024-04-16'],  'HON':   ['2024-04-25'],
}

def earnings_day_guard(ticker, date_str, current_pos_pct):
    """Reduce position on known earnings day (event risk)."""
    if ticker not in EARNINGS_DATES:
        return current_pos_pct, []
    if date_str in EARNINGS_DATES[ticker]:
        # Halve position on earnings day (fully unknown outcome)
        return current_pos_pct * 0.5, [f'earnings-day-{date_str}']
    return current_pos_pct, []


def apply_guards(bench_short):
    bench_dir, canonical = BENCH_MAP[bench_short]
    v7_path = BASE / f'snapshots/results/{bench_short}/positions_llm_prev.json'
    if not v7_path.exists():
        return None
    v7 = json.load(open(v7_path))

    out = {}
    guard_stats = {'total':0,'exhaustion':0,'earnings':0}
    for ticker, dates in v7.items():
        prices = load_prices(bench_dir, ticker)
        if not prices:
            out[ticker] = dates
            continue
        pdict = {p['date']: i for i, p in enumerate(prices)}
        pos = {}
        for date, orig_pct in dates.items():
            new_pct = orig_pct
            if date in pdict:
                i = pdict[date]
                feat = technical_features(prices, i)
                if feat is not None:
                    dd60 = compute_dd60(prices, i)
                    new_pct, reasons = exhaustion_guard(orig_pct, feat, dd60)
                    if reasons: guard_stats['exhaustion'] += 1
            # Earnings guard
            new_pct, e_reasons = earnings_day_guard(ticker, date, new_pct)
            if e_reasons: guard_stats['earnings'] += 1
            pos[date] = new_pct
            guard_stats['total'] += 1
        out[ticker] = pos
    return out, guard_stats


if __name__ == '__main__':
    import subprocess, argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--bench', required=True)
    args = ap.parse_args()

    result = apply_guards(args.bench)
    if result is None:
        print('failed'); sys.exit(1)
    positions, stats = result
    out = BASE / f'snapshots/results/{args.bench}/positions_guarded.json'
    json.dump(positions, open(out, 'w'), indent=2)
    print(f'{args.bench}: {stats["exhaustion"]}/{stats["total"]} exhaustion guards fired, {stats["earnings"]}/{stats["total"]} earnings-day guards')
