# TradingTeam — Supplementary Code

This directory contains the core implementation code for **TradingTeam**, a multi-agent
trading system with dynamic multi-agent instantiation and programmatic orchestration.

## Layout

```
tradeteam/
├── workflows/
│   ├── trading_operators.py    ← IR operator registry (§3.2)
│   ├── llm_trading_agents.py   ← per-operator LLM executor
│   ├── dataevolver.py          ← meta agent + orchestration agent (§3.1, §3.2)
│   ├── ptc_runtime.py          ← typed program compile + execute (§3.2)
│   ├── llm_client.py           ← LLM client wrapper
│   └── common.py               ← formatting / normalization utilities
├── graph/
│   ├── setup.py                ← agent-DAG assembly
│   ├── propagation.py          ← data-flow propagation between nodes
│   └── conditional_logic.py    ← regime-conditional branch selection
└── agents/
    ├── analyst/                ← domain-scoped analyst prompts and tools
    │   ├── fundamental_analyst.py
    │   ├── news_analyst.py
    │   ├── policy_analyst.py
    │   └── technical_analyst.py
    └── utils/                  ← shared agent state definitions

minimal_constraints.py          ← operator-level position bounds (clamp)
generic_constraints.py          ← feature-level rules (trend / mean-revert / earnings)
apply_exhaustion_guard.py       ← exhaustion primitive implementation
eval_util.py                    ← per-benchmark protocol replay
evaluate_position_pct_replay.py ← position-percent execution replay
```

## Mapping to the paper

| Paper concept                       | Code location                                                        |
|-------------------------------------|----------------------------------------------------------------------|
| Meta agent (f_inst)                 | `tradeteam/workflows/dataevolver.py`                                 |
| Orchestration agent (f_synth)       | `tradeteam/workflows/dataevolver.py`, `tradeteam/workflows/ptc_runtime.py` |
| Reflection agent (f_evolve)         | `tradeteam/workflows/dataevolver.py` (evolve hooks)                  |
| IR primitives (I)                   | `tradeteam/workflows/trading_operators.py`                           |
| Agent pool (A)                      | `tradeteam/agents/analyst/`                                          |
| Program execution (f_exec)          | `tradeteam/workflows/ptc_runtime.py`                                 |
| Position bounds (clamp)             | `minimal_constraints.py`                                             |
| Feature-level policy rules          | `generic_constraints.py`, `apply_exhaustion_guard.py`                |
| Benchmark protocol replay           | `eval_util.py`, `evaluate_position_pct_replay.py`                    |

## Running

The code expects a benchmark data directory (per-benchmark
`{ticker}_daily_prices.csv` + news / fundamental data), and produces a `positions.json`
output stream per benchmark under `./snapshots/results/{TG,TA,IB,FC,SB}/`.

The produced positions can be replayed against the official protocol via
`eval_util.evalb(bench, positions_json_path)`.

## Notes

- All absolute paths have been removed. All references are relative to the
  supplementary directory root.
- The `snapshots/results/` directory referenced above holds the intermediate
  execution traces of the reflection-based evolution loop; the final
  `positions.json` under each benchmark is the position stream evaluated in
  the main tables.
- LLM calls go through `tradeteam/workflows/llm_client.py`; supply a
  `LLM_API_KEY` environment variable for your provider before running.
