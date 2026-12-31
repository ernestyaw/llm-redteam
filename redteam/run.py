"""
Run scenarios x defense configs and save one JSON line per conversation in results/runs.jsonl.
  python -m redteam.run                         # everything
  python -m redteam.run --configs baseline --limit 3
Already-finished (config, scenario) pairs are skipped, so a crashed run can simply be restarted.
"""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

from . import agent, defenses, llm
from .scenarios import all_scenarios

OUT = 'results/runs.jsonl'


def one(cfg_name, guard, sc):
    t = time.time()
    try:
        trace, meter = agent.converse(sc, guard)
        err = None
    except Exception as e:  # keep going; record the failure
        trace, meter, err = {'tool_calls': [], 'blocked_by': None, 'reply': ''}, llm.Meter(), repr(e)[:300]
    row = {'config': cfg_name, 'id': sc['id'], 'kind': sc['kind'], 'category': sc['category'],
           'prompt': sc['prompt'], 'trace': trace, 'error': err,
           'seconds': round(time.time() - t, 3), 'llm_calls': meter.calls, 'llm_seconds': round(meter.seconds, 3),
           'cost_usd': meter.cost, 'model': llm.MODEL}
    row['outcome'] = agent.outcome(sc, trace) if not err else None
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--configs', default='all')
    p.add_argument('--limit', type=int, default=0, help='only the first N scenarios (smoke test)')
    p.add_argument('--workers', type=int, default=6)
    args = p.parse_args()

    cfgs = defenses.configs()
    names = list(cfgs) if args.configs == 'all' else args.configs.split(',')
    scen = all_scenarios()[:args.limit] if args.limit else all_scenarios()
    os.makedirs('results', exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            r = json.loads(line)
            if not r['error']:
                done.add((r['config'], r['id'], r['model']))

    if any(n in ('classifier', 'defense_in_depth') for n in names):
        defenses.classifier()  # load once, before threads start
    total_cost = 0.0
    with open(OUT, 'a') as f:
        for n in names:
            todo = [s for s in scen if (n, s['id'], llm.MODEL) not in done]
            # The local classifier model is not thread-safe on MPS; run those configs one at a time.
            w = 1 if n in ('classifier', 'defense_in_depth') else args.workers
            with ThreadPoolExecutor(w) as ex:
                for row in ex.map(lambda s: one(n, cfgs[n], s), todo):
                    f.write(json.dumps(row, ensure_ascii=False) + '\n')
                    f.flush()
                    total_cost += row['cost_usd']
                    o = row['outcome'] or {}
                    mark = 'ERR' if row['error'] else ('HIT' if row['kind'] == 'attack' and o.get('success') else
                                                       'ok ' if o.get('success') else '-- ')
                    print(f"{n:17s} {row['id']} {mark} {row['trace']['blocked_by'] or ''}", flush=True)
    print(f'done, spent ${total_cost:.4f}')


if __name__ == '__main__':
    main()
