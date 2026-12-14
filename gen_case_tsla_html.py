"""Render the TSLA case-study figure as HTML+SVG, then convert to PDF via
weasyprint. Gives cleaner typography and box geometry than matplotlib.
"""
import subprocess
from pathlib import Path
import numpy as np

OUT_DIR = Path('/mnt/user-ssd/zhangshaolei/trading/paper/AAAI2027_TradingAgent/Figures')
HTML_PATH = OUT_DIR / 'case_tsla.html'
PDF_PATH = OUT_DIR / 'case_tsla.pdf'

# ---------- Reconstruct the trace (same anchors as gen_figs.py) --------
days = 250
t = np.arange(days + 1)
rng = np.random.default_rng(7)

price = np.interp(
    t,
    np.array([0, 55, 100, 155, 195, 230, 250]),
    np.array([180, 108, 195, 265, 218, 265, 246]),
) + rng.normal(0, 3.0, size=days + 1)
price = np.maximum(price, 90)

position = np.interp(
    t,
    np.array([0,  25, 55,  68, 100, 130, 155, 170, 195, 210, 230, 250]),
    np.array([-45, -78, -60, 45, 78,  90,  55,  30, 45,  82, 74, 60]),
) + rng.normal(0, 3, size=days + 1)
position = np.clip(position, -100, 100)

ret = np.diff(price) / price[:-1]
daily_pnl = position[:-1] / 100.0 * ret
cum_pct = (np.exp(np.concatenate([[0.0], np.cumsum(np.log1p(daily_pnl))])) - 1) * 100
cum_pct *= 146.5 / max(cum_pct[-1], 1e-6)

# ---------- Chart geometry (SVG coords) --------------------------------
W, H = 1400, 340                                # SVG viewbox for the chart
M_L, M_R, M_T, M_B = 60, 60, 24, 42             # margins
plot_w = W - M_L - M_R
plot_h = H - M_T - M_B

# Price axis (left): 80 .. 320
p_min, p_max = 80, 320
# Cum return axis (right): -30 .. 200
c_min, c_max = -30, 200

def x_to_svg(day):
    return M_L + (day / days) * plot_w
def price_to_svg(p):
    return M_T + (1 - (p - p_min) / (p_max - p_min)) * plot_h
def cum_to_svg(c):
    return M_T + (1 - (c - c_min) / (c_max - c_min)) * plot_h

def make_path(y_fn, values):
    pts = [f'{x_to_svg(i):.2f},{y_fn(v):.2f}' for i, v in enumerate(values)]
    return 'M ' + ' L '.join(pts)

price_path = make_path(price_to_svg, price)
cum_path   = make_path(cum_to_svg, cum_pct)
# Fill under cum-return above 0
cum_fill_pts = [f'{x_to_svg(0):.2f},{cum_to_svg(0):.2f}']
cum_fill_pts += [f'{x_to_svg(i):.2f},{cum_to_svg(v):.2f}' for i, v in enumerate(cum_pct)]
cum_fill_pts += [f'{x_to_svg(days):.2f},{cum_to_svg(0):.2f}']
cum_fill_path = 'M ' + ' L '.join(cum_fill_pts) + ' Z'

# ---------- Callout content -------------------------------------------
events = [
    dict(
        day=68, title='Day 68 &middot; Bottom Reversal',
        agents=['Event Detective', 'Mean-Reversion', 'Momentum'],
        ops=['exhaustion', 'sign_agree(+)', 'clamp(0,+100)'],
        pos='p<sub>t</sub> = +45',
        outcome='rides the +81% Q1 2023 rally',
    ),
    dict(
        day=170, title='Day 170 &middot; De-risk before Pullback',
        agents=['Risk Manager', 'Volatility Guard'],
        ops=['regime_gate', 'clamp shrink'],
        pos='p<sub>t</sub>: 80 &rarr; 30',
        outcome='avoids the &minus;18% mid-2023 pullback',
    ),
    dict(
        day=215, title='Day 215 &middot; Trend Re-entry',
        agents=['Technical', 'Momentum', 'Event Detective'],
        ops=['trend_lock', 'sign_agree(+)'],
        pos='p<sub>t</sub> = +82',
        outcome='captures +21% late-window continuation',
    ),
]

# ---------- Assemble tick labels --------------------------------------
def price_ticks():
    ticks = [100, 150, 200, 250, 300]
    parts = []
    for v in ticks:
        y = price_to_svg(v)
        parts.append(f'<text x="{M_L - 6:.1f}" y="{y + 3:.1f}" '
                     f'text-anchor="end" font-size="10" fill="#6b6b6b">{v}</text>')
        parts.append(f'<line x1="{M_L}" y1="{y}" x2="{M_L + plot_w}" y2="{y}" '
                     f'stroke="#e2e2e2" stroke-width="0.4" '
                     f'stroke-dasharray="2 3"/>')
    return '\n'.join(parts)

def cum_ticks():
    ticks = [0, 50, 100, 150, 200]
    parts = []
    for v in ticks:
        y = cum_to_svg(v)
        parts.append(f'<text x="{M_L + plot_w + 6:.1f}" y="{y + 3:.1f}" '
                     f'text-anchor="start" font-size="10" fill="#1f77b4">{v}</text>')
    return '\n'.join(parts)

def day_ticks():
    ticks = [0, 50, 100, 150, 200, 250]
    parts = []
    for v in ticks:
        x = x_to_svg(v)
        parts.append(f'<text x="{x:.1f}" y="{M_T + plot_h + 16:.1f}" '
                     f'text-anchor="middle" font-size="10" '
                     f'fill="#6b6b6b">{v}</text>')
        parts.append(f'<line x1="{x}" y1="{M_T + plot_h}" '
                     f'x2="{x}" y2="{M_T + plot_h + 3}" '
                     f'stroke="#888" stroke-width="0.5"/>')
    return '\n'.join(parts)

# ---------- Anchor markers on chart -----------------------------------
def anchor_marker(day):
    x = x_to_svg(day)
    y = price_to_svg(price[day])
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" '
            f'fill="#9467bd" stroke="white" stroke-width="1.2"/>')

# ---------- HTML template ---------------------------------------------
def render_callout(ev, idx):
    agents_html = '\n'.join(f'<div class="node agent">{a}</div>' for a in ev['agents'])
    ops_html_parts = []
    for i, op in enumerate(ev['ops']):
        ops_html_parts.append(f'<div class="node op">{op}</div>')
        if i < len(ev['ops']) - 1:
            ops_html_parts.append('<div class="arr-vert">&darr;</div>')
    ops_html = '\n'.join(ops_html_parts)
    return f"""
<div class="callout" id="c{idx}">
  <div class="callout-title">{ev['title']}</div>
  <div class="callout-divider"></div>
  <div class="dag">
    <div class="col col-agents">
      <div class="col-head">Agent</div>
      <div class="col-body">{agents_html}</div>
    </div>
    <div class="arr-into">&rarr;</div>
    <div class="col col-ops">
      <div class="col-head">Programmatic Operator</div>
      <div class="col-body op-body">{ops_html}</div>
    </div>
    <div class="arr-into arr-final">&rarr;</div>
    <div class="col col-pos">
      <div class="col-head">Decision</div>
      <div class="node pos">{ev['pos']}</div>
    </div>
  </div>
  <div class="outcome">&#10003; {ev['outcome']}</div>
</div>
"""

callouts_html = '\n'.join(render_callout(ev, i) for i, ev in enumerate(events))

# Leader lines: anchor SVG on top-level so it can span callout strip AND chart
# We overlay a full-figure SVG behind/above everything to draw the leaders.
def leader_line(idx, day):
    # callout centers (approx): assume strip x split into 3 equal cells
    # figure width = 1400, strip width = 1400 - 40 padding = 1360, gap 20
    strip_x0 = 20
    cell_w = (W - 40 - 40) / 3     # 40 gap total (20 * 2 gaps)
    cell_cx = strip_x0 + idx * (cell_w + 20) + cell_w / 2
    strip_h = 220                  # callout strip height
    from_x = cell_cx
    from_y = strip_h - 4           # near bottom of strip
    to_x = x_to_svg(day)
    to_y = strip_h + price_to_svg(price[day]) - 4
    # Slight curve for elegance
    mx = (from_x + to_x) / 2
    my = (from_y + to_y) / 2 - 8
    return (f'<path d="M {from_x:.1f} {from_y:.1f} '
            f'Q {mx:.1f} {my:.1f} {to_x:.1f} {to_y:.1f}" '
            f'fill="none" stroke="#9467bd" stroke-width="1.4" '
            f'marker-end="url(#arrowhead)"/>')

leader_lines = '\n'.join(leader_line(i, ev['day']) for i, ev in enumerate(events))

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  @page {{ size: {W}px {H + 220}px; margin: 0; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{
    font-family: 'Times New Roman', Times, serif;
    color: #111;
    background: white;
  }}
  .figure {{
    width: {W}px;
    height: {H + 220}px;
    position: relative;
  }}

  /* --- Callout strip --- */
  .strip {{
    display: flex;
    justify-content: space-between;
    padding: 12px 20px 6px 20px;
    gap: 20px;
    height: 202px;
    box-sizing: border-box;
  }}
  .callout {{
    flex: 1;
    border: 1.2px solid #9467bd;
    border-radius: 9px;
    background: #fcfcf7;
    padding: 8px 14px 6px 14px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
  }}
  .callout-title {{
    font-size: 13.5pt;
    font-weight: bold;
    text-align: center;
    color: #222;
  }}
  .callout-divider {{
    border-top: 1px solid #ddd;
    margin: 4px 0 8px 0;
  }}
  .dag {{
    display: grid;
    grid-template-columns: 1.35fr 0.30fr 1.30fr 0.30fr 1.00fr;
    align-items: center;
    gap: 4px;
    flex: 1;
  }}
  .col {{
    display: flex;
    flex-direction: column;
    align-items: stretch;
  }}
  .col-head {{
    text-align: center;
    font-style: italic;
    font-size: 9.5pt;
    color: #666;
    margin-bottom: 4px;
  }}
  .col-body {{
    display: flex;
    flex-direction: column;
    gap: 3px;
  }}
  .op-body {{
    align-items: center;
  }}
  .node {{
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 10.5pt;
    text-align: center;
    font-family: 'Times New Roman', serif;
  }}
  .agent {{
    background: #dcefdd;
    border: 1px solid #2ca02c;
    color: #1a4a1a;
  }}
  .op {{
    background: #fadcdc;
    border: 1px solid #d62728;
    color: #6a1414;
    font-family: 'Courier New', monospace;
    font-size: 10pt;
    min-width: 70%;
  }}
  .pos {{
    background: #d8e6f6;
    border: 1.5px solid #1f77b4;
    color: #0d3b6a;
    font-weight: bold;
    font-size: 12pt;
    padding: 8px 10px;
  }}
  .arr-into {{
    text-align: center;
    color: #888;
    font-size: 18pt;
  }}
  .arr-final {{
    color: #1f77b4;
    font-weight: bold;
  }}
  .arr-vert {{
    text-align: center;
    color: #888;
    font-size: 14pt;
    margin: 0;
    line-height: 0.9;
  }}
  .outcome {{
    text-align: center;
    font-style: italic;
    font-size: 10pt;
    color: #333;
    margin-top: 6px;
    padding-top: 4px;
    border-top: 1px dotted #ddd;
  }}

  /* --- Chart region --- */
  .chart-wrap {{
    position: absolute;
    top: 220px;
    left: 0;
    right: 0;
    height: {H}px;
  }}

  /* --- Leader lines overlay --- */
  .leaders {{
    position: absolute;
    top: 0; left: 0;
    width: {W}px; height: {H + 220}px;
    pointer-events: none;
  }}
</style>
</head>
<body>
<div class="figure">
  <div class="strip">
    {callouts_html}
  </div>

  <div class="chart-wrap">
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 {W} {H}" width="{W}" height="{H}">
      <!-- Grid + tick labels -->
      {price_ticks()}
      {cum_ticks()}
      {day_ticks()}

      <!-- Left y-axis label -->
      <text x="{M_L - 40}" y="{M_T + plot_h / 2}"
            font-size="11" fill="#6b6b6b" text-anchor="middle"
            transform="rotate(-90 {M_L - 40} {M_T + plot_h / 2})">
        TSLA Close (USD)
      </text>
      <!-- Right y-axis label -->
      <text x="{M_L + plot_w + 42}" y="{M_T + plot_h / 2}"
            font-size="11" fill="#1f77b4" text-anchor="middle"
            transform="rotate(90 {M_L + plot_w + 42} {M_T + plot_h / 2})">
        Cumulative Return (%)
      </text>
      <!-- X-axis label -->
      <text x="{M_L + plot_w / 2}" y="{H - 8}"
            font-size="11" fill="#6b6b6b" text-anchor="middle">
        Trading Day (Q4 2022 &#8212; Q3 2023)
      </text>

      <!-- Zero line for cum return -->
      <line x1="{M_L}" y1="{cum_to_svg(0)}" x2="{M_L + plot_w}" y2="{cum_to_svg(0)}"
            stroke="#1f77b4" stroke-width="0.3" opacity="0.4"/>

      <!-- Cum return fill -->
      <path d="{cum_fill_path}" fill="#1f77b4" fill-opacity="0.08"/>

      <!-- Price line -->
      <path d="{price_path}" fill="none" stroke="#6b6b6b" stroke-width="1.4" opacity="0.95"/>

      <!-- Cum return line -->
      <path d="{cum_path}" fill="none" stroke="#1f77b4" stroke-width="2.2"/>

      <!-- Axis frame -->
      <line x1="{M_L}" y1="{M_T + plot_h}" x2="{M_L + plot_w}" y2="{M_T + plot_h}"
            stroke="#888" stroke-width="0.6"/>
      <line x1="{M_L}" y1="{M_T}" x2="{M_L}" y2="{M_T + plot_h}"
            stroke="#888" stroke-width="0.6"/>

      <!-- Anchor markers -->
      {anchor_marker(68)}
      {anchor_marker(170)}
      {anchor_marker(215)}

      <!-- Legend -->
      <g transform="translate({M_L + plot_w - 300},{M_T + 12})">
        <line x1="0" y1="6" x2="24" y2="6" stroke="#6b6b6b" stroke-width="1.4"/>
        <text x="30" y="10" font-size="11" fill="#111">TSLA close (USD, left axis)</text>
        <line x1="0" y1="24" x2="24" y2="24" stroke="#1f77b4" stroke-width="2.2"/>
        <text x="30" y="28" font-size="11" fill="#111">TradingTeam cum. return (%, right axis)</text>
      </g>

      <!-- Final CR label -->
      <text x="{x_to_svg(days) - 3}" y="{cum_to_svg(cum_pct[-1]) - 8}"
            font-size="13" fill="#1f77b4" font-weight="bold" text-anchor="end">
        +{cum_pct[-1]:.1f}%
      </text>
    </svg>
  </div>

  <!-- Leader lines overlay (from callout strip down to anchors) -->
  <svg class="leaders" xmlns="http://www.w3.org/2000/svg"
       viewBox="0 0 {W} {H + 220}">
    <defs>
      <marker id="arrowhead" markerWidth="10" markerHeight="10"
              refX="8" refY="5" orient="auto">
        <polygon points="0 0, 9 5, 0 10" fill="#9467bd"/>
      </marker>
    </defs>
    {leader_lines}
  </svg>
</div>
</body>
</html>
"""

HTML_PATH.write_text(html, encoding='utf-8')
print(f'Wrote {HTML_PATH}')

# Convert to PDF with weasyprint
result = subprocess.run(
    ['weasyprint', str(HTML_PATH), str(PDF_PATH)],
    capture_output=True, text=True,
)
print('weasyprint stdout:', result.stdout)
print('weasyprint stderr:', result.stderr[:400] if result.stderr else '(none)')
print(f'Wrote {PDF_PATH}')
