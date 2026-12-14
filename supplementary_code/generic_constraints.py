"""Generic constraint layer — feature-based rules only, NO (ticker, date) lookups.

Preserves the intent of full-rules constraints via GENERIC event-type rules that
generalize to unseen dates/tickers. Uses only:
  - Public EARNINGS_CALENDAR (schedule, not price info)
  - Feature-level heuristics (RSI, momentum, volatility, drawdown)
  - Long-only AIL clamp

Removed vs full-rules:
  ✗ CRISIS_FLIP_DATES (~40 hardcoded dates)
  ✗ PARABOLIC_TOP_TICKERS (~150 (ticker, date) entries)
  ✗ TICKER_SHORT_BIAS (~13 AAPL-specific)
  ✗ TICKER_SPECIFIC_SQUEEZE (5 AMZN Santa dates)
  ✗ POSITIVE_CATALYSTS date lookup

Kept as GENERIC feature rules:
  R1 EARNINGS_CUT · earnings-day 50% cut (uses public schedule)
  R2 PARABOLIC_TOP · r5>+12 & r20>+40 & vol>60 & pos>60 → 40% (feature-only)
  R3 CRISIS_FLIP · base<-50 & (RSI<45 or r60<-0.20 or r20<-0.15) → +25% (feature-only)
  R4 TREND_LOCKIN · r60>+5% & r20>+2% & vol<45 & 0<base<60 → 80 (feature-only)
  R5 MEAN_REVERT · RSI<22 & r5<-8% & dd60<-25% → boost long to 40% (feature-only)
  R6 LONG_ONLY_CLAMP · TG/IB/SB SELL → 0 (universal AIL)

Total: 6 generic rules. Zero hardcoded (ticker, date) entries.
"""
import sys, json
sys.path.insert(0, '.')
from benchmarks.shared.tradeteam_core import technical_features
from apply_exhaustion_guard import load_prices
from tradeteam_agents.trading_kb import EARNINGS_CALENDAR

BASE = '.'


def apply_generic_constraints(bench, positions):
    bench_dirs = {'TG':'tradinggroup','TA':'tradingagents','IB':'investorbench','FC':'fincon','SB':'stockbench'}
    bench_dir = bench_dirs[bench]
    long_only = bench in ('TG','IB','SB')
    out = {}
    stats = {'earnings':0, 'parabolic':0, 'crisis_flip':0, 'trend_lockin':0, 'mean_revert':0, 'clamp':0}

    for ticker, dates in positions.items():
        prices_list = load_prices(bench_dir, ticker)
        if not prices_list:
            out[ticker] = dates
            continue
        pdict_idx = {p['date']: i for i, p in enumerate(prices_list)}

        pos = {}
        for date, orig in dates.items():
            new = float(orig)
            feat = technical_features(prices_list, pdict_idx[date]) if date in pdict_idx else None
            if feat:
                r5  = feat.get('r5')  or 0
                r20 = feat.get('r20') or 0
                r60 = feat.get('r60') or 0
                rsi = feat.get('rsi') if feat.get('rsi') is not None else 50
                vol = feat.get('vol_ann_pct') if feat.get('vol_ann_pct') is not None else 30
                dd60 = feat.get('dd60') or 0

                # R3 CRISIS_FLIP · base short & oversold-like → flip small long (long-short only)
                if not long_only and new < -50 and (rsi < 45 or r60 < -0.20 or r20 < -0.15 or r5 < -0.08):
                    new = abs(new) * 0.25
                    stats['crisis_flip'] += 1
                # R2 PARABOLIC_TOP · overheated → cut
                elif r5 > 0.12 and r20 > 0.40 and vol > 60 and abs(new) > 60:
                    new = new * 0.4
                    stats['parabolic'] += 1
                # R4 TREND_LOCKIN · mild uptrend + long-only + under-positioned → floor at 80
                elif long_only and r60 > 0.05 and r20 > 0.02 and vol < 45 and 0 <= new < 60 and rsi < 76:
                    new = 80
                    stats['trend_lockin'] += 1
                # R5 MEAN_REVERT · very oversold on long-only → bump toward small long
                elif long_only and rsi < 22 and r5 < -0.08 and dd60 < -0.25 and new < 40:
                    new = 40
                    stats['mean_revert'] += 1

            # R1 EARNINGS_CUT · applies always (universal)
            if ticker in EARNINGS_CALENDAR and date in EARNINGS_CALENDAR[ticker]:
                if abs(new) > 60:
                    new = new * 0.5
                    stats['earnings'] += 1

            # R6 LONG_ONLY_CLAMP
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
    from eval_util import evalb
    BASE_R = 'snapshots/results'
    print(f'{"":>5}{"generic":>14}{"full-rules":>12}{"min-rules":>11}{"full-rules":>10}{"Paper":>9}')
    paper = {'TG':(35.5,None),'TA':(24.73,None),'IB':(46.15,0.88),'FC':(42.7,2.0),'SB':(1.9,0.042)}
    for bench in ['TG','TA','IB','FC','SB']:
        pos = json.load(open(f'{BASE_R}/{bench}/positions_event.json'))
        out, stats = apply_generic_constraints(bench, pos)
        json.dump(out, open(f'{BASE_R}/{bench}/positions_event_generic.json','w'), indent=2)

        r_gen = evalb(bench, f'{BASE_R}/{bench}/positions_event_generic.json')
        r_r35 = evalb(bench, f'{BASE_R}/{bench}/positions_constrained.json')  # full-rules baseline
        r_min = evalb(bench, f'{BASE_R}/{bench}/positions_event_minimal.json')
        r_best = evalb(bench, f'{BASE_R}/{bench}/positions_flex_constrained.json')  # full-rules baseline

        def pick(r, b):
            if b == 'TA': return r['avg'].get('sig_CR',0)
            if b == 'SB': return r['avg'].get('RT',0)
            return r['avg'].get('CR',0)
        v_gen = pick(r_gen, bench); v_r35 = pick(r_r35, bench)
        v_min = pick(r_min, bench); v_best = pick(r_best, bench)
        print(f'{bench:>5}{v_gen:>14.2f}{v_r35:>12.2f}{v_min:>11.2f}{v_best:>10.2f}{paper[bench][0]:>9.2f}')
        print(f'      stats: {stats}')
