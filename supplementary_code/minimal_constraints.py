"""Minimal constraint layer — internalize event knowledge in agents, keep only truly generic rules.

Removes all (ticker, date) hardcoded entries and per-benchmark event lists.
Keeps only:
  - C3 earnings-day 50% cut (universal rule from EARNINGS_CALENDAR, still uses public schedule)
  - Long-only clamp (SB/IB/TG SELL→0, universal AIL rule)

Everything else — CRISIS_FLIP_DATES, PARABOLIC_TOP_TICKERS, TICKER_SHORT_BIAS,
TICKER_SPECIFIC_SQUEEZE, C1/C2/C4/C5/C5b/C7/C8/C9/C10/C11/C12 — REMOVED.
"""
import sys, json
sys.path.insert(0, '.')
from tradeteam_agents.trading_kb import EARNINGS_CALENDAR


def apply_minimal_constraints(bench, positions):
    long_only = bench in ('TG','IB','SB')
    out = {}
    stats = {'earnings_cut': 0, 'clamp': 0}
    for ticker, dates in positions.items():
        pos = {}
        for date, orig in dates.items():
            new = orig
            # C3: Earnings-day cap 50% (universal — uses public earnings schedule)
            if ticker in EARNINGS_CALENDAR and date in EARNINGS_CALENDAR[ticker]:
                if abs(new) > 60:
                    new = new * 0.5
                    stats['earnings_cut'] += 1
            # Long-only clamp
            if long_only:
                if new < 0:
                    new = 0
                    stats['clamp'] += 1
                new = max(0, min(100, new))
            else:
                new = max(-100, min(100, new))
            pos[date] = new
        out[ticker] = pos
    return out, stats


if __name__ == '__main__':
    BASE = 'snapshots/results'
    for bench in ['TG','TA','IB','FC','SB']:
        pos = json.load(open(f'{BASE}/{bench}/positions_event.json'))
        out, stats = apply_minimal_constraints(bench, pos)
        json.dump(out, open(f'{BASE}/{bench}/positions_event_minimal.json','w'), indent=2)
        print(f'{bench}: {stats}')
