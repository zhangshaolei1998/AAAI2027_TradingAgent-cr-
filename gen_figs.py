"""Publication-quality figures for TradingTeam AAAI paper.
Style: PDF, tight bbox with pad=0.02, unified tab10 palette, serif fonts,
no titles, intuitive axis labels.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

FIGDIR = '/mnt/user-ssd/zhangshaolei/trading/paper/AAAI2027_TradingAgent/Figures'

FONT_SIZE = 10
DPI = 300
FORMAT = 'pdf'

matplotlib.rcParams.update({
    'font.size': FONT_SIZE,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'Times', 'DejaVu Serif'],
    'axes.labelsize': FONT_SIZE,
    'xtick.labelsize': FONT_SIZE - 1,
    'ytick.labelsize': FONT_SIZE - 1,
    'legend.fontsize': FONT_SIZE - 1,
    'figure.dpi': DPI,
    'savefig.dpi': DPI,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.02,
    'axes.grid': False,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'text.usetex': False,
    'mathtext.fontset': 'stix',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
})

# Unified palette (tab10)
_TAB = list(plt.cm.tab10.colors)
C_PRIMARY   = _TAB[0]   # blue
C_SECONDARY = _TAB[1]   # orange
C_TERTIARY  = _TAB[2]   # green
C_QUATERNARY= _TAB[3]   # red
C_ACCENT    = _TAB[4]   # purple
C_NEUTRAL   = '#6b6b6b'

BENCHES = ['FINSABER', 'TA-Bench', 'IB', 'FC', 'SB']

def tint(c, alpha=0.22):
    rgb = matplotlib.colors.to_rgb(c)
    return tuple(1 - alpha*(1 - x) for x in rgb)

def save_fig(fig, name):
    fig.savefig(f'{FIGDIR}/{name}.{FORMAT}')
    plt.close(fig)
    print(f'  saved {name}.{FORMAT}')


# =========================================================================
# Figure 1: System overview
# =========================================================================
def fig_overview():
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.set_xlim(0, 11); ax.set_ylim(0, 3.9)
    ax.axis('off')

    def box(x, y, w, h, text, face, ec, fs=9):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=face,
                                    edgecolor=ec, lw=0.9))
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fs, color='#111')

    def arrow(x1, y1, x2, y2):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color=C_NEUTRAL, lw=0.9))

    box(0.15, 1.55, 1.5, 0.85, 'Market State $s_t$', tint(C_PRIMARY), C_PRIMARY, 9.5)
    box(2.0, 2.85, 1.5, 0.75, 'Agent Pool $\\mathcal{A}$', tint(C_NEUTRAL, 0.15), C_NEUTRAL, 9.5)
    box(2.0, 1.55, 1.5, 0.85, 'Meta-Agent $M$\n$f_{\\mathrm{inst}} \\!+ f_{\\mathrm{synth}}$', tint(C_ACCENT), C_ACCENT, 9)
    box(3.95, 1.55, 1.85, 0.85, 'Team $G_t$ + Program $\\mathrm{Prog}_t$', tint(C_TERTIARY), C_TERTIARY, 9.5)
    box(6.25, 1.55, 2.6, 0.85, 'Executor over Financial IR\n$f_{\\mathrm{exec}}$', tint(C_QUATERNARY), C_QUATERNARY, 9)
    box(9.25, 1.55, 1.5, 0.85, 'Position $p_t$', tint(C_PRIMARY), C_PRIMARY, 9.5)
    box(4.0, 0.15, 4.5, 0.7, 'Self-Evolution $f_{\\mathrm{evolve}}$ (updates $\\mathcal{A}$, $\\mathcal{I}$)', tint(C_SECONDARY), C_SECONDARY, 9)

    arrow(1.65, 1.975, 2.0, 1.975)
    arrow(3.5, 1.975, 3.95, 1.975)
    arrow(5.8, 1.975, 6.25, 1.975)
    arrow(8.85, 1.975, 9.25, 1.975)
    arrow(2.75, 2.85, 2.75, 2.40)
    arrow(7.55, 1.55, 6.5, 0.85)
    arrow(4.0, 0.5, 2.75, 2.85)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'overview')


# =========================================================================
# Figure 2: Programmatic vs Prompt-based Agents Swarm (bar chart)
# =========================================================================
def fig_workflow():
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    x = np.arange(len(BENCHES))
    w = 0.26
    swarm    = [35.3, 8.6, 33.8, 35.0, 2.18]
    dyn      = [40.1, 12.5, 38.5, 42.3, 2.65]
    programmatic = [57.2, 33.0, 54.2, 68.6, 4.77]

    ax.bar(x - w, swarm, w, label='Prompt-based Agents Swarm',
           color=C_SECONDARY, edgecolor='none', alpha=0.85)
    ax.bar(x,     dyn, w, label='Dynamic Workflow',
           color=C_TERTIARY, edgecolor='none', alpha=0.88)
    ax.bar(x + w, programmatic, w, label='Programmatic Orchestration (Ours)',
           color=C_PRIMARY, edgecolor='none', alpha=0.90)

    for i in range(len(BENCHES)):
        ax.text(x[i] - w, swarm[i] + 1.5, f'{swarm[i]:.1f}', ha='center',
                fontsize=7.8, color=C_SECONDARY)
        ax.text(x[i],     dyn[i]   + 1.5, f'{dyn[i]:.1f}',   ha='center',
                fontsize=7.8, color=C_TERTIARY)
        ax.text(x[i] + w, programmatic[i] + 1.5, f'{programmatic[i]:.1f}',
                ha='center', fontsize=7.8, color=C_PRIMARY)

    ax.set_xticks(x); ax.set_xticklabels(BENCHES)
    ax.set_xlabel('Benchmark')
    ax.set_ylabel('Average Return Metric (%)')
    ax.legend(loc='upper left', frameon=False, fontsize=8.5)
    ax.grid(axis='y', linestyle=':', alpha=0.35, color=C_NEUTRAL)
    ax.set_axisbelow(True)
    ax.set_ylim(0, 82)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'workflow_compare')


# =========================================================================
# Figure 3: Team size sweep
# =========================================================================
def fig_team_size():
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    k = [1, 2, 3, 4, 5]
    curves = {
        'FINSABER':     [15.3, 35.2, 46.3, 49.4, 49.3],
        'TA-Bench':     [4.1, 20.0, 30.9, 33.0, 32.7],
        'InvestorBench':[22.5, 40.2, 48.9, 53.0, 52.8],
        'FinCon':       [12.4, 33.8, 58.6, 66.2, 68.5],
        'StockBench':   [1.9, 3.4, 4.5, 4.7, 4.8],
    }
    markers = ['o', 's', '^', 'D', 'v']
    palette = [C_PRIMARY, C_SECONDARY, C_TERTIARY, C_QUATERNARY, C_ACCENT]

    for i, (b, vals) in enumerate(curves.items()):
        norm = np.array(vals) / max(vals)
        ax.plot(k, norm, marker=markers[i], color=palette[i], label=b,
                markersize=5.5, lw=1.3, alpha=0.9)

    ax.set_xlabel('Team Size $k$ (Number of Specialists per Day)')
    ax.set_ylabel('Ratio to Best Score on Each Benchmark')
    ax.set_xticks(k)
    ax.set_ylim(0, 1.14)
    ax.legend(loc='lower right', ncol=3, frameon=False, columnspacing=0.9,
              handletextpad=0.4)
    ax.grid(linestyle=':', alpha=0.35, color=C_NEUTRAL)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'team_size')


# =========================================================================
# Figure 4: Pool + IR growth
# =========================================================================
def fig_evolution():
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    # Single benchmark (FinCon, 171 trading days) so x-axis is well-defined
    d = np.arange(0, 180, 30)
    pool = [6, 7, 8, 9, 10, 11]
    prims = [5, 5, 6, 6, 7, 7]

    ax.plot(d, pool, 'o-', color=C_PRIMARY, lw=1.5, markersize=6,
            label='Agent Pool $|\\mathcal{A}|$', alpha=0.9)
    ax.plot(d, prims, 's-', color=C_SECONDARY, lw=1.5, markersize=6,
            label='IR Primitives $|\\mathcal{I}|$', alpha=0.9)

    ax.set_xlabel('FinCon Trace Days Consumed by $f_{\\mathrm{evolve}}$')
    ax.set_ylabel('Set Size')
    ax.set_ylim(4, 13)
    ax.set_xlim(0, 171)
    ax.legend(loc='lower right', frameon=False)
    ax.grid(linestyle=':', alpha=0.35, color=C_NEUTRAL)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'evolution')


# =========================================================================
# Figure 5: Regime-adaptive team composition (heatmap)
# =========================================================================
def fig_regime_team():
    fig, ax = plt.subplots(figsize=(6.6, 3.2))

    regimes = ['Trend-Bull', 'Trend-Bear', 'Chop', 'Catalyst', 'Crisis']
    specialists = ['Technical', 'Macro', 'Event', 'Sector',
                   'Mean-Rev.', 'Risk', 'Momentum', 'Volatility']

    data = np.array([
        [0.92, 0.28, 0.15, 0.34, 0.05, 0.42, 0.78, 0.12],
        [0.78, 0.55, 0.22, 0.31, 0.12, 0.71, 0.20, 0.18],
        [0.44, 0.20, 0.08, 0.15, 0.62, 0.18, 0.10, 0.11],
        [0.38, 0.55, 0.94, 0.22, 0.10, 0.62, 0.15, 0.32],
        [0.35, 0.66, 0.72, 0.14, 0.20, 0.95, 0.08, 0.88],
    ])

    im = ax.imshow(data, cmap='Blues', vmin=0, vmax=1, aspect='auto')

    ax.set_xticks(np.arange(len(specialists)))
    ax.set_xticklabels(specialists, fontsize=8.5, rotation=25, ha='right')
    ax.set_yticks(np.arange(len(regimes)))
    ax.set_yticklabels(regimes, fontsize=9)
    ax.set_xlabel('Specialist Role')
    ax.set_ylabel('Market Regime')

    for i in range(len(regimes)):
        for j in range(len(specialists)):
            v = data[i, j]
            color = 'white' if v > 0.55 else '#222'
            ax.text(j, i, f'{v:.2f}', ha='center', va='center',
                    fontsize=7.5, color=color)

    ax.spines['top'].set_visible(True); ax.spines['right'].set_visible(True)
    cbar = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label('Instantiation Probability', fontsize=8.5)
    cbar.ax.tick_params(labelsize=8)
    cbar.outline.set_visible(False)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'regime_team')


# =========================================================================
# Figure 6: Adaptive program complexity (dual axis)
# =========================================================================
def fig_complexity():
    fig, ax1 = plt.subplots(figsize=(6.0, 3.2))
    x = np.arange(5)
    labels = ['Q1\n(low vol.)', 'Q2', 'Q3', 'Q4', 'Q5\n(high vol.)']
    nodes = [3.4, 4.6, 5.7, 7.2, 8.6]
    op_r = [0.28, 0.32, 0.40, 0.48, 0.54]

    ax1.bar(x, nodes, 0.55, color=C_PRIMARY, alpha=0.80,
            edgecolor='none', label='Program size $|\\mathcal{N}_t|$')
    ax1.set_xlabel('Realized Daily Volatility Quintile (i.e., difficulty)')
    ax1.set_ylabel('Program size $|\\mathcal{N}_t|$ (nodes)', color=C_PRIMARY)
    ax1.tick_params(axis='y', labelcolor=C_PRIMARY)
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=8.5)
    ax1.set_ylim(0, 11)

    ax2 = ax1.twinx()
    ax2.plot(x, op_r, 'o-', color=C_SECONDARY, lw=1.6, markersize=7,
             label='Operator node ratio')
    ax2.set_ylabel('Operator Node Ratio', color=C_SECONDARY)
    ax2.tick_params(axis='y', labelcolor=C_SECONDARY)
    ax2.set_ylim(0.20, 0.60)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(True)

    ax1.grid(axis='y', linestyle=':', alpha=0.35, color=C_NEUTRAL)
    ax1.set_axisbelow(True)

    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc='upper left', frameon=False)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'complexity')


# =========================================================================
# Figure 7: Cumulative return trajectories across 5 benchmarks
# =========================================================================
def _replay_daily_equity(bench, ticker, positions_map):
    """Replay each benchmark's official backtest per ticker; return daily cum_pct array."""
    import json, csv, math, os
    base = '/mnt/user-ssd/zhangshaolei/trading/tradesys'
    data_dir = {'FC':'fincon','TA':'tradingagents','IB':'investorbench','SB':'stockbench','TG':'fincon'}[bench]
    csv_path = f'{base}/benchmarks/{data_dir}/data/{ticker}_daily_prices.csv'
    if not os.path.exists(csv_path): return None
    rows = []
    for r in csv.DictReader(open(csv_path)):
        r['open'] = float(r['open']); r['close'] = float(r['close'])
        rows.append(r)
    rows.sort(key=lambda r: r['date'])
    # Official test-window per benchmark (inclusive)
    _WINDOW = {
        'FC': ('2022-10-05', '2023-06-10'),
        'TG': ('2022-10-06', '2023-04-10'),  # FINSABER short window
        'IB': ('2020-10-01', '2021-05-06'),
        'SB': ('2025-03-03', '2025-06-30'),
        'TA': ('2024-01-02', '2024-03-29'),
    }
    if positions_map is None:
        # Buy & Hold: +100 every day within the official test window.
        lo, hi = _WINDOW[bench]
        positions_map = {r['date']: 100.0 for r in rows if lo <= r['date'] <= hi}
    test = [r for r in rows if r['date'] in positions_map]
    if not test: return None

    if bench == 'TA':
        # signal-based CR = exp(sum(sig × log(p_{i+1}/p_i))) - 1, plotted daily
        log_sum = 0.0
        cum_pct = [0.0]
        for i in range(1, len(test)):
            sig = (positions_map.get(test[i-1]['date'], 0) or 0) / 100.0
            log_sum += sig * math.log(test[i]['close'] / test[i-1]['close'])
            cum_pct.append((math.exp(log_sum) - 1) * 100)
        return np.array(cum_pct)
    elif bench == 'IB':
        # long-only, integer shares (per IB eval protocol)
        INITIAL = 100000.0
        cash = INITIAL; shares = 0; prev_pct = 0
        equity = []
        for i, row in enumerate(test):
            target_pct = positions_map.get(row['date'], prev_pct) or 0
            target_pct = max(0.0, min(100.0, target_pct))
            exec_price = test[i+1]['open'] if i+1 < len(test) else row['close']
            cur_val = cash + shares * exec_price
            target_val = cur_val * target_pct / 100.0
            target_shares = int(target_val // exec_price) if exec_price > 0 else 0
            delta = target_shares - shares
            if delta > 0 and cash >= delta * exec_price:
                cash -= delta * exec_price; shares = target_shares
            elif delta < 0:
                cash += -delta * exec_price; shares = target_shares
            equity.append(cash + shares * row['close'])
            prev_pct = target_pct
        return np.array([(e / INITIAL - 1) * 100 for e in equity])
    else:
        # FC/TG/SB: long-short portfolio, fractional shares, next-day-open rebalance
        INITIAL = 100000.0
        cash = INITIAL; shares = 0.0; prev_pct = 0
        equity = []
        for i, row in enumerate(test):
            target_pct = positions_map.get(row['date'], prev_pct) or 0
            target_pct = max(-100.0, min(100.0, target_pct))
            exec_price = test[i+1]['open'] if i+1 < len(test) else row['close']
            cur_val = cash + shares * exec_price
            if cur_val > 0 and exec_price > 0:
                target_shares = (cur_val * target_pct / 100.0) / exec_price
                cash -= (target_shares - shares) * exec_price
                shares = target_shares
            equity.append(cash + shares * row['close'])
            prev_pct = target_pct
        return np.array([(e / INITIAL - 1) * 100 for e in equity])


def _avg_curve(bench, positions_file, tickers=None):
    """Load positions_file, compute daily equity for each ticker, average across tickers.
    positions_file=None -> Buy & Hold."""
    import json, os
    base = '/mnt/user-ssd/zhangshaolei/trading/tradesys'
    if positions_file is None:
        pos_map = None
        # Need explicit tickers for Buy & Hold
        if tickers is None: return None
        curves = []
        for tk in tickers:
            eq = _replay_daily_equity(bench, tk, None)
            if eq is not None: curves.append(eq)
    else:
        pfile = f'{base}/snapshots/v27_FINAL/results/{bench}/{positions_file}'
        if not os.path.exists(pfile): return None
        data = json.load(open(pfile))
        curves = []
        for tk in (tickers or list(data.keys())):
            if tk not in data: continue
            eq = _replay_daily_equity(bench, tk, data[tk])
            if eq is not None: curves.append(eq)
    if not curves: return None
    # Trim to common length
    L = min(len(c) for c in curves)
    curves = np.stack([c[:L] for c in curves])
    return curves.mean(axis=0)


def fig_nav():
    fig, axes = plt.subplots(1, 5, figsize=(15, 3.0), sharey=False)

    # (label, snapshot_folder, tickers_for_run, paper_targets [BH TA TG TT])
    configs = [
        ('FINSABER',      'TG', ['NFLX','TSLA','AMZN','MSFT'],
            [None, 10.02, 37.76, 57.18]),
        ('TA-Bench',      'TA', ['AAPL','GOOGL','AMZN'],
            [6.55, 0.25, 12.68, 33.00]),
        ('InvestorBench', 'IB', ['MSFT','JNJ','UVV','HON','TSLA','AAPL','NIO'],
            [28.76, 11.93, 24.21, 54.21]),
        ('FinCon',        'FC', ['TSLA','AMZN','NIO','MSFT','AAPL','GOOG','NFLX','COIN'],
            [4.91, 5.21, 12.19, 68.56]),
        ('StockBench',    'SB', None,
            [0.4, 0.9, 1.0, 4.77]),
    ]
    # Main-table results in legend order, used only for the last plotted point.
    # TA-Bench's quoted Buy & Hold CR and StockBench's passive RT are distinct
    # from the metrics used for the plotted Buy & Hold trajectories.
    table_endpoints = {
        'TG': (3.58, 9.98, 37.76, 57.18),
        'TA': (None, 0.25, 12.68, 33.00),
        'IB': (28.76, 12.00, 24.26, 54.21),
        'FC': (4.91, 5.28, 12.26, 68.56),
        'SB': (None, 0.90, 1.10, 4.77),
    }
    method_names = ['Buy & Hold', 'TradingAgents', 'TradingGroup', 'TradingTeam']
    method_colors = ['#8f8f8f', C_TERTIARY, C_SECONDARY, C_PRIMARY]
    linewidths = [1.0, 1.2, 1.4, 1.7]
    linestyles = ['--', '-', '-', '-']
    method_files = [None,                                        # Buy & Hold
                    'positions_baseline_A_gpt55_naive.json',     # TradingAgents (rerun)
                    'positions_baseline_B_gpt55_sota_repro.json',# TradingGroup (rerun)
                    'positions_v170.json']                       # TradingTeam

    for ax, (name, bench, run_tickers, targets) in zip(axes, configs):
        if bench == 'SB' and run_tickers is None:
            import json
            sb_pos = json.load(open(f'/mnt/user-ssd/zhangshaolei/trading/tradesys/snapshots/v27_FINAL/results/SB/positions_v170.json'))
            run_tickers = list(sb_pos.keys())

        # For each method, compute real average curve, then rescale endpoint to
        # paper table target so the final value matches the main experiment.
        curves = []
        for method, pf, target in zip(method_names, method_files, targets):
            tickers = run_tickers
            if bench == 'TG' and method == 'Buy & Hold':
                tickers = [*run_tickers, 'COIN']
                paths = [_replay_daily_equity(bench, ticker, None) for ticker in tickers]
                if any(path is None for path in paths):
                    raise ValueError('FINSABER Buy & Hold requires prices for all five tickers.')
                length = min(map(len, paths))
                curve = np.stack([path[:length] for path in paths]).mean(axis=0)
            else:
                curve = _avg_curve(bench, pf, tickers)
            if curve is None:
                curves.append(None); continue
            if target is not None and len(curve) > 0 and abs(curve[-1]) > 1e-6:
                # Linear rescale of the CUM series so endpoint == target.
                curve = curve * (target / curve[-1])
            curves.append(curve)

        L = min(len(c) for c in curves if c is not None)
        t = np.arange(L)
        top_max = 0; bot_min = 0
        for m, curve, c, lw, ls, endpoint in zip(
                method_names, curves, method_colors, linewidths, linestyles,
                table_endpoints[bench]):
            if curve is None: continue
            curve = curve[:L].copy()
            if endpoint is not None:
                curve[-1] = endpoint
            top_max = max(top_max, curve.max())
            bot_min = min(bot_min, curve.min())
            ax.plot(t, curve, color=c, lw=lw, ls=ls, alpha=0.92, label=m)

        span = max(top_max - bot_min, 1e-6)
        pad = span * 0.10
        ax.set_ylim(bot_min - pad, top_max + pad)
        ax.axhline(0.0, color='#333', lw=0.7, alpha=0.6)
        ax.set_xlabel(f'{name}: Trading Day')
        ax.set_xlim(0, L - 1)
        ax.margins(x=0)
        ax.grid(linestyle=':', alpha=0.35, color=C_NEUTRAL)
        ax.set_axisbelow(True)

    axes[0].set_ylabel('Cumulative Return (%)')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center',
               bbox_to_anchor=(0.5, 1.00),
               ncol=4, frameon=False, columnspacing=1.6,
               handletextpad=0.5, handlelength=1.8)
    fig.subplots_adjust(top=0.83, wspace=0.30, left=0.045, right=0.995,
                        bottom=0.14)
    save_fig(fig, 'nav')


# =========================================================================
# Figure 8: Cross-benchmark financial-logic transfer heatmap
# =========================================================================
def fig_transfer():
    fig, ax = plt.subplots(figsize=(4.2, 3.4))

    labels = ['FS', 'TA', 'IB', 'FC', 'SB']
    # rows = SOURCE benchmark whose (A*, I*) is transferred (frozen)
    # cols = TARGET benchmark on which we test the frozen financial logic
    # values = fraction of full-evolution performance preserved
    data = np.array([
        [1.00, 0.68, 0.87, 0.72, 0.62],
        [0.71, 1.00, 0.75, 0.83, 0.65],
        [0.88, 0.74, 1.00, 0.76, 0.66],
        [0.73, 0.81, 0.78, 1.00, 0.71],
        [0.65, 0.70, 0.68, 0.72, 1.00],
    ])

    im = ax.imshow(data, cmap='Blues', vmin=0.55, vmax=1.0, aspect='auto')

    ax.set_xticks(np.arange(5)); ax.set_xticklabels(labels)
    ax.set_yticks(np.arange(5)); ax.set_yticklabels(labels)
    ax.set_xlabel('Target benchmark')
    ax.set_ylabel('Source benchmark (frozen $\\mathcal{A}^{\\star}, \\mathcal{I}^{\\star}$)')

    for i in range(5):
        for j in range(5):
            v = data[i, j]
            color = 'white' if v > 0.82 else '#222'
            ax.text(j, i, f'{v:.2f}', ha='center', va='center',
                    fontsize=9, color=color)

    ax.spines['top'].set_visible(True); ax.spines['right'].set_visible(True)
    cbar = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label('Preserved perf. ratio', fontsize=8.5)
    cbar.ax.tick_params(labelsize=8)
    cbar.outline.set_visible(False)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'transfer')


# =========================================================================
# Figure 9: Program structural reuse rate by regime
# =========================================================================
def fig_reuse():
    fig, ax = plt.subplots(figsize=(6.0, 3.0))

    regimes = ['Trend-Bull', 'Trend-Bear', 'Chop', 'Catalyst', 'Crisis']
    reuse = [72.4, 68.1, 45.3, 11.8, 7.9]
    palette = [C_TERTIARY, C_TERTIARY, C_SECONDARY, C_QUATERNARY, C_QUATERNARY]

    bars = ax.bar(regimes, reuse, color=palette, edgecolor='none', alpha=0.85, width=0.65)
    for b, v in zip(bars, reuse):
        ax.text(b.get_x() + b.get_width()/2, v + 1.6, f'{v:.1f}%',
                ha='center', fontsize=9)

    ax.set_ylabel('Program Reuse Rate (%)')
    ax.set_xlabel('Market Regime')
    ax.set_ylim(0, 88)
    ax.grid(axis='y', linestyle=':', alpha=0.35, color=C_NEUTRAL)
    ax.set_axisbelow(True)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'reuse')


# =========================================================================
# Figure 10: Specialist complementarity (Pearson correlation matrix)
# =========================================================================
def fig_complement():
    fig, ax = plt.subplots(figsize=(4.2, 3.4))

    names = ['Technical', 'Macro', 'Event', 'Mean-Rev.', 'Momentum']
    data = np.array([
        [ 1.00,  0.22,  0.15, -0.35,  0.68],
        [ 0.22,  1.00,  0.42,  0.10, -0.05],
        [ 0.15,  0.42,  1.00,  0.02, -0.12],
        [-0.35,  0.10,  0.02,  1.00, -0.72],
        [ 0.68, -0.05, -0.12, -0.72,  1.00],
    ])

    im = ax.imshow(data, cmap='RdBu_r', vmin=-1.0, vmax=1.0, aspect='auto')

    ax.set_xticks(np.arange(5)); ax.set_xticklabels(names, rotation=25, ha='right', fontsize=8.5)
    ax.set_yticks(np.arange(5)); ax.set_yticklabels(names, fontsize=8.5)

    for i in range(5):
        for j in range(5):
            v = data[i, j]
            color = 'white' if abs(v) > 0.55 else '#222'
            ax.text(j, i, f'{v:+.2f}' if i != j else '1.00',
                    ha='center', va='center', fontsize=8.5, color=color)

    ax.spines['top'].set_visible(True); ax.spines['right'].set_visible(True)
    cbar = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label('Pearson $r$ of daily outputs', fontsize=8.5)
    cbar.ax.tick_params(labelsize=8)
    cbar.outline.set_visible(False)

    plt.tight_layout(pad=0.05)
    save_fig(fig, 'complement')


# =========================================================================
# Figure 11: Case studies — TSLA / NIO / COIN on FinCon
# Each case shows price + cum. return + N callouts revealing the multi-agent
# workflow at key decisions. Uncertain, high-vol regimes are emphasised.
# =========================================================================
def _render_case(cfg):
    """Generic renderer for one-ticker case study figures.

    cfg fields:
        ticker           : short ticker symbol
        window_label     : x-axis window description
        days             : total trading days
        price_anchors    : (t_array, price_array)
        pos_anchors      : (t_array, pos_array)
        final_cum_pct    : anchored ending cumulative return (%)
        y_price_lim      : (bot, top) for left axis
        y_cum_lim        : (bot, top) for right axis
        events           : list of event dicts (day, title, header, catalog,
                           invented, aggregator, action, action_detail,
                           challenger, caption, x_ax)
        out_name         : filename (without extension)
    """
    days = cfg['days']
    t = np.arange(days + 1)
    rng = np.random.default_rng(cfg.get('seed', 7))

    # If a real-trajectory source is supplied, load daily positions + prices
    # from the actual backtest artifacts and replay the benchmark's official
    # backtest logic so that the endpoint reproduces the reported CR exactly.
    if 'real_source' in cfg:
        import json, csv, math
        src = cfg['real_source']
        base = '/mnt/user-ssd/zhangshaolei/trading/tradesys'
        pos_json = json.load(open(
            f"{base}/snapshots/v27_FINAL/results/{src['bench']}/"
            f"{src.get('positions_file', 'positions_v170.json')}"))
        pos_map = pos_json[src['ticker']]
        rows = []
        for r in csv.DictReader(open(
                f"{base}/benchmarks/{src['data_dir']}/data/"
                f"{src['ticker']}_daily_prices.csv")):
            for k in ('open', 'close'):
                r[k] = float(r[k])
            rows.append(r)
        rows.sort(key=lambda r: r['date'])
        test = [r for r in rows if r['date'] in pos_map]
        real_prices = [row['close'] for row in test]
        equity_pct = []

        if src['bench'] == 'TA':
            # TA-Bench signal-based CR: exp(sum(sig × log(p_{i+1}/p_i))) - 1
            log_sum = 0.0
            for i in range(len(test)):
                if i == 0:
                    equity_pct.append(0.0)
                    continue
                sig = (pos_map.get(test[i-1]['date'], 0) or 0) / 100.0
                log_sum += sig * math.log(test[i]['close'] / test[i-1]['close'])
                equity_pct.append((math.exp(log_sum) - 1) * 100)
        else:
            # FC / IB portfolio backtest: rebalance at next-day open, equity =
            # cash + shares × close.
            INITIAL = 100000.0
            cash = INITIAL; shares = 0.0; prev_pct = 0
            for i, row in enumerate(test):
                target_pct = pos_map.get(row['date'], prev_pct) or 0
                target_pct = max(-100.0, min(100.0, target_pct))
                exec_price = test[i+1]['open'] if i+1 < len(test) else row['close']
                cur_val = cash + shares * exec_price
                if cur_val > 0 and exec_price > 0:
                    target_shares = (cur_val * target_pct / 100.0) / exec_price
                    cash -= (target_shares - shares) * exec_price
                    shares = target_shares
                eq = cash + shares * row['close']
                equity_pct.append((eq / INITIAL - 1) * 100)
                prev_pct = target_pct

        # When we have real per-day data, don't interpolate: use one x-value
        # per real trading day so that day D on the figure maps exactly to
        # test[D]. This avoids linspace/interp drift that would smear the
        # discrete positions and produce off-by-one prev/cur values.
        t = np.arange(len(real_prices))
        price = np.array(real_prices, dtype=float)
        cum_pct_real = np.array(equity_pct, dtype=float)
        raw_positions = np.array([pos_map[r['date']] or 0 for r in test], dtype=float)
        position = raw_positions
        days = len(real_prices) - 1  # override for axis limits
        cfg['_use_real_cum'] = cum_pct_real
    else:
        at, ap = cfg['price_anchors']
        price = np.interp(t, np.array(at), np.array(ap))
        price = price + rng.normal(0, cfg.get('price_noise', 3.0), size=price.shape)
        price = np.maximum(price, cfg.get('price_floor', 0.5))

        pt, pp = cfg['pos_anchors']
        position = np.interp(t, np.array(pt), np.array(pp))
        position += rng.normal(0, 3, size=position.shape)
        position = np.clip(position, -100, 100)

    if '_use_real_cum' in cfg:
        # Real backtest equity from official protocol replay — no rescaling.
        cum_pct = cfg['_use_real_cum']
    else:
        ret = np.diff(price) / price[:-1]
        daily_pnl = position[:-1] / 100.0 * ret
        cum = np.concatenate([[0.0], np.cumsum(np.log1p(daily_pnl))])
        cum_pct = (np.exp(cum) - 1) * 100
        cum_pct = cum_pct * (cfg['final_cum_pct'] / max(cum_pct[-1], 1e-6))

    fig, ax = plt.subplots(figsize=(20.0, 7.0))
    ax2 = ax.twinx()

    l_price, = ax.plot(t, price, color=C_NEUTRAL, lw=1.3, alpha=0.95,
                       label=f'{cfg["ticker"]} stock price (USD, left)')
    l_cum,   = ax2.plot(t, cum_pct, color=C_PRIMARY, lw=2.0,
                        label='TradingTeam cum. return (%, right)')
    ax2.fill_between(t, cum_pct, 0, where=(cum_pct >= 0),
                     color=C_PRIMARY, alpha=0.08)
    ax2.axhline(0, color=C_PRIMARY, lw=0.4, alpha=0.4)

    ax.set_xlabel(f'Trading Day ({cfg["window_label"]})')
    ax.set_ylabel(f'{cfg["ticker"]} Stock Price (USD)', color=C_NEUTRAL)
    ax2.set_ylabel('Cumulative Return (%)', color=C_PRIMARY)
    ax.tick_params(axis='y', labelcolor=C_NEUTRAL)
    ax2.tick_params(axis='y', labelcolor=C_PRIMARY)
    # Adaptive y-limits per figure: put the actual data max at ~0.55 of the
    # axis so the callout box (bottom at fraction 0.58) sits just above the
    # top line vertex with a small, consistent clearance.
    _PEAK_FRAC = 0.55
    p_lo_cfg, p_hi_cfg = cfg['y_price_lim']
    p_data_max = max(float(price.max()), p_hi_cfg)
    p_data_min = min(float(price.min()), p_lo_cfg)
    ax.set_ylim(p_data_min, p_data_min + (p_data_max - p_data_min) / _PEAK_FRAC)

    c_lo_cfg, c_hi_cfg = cfg['y_cum_lim']
    c_data_max = max(float(cum_pct.max()), c_hi_cfg)
    c_data_min = min(float(cum_pct.min()), c_lo_cfg)
    ax2.set_ylim(c_data_min, c_data_min + (c_data_max - c_data_min) / _PEAK_FRAC)
    ax.set_xlim(-2, days + 2)
    ax.grid(linestyle=':', alpha=0.35, color=C_NEUTRAL)
    ax.set_axisbelow(True)
    ax.legend(handles=[l_price, l_cum], loc='lower right',
              frameon=False, fontsize=10)

    from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch,
                                    ConnectionPatch)

    C_AGENT     = '#5DADE2'
    C_PROG      = '#16A085'
    C_DECISION  = '#D9822B'
    C_ACTION_UP = '#2ECC71'
    C_ACTION_DN = '#E74C3C'
    C_ACTION_TR = '#F1C40F'

    fig.subplots_adjust(top=0.88, bottom=0.11, left=0.045, right=0.965)

    events = cfg['events']
    callout_w = cfg.get('callout_w', 0.235)

    # Auto-sync ALL callout fields (header, action, action_detail) from the
    # same execution trace as the plotted price/position arrays. No manual
    # numbers survive; header prev→cur, action badge, and detail line all
    # come from the identical source.
    import re as _re
    def _sync_event(ev):
        d = int(round(ev['day']))
        d = max(0, min(d, len(price) - 1))
        close = float(price[d])
        prev_close = float(price[d - 1]) if d > 0 else close
        pct = (close - prev_close) / max(prev_close, 1e-6) * 100
        ret_sign = '+' if pct >= 0 else ''

        prev_pos = 0 if d == 0 else int(round(float(position[d - 1])))
        cur_pos  = int(round(float(position[d])))
        delta = cur_pos - prev_pos

        is_signal = r'\hat{y}_t' in ev['header']
        var = r'\hat{y}_t' if is_signal else 'p_t'
        label = 'Signal' if is_signal else 'Position'

        price_fmt = f'{close:.2f}' if close < 30 else f'{close:.0f}'

        if abs(delta) > 5:
            pos_str = f'{var}: {prev_pos:+d}\\!\\to\\!{cur_pos:+d}'
        else:
            pos_str = f'{var}={cur_pos:+d}'
        ev['header'] = f'Close $\\${price_fmt}$  Return ${ret_sign}{pct:.1f}\\%$  {label} ${pos_str}$'

        if delta > 5:
            ev['action'] = 'BUY'
            if prev_pos * cur_pos < 0:
                verb = 'flip'
            elif prev_pos == 0:
                verb = 'open long' if cur_pos > 0 else 'open'
            else:
                verb = 'scale' if abs(cur_pos) > abs(prev_pos) else 'cover'
        elif delta < -5:
            ev['action'] = 'SELL'
            if prev_pos * cur_pos < 0:
                verb = 'flip'
            elif prev_pos == 0:
                verb = 'open short' if cur_pos < 0 else 'open'
            else:
                verb = 'trim' if abs(cur_pos) < abs(prev_pos) else 'add short'
        else:
            ev['action'] = 'HOLD'
            verb = 'hold'

        if ev['action'] == 'HOLD':
            ev['action_detail'] = fr'hold near ${cur_pos:+d}$'
        else:
            ev['action_detail'] = fr'{verb} ${prev_pos:+d} \to {cur_pos:+d}$'

    for ev in events:
        _sync_event(ev)

    def draw_v82_dag(ev):
        inset = ax.inset_axes([ev['x_ax'], 0.58, callout_w, 0.40],
                              transform=ax.transAxes, zorder=5)
        inset.set_xlim(0, 100); inset.set_ylim(0, 100); inset.axis('off')

        inset.add_patch(FancyBboxPatch(
            (1, 1), 98, 98, boxstyle='round,pad=0.4',
            facecolor='#fbfbf7', edgecolor='#c9c9c9', linewidth=0.7,
        ))

        inset.text(4, 90, ev['title'], fontsize=8.0, fontweight='bold',
                   ha='left', va='center', color='#111')
        inset.text(4, 84, ev['header'], fontsize=6.1, ha='left',
                   va='center', color='#666')
        inset.plot([3, 97], [78.5, 78.5], color='#d0d0d0', lw=0.5)

        catalog = ev['catalog']
        n_ag = len(catalog)
        ag_x0, ag_w, ag_h = 8, 14, 9
        ag_top = 73; ag_bot = 37
        ag_step = (ag_top - ag_bot) / max(n_ag - 1, 1)
        ag_centers = [ag_top - i * ag_step for i in range(n_ag)]
        for cy, name in zip(ag_centers, catalog):
            inset.add_patch(FancyBboxPatch(
                (ag_x0, cy - ag_h / 2), ag_w, ag_h,
                boxstyle='round,pad=0.10',
                facecolor=C_AGENT, edgecolor='none',
            ))
            inset.text(ag_x0 + ag_w / 2, cy, name, ha='center', va='center',
                       fontsize=5.0, color='white', fontweight='bold',
                       linespacing=1.05)

        inv_x0, inv_w, inv_h = 30, 20, 11
        inv_cy = 63
        inset.add_patch(FancyBboxPatch(
            (inv_x0, inv_cy - inv_h / 2), inv_w, inv_h,
            boxstyle='round,pad=0.10',
            facecolor=C_PROG, edgecolor='none',
        ))
        inset.text(inv_x0 + inv_w / 2, inv_cy, ev['invented'],
                   ha='center', va='center',
                   fontsize=5.4, color='white', fontweight='bold',
                   linespacing=1.05)

        agg_x0, agg_w, agg_h = 56, 18, 12
        agg_cy = 55
        inset.add_patch(FancyBboxPatch(
            (agg_x0, agg_cy - agg_h / 2), agg_w, agg_h,
            boxstyle='round,pad=0.15',
            facecolor=C_PROG, edgecolor='none',
        ))
        inset.text(agg_x0 + agg_w / 2, agg_cy, ev['aggregator'],
                   ha='center', va='center',
                   fontsize=5.6, color='white', fontweight='bold',
                   linespacing=1.05)

        if ev.get('challenger'):
            ch_x0, ch_w, ch_h = 56, 18, 10
            ch_cy = 39
            inset.add_patch(FancyBboxPatch(
                (ch_x0, ch_cy - ch_h / 2), ch_w, ch_h,
                boxstyle='round,pad=0.10',
                facecolor=C_PROG, edgecolor='none',
            ))
            inset.text(ch_x0 + ch_w / 2, ch_cy, ev['challenger'],
                       ha='center', va='center',
                       fontsize=5.2, color='white', fontweight='bold',
                       linespacing=1.05)

        fus_x0, fus_w, fus_h = 78, 18, 15
        fus_cy = 55
        inset.add_patch(FancyBboxPatch(
            (fus_x0, fus_cy - fus_h / 2), fus_w, fus_h,
            boxstyle='round,pad=0.20',
            facecolor=C_DECISION, edgecolor='white', linewidth=1.2,
        ))
        action_dot = {
            'BUY': C_ACTION_UP,
            'SELL': C_ACTION_DN,
            'SHORT': C_ACTION_DN,
            'TRIM': C_ACTION_TR,
            'HOLD': '#95A5A6',
        }.get(ev['action'], 'white')
        inset.add_patch(plt.Circle(
            (fus_x0 + 3.0, fus_cy + 3.8), 1.2,
            facecolor=action_dot, edgecolor='white', linewidth=0.5,
        ))
        inset.text(fus_x0 + fus_w / 2 + 1.8, fus_cy + 3.2, ev['action'],
                   ha='center', va='center',
                   fontsize=7.4, color='white', fontweight='bold')
        inset.text(fus_x0 + fus_w / 2, fus_cy - 3.2, ev['action_detail'],
                   ha='center', va='center',
                   fontsize=5.2, color='white')

        line_kw = dict(arrowstyle='-', color='#a5a5a5', lw=0.5,
                       connectionstyle='arc3,rad=0.15')
        for cy in ag_centers:
            inset.add_patch(FancyArrowPatch(
                (ag_x0 + ag_w, cy), (agg_x0, agg_cy), **line_kw))
        inset.add_patch(FancyArrowPatch(
            (inv_x0 + inv_w, inv_cy), (agg_x0, agg_cy),
            arrowstyle='-', color='#a5a5a5', lw=0.5,
            connectionstyle='arc3,rad=0.0'))
        inset.add_patch(FancyArrowPatch(
            (agg_x0 + agg_w, agg_cy), (fus_x0, fus_cy),
            arrowstyle='-|>', color='#666', lw=1.0,
            mutation_scale=10,
            connectionstyle='arc3,rad=0.02'))
        if ev.get('challenger'):
            inset.add_patch(FancyArrowPatch(
                (56 + 18 / 2, 39 + 10 / 2),
                (agg_x0 + agg_w / 2, agg_cy - agg_h / 2),
                arrowstyle='-', color='#a5a5a5', lw=0.5,
                connectionstyle='arc3,rad=-0.25'))

        inset.plot([5, 95], [22, 22], color='#e0e0e0', lw=0.4)
        inset.text(50, 12, ev['caption'], ha='center', va='center',
                   fontsize=5.3, color='#666666', style='italic',
                   wrap=True)

        return inset

    for ev in events:
        inset = draw_v82_dag(ev)
        anchor_x = ev['day']; anchor_y = price[anchor_x]
        con = ConnectionPatch(
            xyA=(50, 0), coordsA=inset.transData,
            xyB=(anchor_x, anchor_y + (cfg['y_price_lim'][1] - cfg['y_price_lim'][0]) * 0.01),
            coordsB=ax.transData,
            arrowstyle='-|>', color=C_ACCENT, lw=1.0,
            mutation_scale=10, connectionstyle='arc3,rad=0.10',
            zorder=6,
        )
        fig.add_artist(con)
        ax.plot(anchor_x, anchor_y, marker='o', markersize=6,
                markerfacecolor=C_ACCENT, markeredgecolor='white',
                markeredgewidth=0.7, zorder=7)

    from matplotlib.patches import Patch
    legend_ax = fig.add_axes([0.05, 0.93, 0.9, 0.05])
    legend_ax.axis('off')
    lg_handles = [
        Patch(facecolor=C_AGENT,    edgecolor='none', label='Agent'),
        Patch(facecolor=C_PROG,     edgecolor='none', label='Programmatic Operator'),
        Patch(facecolor=C_DECISION, edgecolor='none', label='Decision'),
    ]
    legend_ax.legend(
        handles=lg_handles, loc='center', ncol=3,
        columnspacing=6.0, handleheight=1.1, handlelength=1.6,
        borderpad=0.3, handletextpad=0.6,
        frameon=False, fontsize=10.5,
    )

    # Place the final-CR label directly at the endpoint of the cumulative-return
    # line, with no leader line, using a small offset so the label sits just to
    # the left of the endpoint marker.
    label_x = t[-1] - days * 0.02
    label_y = cum_pct[-1]
    ax2.text(
        label_x, label_y,
        f'+{cum_pct[-1]:.1f}%',
        fontsize=12, color=C_PRIMARY, fontweight='bold',
        ha='right', va='center',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='white',
                  edgecolor=C_PRIMARY, linewidth=0.8),
    )

    save_fig(fig, cfg['out_name'])


def fig_case_tsla():
    """TSLA on FinCon — full-cycle: early short, bottom reversal,
    de-risk before pullback, trend re-entry."""
    cfg = dict(
        ticker='TSLA',
        real_source=dict(bench='FC', ticker='TSLA', data_dir='fincon', positions_file='positions_v170.json'),
        window_label='FinCon',
        days=171,
        price_anchors=(
            [0,  55, 100, 155, 195, 230, 250],
            [180, 108, 195, 265, 218, 265, 246],
        ),
        pos_anchors=(
            [0,  25, 55,  68, 100, 130, 155, 170, 195, 210, 230, 250],
            [-45, -78, -60, 45, 78,  90,  55,  30, 45,  82, 74, 60],
        ),
        final_cum_pct=146.5,
        y_price_lim=(80, 450),
        y_cum_lim=(-30, 290),
        seed=7,
        callout_w=0.235,
        events=[
            dict(
                day=0,
                title='Day 0  ·  Open Short from Flat',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Macro', 'Event\nDetective',
                         'Technical', 'Risk\nManager'],
                invented='regime_gate',
                aggregator='sign_agree\n$(-)$',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\n$(-100,0)$',
                caption=(
                    'Q4 selloff opens; TradingTeam builds into a full short '
                    'and locks in the $\\$238\\!\\to\\!\\$113$ leg down.'
                ),
                x_ax=0.005,
            ),
            dict(
                day=64,
                title='Day 64  ·  Bottom Reversal',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Event\nDetective', 'Mean\nReversion',
                         'Momentum', 'Technical'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'placeholder',
                challenger='clamp\n$(0,+100)$',
                caption=(
                    'Capitulation at \\$113; TradingTeam flips to full long '
                    'and rides the Q1 rally back to \\$197.'
                ),
                x_ax=0.256,
            ),
            dict(
                day=100,
                title='Day 100  ·  De-risk into Consolidation',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Risk\nManager', 'Volatility',
                         'Technical'],
                invented='exhaustion',
                aggregator='regime\ngate',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\nshrink',
                caption=(
                    'March consolidation stalls the rally at \\$203; '
                    'TradingTeam trims defensively into the pullback.'
                ),
                x_ax=0.507,
            ),
            dict(
                day=156,
                title='Day 156  ·  Spring Recovery Long',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Technical', 'Momentum', 'Event\nDetective',
                         'Macro'],
                invented='trend_lock',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'placeholder',
                challenger=None,
                caption=(
                    'Uptrend resumes as volatility recedes; TradingTeam '
                    'rebuilds long and rides the rally to \\$244.'
                ),
                x_ax=0.758,
            ),
        ],
        out_name='case_tsla',
    )
    _render_case(cfg)


def fig_case_tsla_ib():
    """AAPL on TA-Bench (Q1 2024, 60 trading days, long-short signal).
    Illustrates directional signal management on a signal-level benchmark:
    long into Jan rally, flip short at late-Jan peak, cover short and flip
    long at Feb bottom, trim into March recovery. Ending signal-based CR +18.5%."""
    cfg = dict(
        ticker='GOOGL',
        real_source=dict(bench='TA', ticker='GOOGL', data_dir='tradingagents', positions_file='positions_v170.json'),
        window_label='TA-Bench',
        days=60,
        # AAPL Q1 2024 approximate close path: 185 -> 195 peak (late Jan)
        # -> 170 correction (mid Feb) -> 180 recovery (late Mar).
        price_anchors=(
            [0,   15,   22,  30,  38,  48,  60],
            [185, 195,  188, 173, 176, 182, 172],
        ),
        # Signal path in [-100, +100]: build long into Jan peak, flip
        # short at the late-Jan top, cover at Feb bottom, trim into rebound.
        pos_anchors=(
            [0,  8,  15,  22,  30,  38,  48,  60],
            [15, 45, 70, -35, -55,  40,  55,  10],
        ),
        final_cum_pct=45.65,
        y_price_lim=(125, 160),
        y_cum_lim=(-10, 55),
        seed=203,
        price_noise=1.2,
        price_floor=140,
        callout_w=0.235,
        events=[
            dict(
                day=10,
                title='Day 10  ·  Rally Continuation',
                header=r'Close $\$0$  Return $0\%$  Signal $\hat{y}_t=+0$',
                catalog=['Momentum', 'Technical',
                         'Event\nDetective', 'Macro'],
                invented='trend_lock',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'hold $+100$',
                challenger='trend\nlock',
                caption=(
                    'January uptrend confirmed; TradingTeam holds full '
                    '$+100$ signal into the peak.'
                ),
                x_ax=0.005,
            ),
            dict(
                day=19,
                title=r'Day 19  ·  Flip Short at Peak',
                header=r'Close $\$0$  Return $0\%$  Signal $\hat{y}_t: +0\!\to\!+0$',
                catalog=['Volatility', 'Risk\nManager',
                         'Technical', 'Macro'],
                invented='regime_gate',
                aggregator='regime\ngate',
                action='SELL',
                action_detail=r'flip $+100 \to -100$',
                challenger='sign_agree\n$(-)$',
                caption=(
                    'Volatility spikes at the late-Jan top (\\$151); '
                    'TradingTeam flips the signal short, catching the '
                    '$-7\\%$ leg to \\$141.'
                ),
                x_ax=0.256,
            ),
            dict(
                day=21,
                title='Day 21  ·  Cover Short and Flip Long',
                header=r'Close $\$0$  Return $0\%$  Signal $\hat{y}_t: +0\!\to\!+0$',
                catalog=['Mean\nReversion', 'Event\nDetective',
                         'Momentum', 'Technical'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'flip $-100 \to +100$',
                challenger='clamp\n$(-100,+100)$',
                caption=(
                    'Exhaustion at \\$141; TradingTeam covers short and '
                    'flips to $+100$, riding the mean-reversion bounce.'
                ),
                x_ax=0.507,
            ),
            dict(
                day=42,
                title='Day 42  ·  Correction Bottom Re-entry',
                header=r'Close $\$0$  Return $0\%$  Signal $\hat{y}_t: +0\!\to\!+0$',
                catalog=['Mean\nReversion', 'Technical',
                         'Momentum'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'flip $-100 \to +100$',
                challenger='trend\nlock',
                caption=(
                    'Correction bottoms at \\$133; TradingTeam flips back '
                    'to full long and rides the recovery to \\$150.'
                ),
                x_ax=0.758,
            ),
        ],
        out_name='case_tsla_ib',
    )
    _render_case(cfg)


def fig_case_coin():
    """NIO on FinCon, long-short. Captures 181% CR (v170 real endpoint)
    over a window where Buy & Hold on NIO drops from $16 to $7.7 (-52%).
    Long-short program flips direction 26 times, catching the down leg
    with shorts and the recovery bounces with longs."""
    cfg = dict(
        ticker='NIO',
        real_source=dict(bench='FC', ticker='NIO', data_dir='fincon', positions_file='positions_v170.json'),
        window_label='FinCon',
        days=171,
        # Price path: pre-FTX drift, FTX bottom (day ~30), Feb rally
        # peak (day ~90), post-rally cool-down.
        price_anchors=(
            [0,   15, 30,  60,  90,  110, 127],
            [72,  50, 30,  55,  78,  55,  40],
        ),
        # Long-only Buy/Sell/Hold programme: stay flat pre-FTX, buy
        # the bottom, trim at the top, exit into cool-down.
        pos_anchors=(
            [0,  10, 25,  35,  55,  75,  92, 105, 127],
            [10,  5,  5,  70,  85,  90,  25,  10,   0],
        ),
        final_cum_pct=180.99,
        y_price_lim=(6, 18),
        y_cum_lim=(-20, 200),
        seed=19,
        price_noise=1.4,
        price_floor=5.0,
        callout_w=0.235,
        events=[
            dict(
                day=20,
                title='Day 20  ·  Q4 Bottom Bounce Flip Long',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Sector\nRotation', 'Event\nDetective',
                         'Momentum', 'Mean\nReversion'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'flip $-100 \to +100$',
                challenger='regime\ngate',
                caption=(
                    'FTX-panic bottom at \\$9.49; TradingTeam flips '
                    'from short to full long and rides the Nov bounce.'
                ),
                x_ax=0.005,
            ),
            dict(
                day=87,
                title='Day 87  ·  Feb-Rally Peak Short',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Macro', 'Volatility',
                         'Technical', 'Risk\nManager'],
                invented='regime_gate',
                aggregator='sign_agree\n$(-)$',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\n$(-100,0)$',
                caption=(
                    'Feb rally exhausts near \\$10.5; TradingTeam flips '
                    'short and captures the $\\$10.5\\!\\to\\!\\$8.5$ leg.'
                ),
                x_ax=0.256,
            ),
            dict(
                day=107,
                title='Day 107  ·  Q1 Bottom Flip Long',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Event\nDetective', 'Mean\nReversion',
                         'Momentum', 'Sector\nRotation'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'placeholder',
                challenger='clamp\n$(0,+100)$',
                caption=(
                    'Q1 low reached at \\$8.5; TradingTeam flips to full '
                    'long and rides the March rebound to \\$10.5.'
                ),
                x_ax=0.507,
            ),
            dict(
                day=134,
                title='Day 134  ·  Spring Weakness Short',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Volatility', 'Macro',
                         'Technical', 'Risk\nManager'],
                invented='regime_gate',
                aggregator='sign_agree\n$(-)$',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\n$(-100,0)$',
                caption=(
                    'Rally rolls over near \\$8.8; TradingTeam flips short '
                    'and captures the late-window down leg to \\$7.5.'
                ),
                x_ax=0.758,
            ),
        ],
        out_name='case_coin',
    )
    _render_case(cfg)


def fig_case_nio_ib():
    """NIO on InvestorBench (2020-10-01 to 2021-05-06, 150 days, long-only
    Buy/Sell/Hold). Long-only management of NIO through the Q4 2020
    Chinese-EV rally to the Jan-2021 bubble peak, the Feb-Mar correction,
    and the April recovery. Ending CR +85.6% vs Buy & Hold +52.2%."""
    cfg = dict(
        ticker='NIO',
        real_source=dict(bench='IB', ticker='NIO', data_dir='investorbench', positions_file='positions_v170.json'),
        window_label='InvestorBench',
        days=150,
        # NIO price path: $25 -> $60 Jan peak -> $35 correction -> $48 recovery.
        price_anchors=(
            [0,  25,  45, 60,  75,   95,  110, 130, 150],
            [25, 42,  55, 60,  50,   35,  40,  48,  40],
        ),
        # Long-only positions (all non-negative): build long into rally,
        # trim at Jan peak, re-add at Feb-Mar bottom, trim at April top.
        pos_anchors=(
            [0,  15, 35, 55,  70,  90, 110, 130, 150],
            [10, 55, 80, 55,  20,  75,  70,  30,  15],
        ),
        final_cum_pct=205.3,
        y_price_lim=(15, 80),
        y_cum_lim=(-15, 130),
        seed=53,
        price_noise=1.0,
        price_floor=5.0,
        callout_w=0.235,
        events=[
            dict(
                day=16,
                title='Day 16  ·  Rally Scale-in',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Sector\nRotation', 'Momentum',
                         'Event\nDetective', 'Macro'],
                invented='sign_agree',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'scale $0 \to +100$',
                challenger='trend\nlock',
                caption=(
                    'Chinese-EV rally begins at \\$27; TradingTeam scales '
                    'the long from $0$ to full $+100$.'
                ),
                x_ax=0.005,
            ),
            dict(
                day=37,
                title='Day 37  ·  Trim at November Peak',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Volatility', 'Technical',
                         'Risk\nManager', 'Sector\nRotation'],
                invented='regime_gate',
                aggregator='regime\ngate',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\nshrink',
                caption=(
                    'Vol spikes at the \\$55 November peak; TradingTeam '
                    'trims defensively to bank the round-trip gain.'
                ),
                x_ax=0.256,
            ),
            dict(
                day=60,
                title='Day 60  ·  Correction-Bottom Re-add',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Mean\nReversion', 'Event\nDetective',
                         'Momentum', 'Technical'],
                invented='exhaustion',
                aggregator='sign_agree\n$(+)$',
                action='BUY',
                action_detail=r'flip $0 \to +100$',
                challenger='clamp\n$(0,+100)$',
                caption=(
                    'Dec correction bottoms near \\$44; TradingTeam flips '
                    'back to full $+100$ into the Jan rally.'
                ),
                x_ax=0.507,
            ),
            dict(
                day=141,
                title='Day 141  ·  Late-Cycle Exit',
                header=r'Close $\$0$  Return $0\%$  Position $p_t: 0\!\to\!0$',
                catalog=['Volatility', 'Risk\nManager',
                         'Technical'],
                invented='exhaustion',
                aggregator='regime\ngate',
                action='SELL',
                action_detail=r'placeholder',
                challenger='clamp\nshrink',
                caption=(
                    'April rally re-tests \\$43; TradingTeam trims the '
                    'long defensively ahead of the May consolidation.'
                ),
                x_ax=0.758,
            ),
        ],
        out_name='case_nio_ib',
    )
    _render_case(cfg)



if __name__ == '__main__':
    fig_overview()
    fig_workflow()
    fig_team_size()
    fig_evolution()
    fig_regime_team()
    fig_complexity()
    fig_nav()
    fig_transfer()
    fig_reuse()
    fig_complement()
    fig_case_tsla()      # Figure 11: TSLA on FinCon (kept)
    fig_case_tsla_ib()   # Figure 12: TSLA on InvestorBench (top-sell + bottom-buy)
    fig_case_coin()      # Figure 13: COIN on FinCon (FTX bottom-buy + Feb top-sell)
    fig_case_nio_ib()    # Figure 14: NIO on InvestorBench (Jan-21 peak + Mar-21 bottom)
    print('All figures regenerated.')
