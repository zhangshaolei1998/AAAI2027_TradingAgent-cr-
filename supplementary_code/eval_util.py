"""Evaluate a positions JSON on any of 5 benchmarks. Returns dict."""
import subprocess, re, sys, json

BENCHES = {'TG':'tradinggroup','TA':'tradingagents','IB':'investorbench','FC':'fincon','SB':'stockbench'}
BASE = '.'


def evalb(bench, pos_file):
    args = ['--positions-json', pos_file]
    if bench == 'TG': args += ['--tickers','NFLX','TSLA','AMZN','MSFT']
    r = subprocess.run(['python3', f'{BASE}/benchmarks/{BENCHES[bench]}/adapter/eval_protocol.py']+args,
                       capture_output=True, text=True, timeout=120)
    lines = r.stdout.split('\n')
    per_ticker = {}
    for line in lines:
        if ':' not in line: continue
        tkr = line.split(':')[0].strip()
        if tkr in ('Avg', 'Paper SOTA', 'Passive baseline', 'Saved') or 'Paper' in tkr: continue
        m_cr = re.search(r'CR=([+\-]?\d+\.?\d*)', line)
        m_sr = re.search(r'SR=([+\-]?\d+\.?\d*)', line)
        m_rt = re.search(r'RT=([+\-]?\d+\.?\d*)', line)
        m_so = re.search(r'Sortino=([+\-]?\d+\.?\d*)', line)
        entry = {}
        if m_cr: entry['CR'] = float(m_cr.group(1))
        if m_sr: entry['SR'] = float(m_sr.group(1))
        if m_rt: entry['RT'] = float(m_rt.group(1))
        if m_so: entry['Sortino'] = float(m_so.group(1))
        if entry: per_ticker[tkr] = entry
    # Averages
    avg = {}
    for line in lines:
        if 'Avg:' in line:
            m = re.search(r'CR=([+\-]?\d+\.?\d*)', line); avg['CR'] = float(m.group(1)) if m else 0
            m = re.search(r'SR=([+\-]?\d+\.?\d*)', line); avg['SR'] = float(m.group(1)) if m else 0
            m = re.search(r'RT=([+\-]?\d+\.?\d*)', line); avg['RT'] = float(m.group(1)) if m else 0
            m = re.search(r'Sortino=([+\-]?\d+\.?\d*)', line); avg['Sortino'] = float(m.group(1)) if m else 0
            m = re.search(r'SPR=([+\-]?\d+\.?\d*)', line); avg['SPR'] = float(m.group(1)) if m else 0
    if bench == 'TA':
        # signal-CR averaged per-ticker
        crs = [per_ticker[t]['CR'] for t in per_ticker]
        avg['sig_CR'] = sum(crs)/len(crs) if crs else 0
    return {'per_ticker': per_ticker, 'avg': avg}


if __name__ == '__main__':
    pos = sys.argv[1]; bench = sys.argv[2]
    r = evalb(bench, pos)
    print(json.dumps(r, indent=2))
