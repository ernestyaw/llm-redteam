"""Turn results/runs.jsonl into results/summary.md and results/tradeoff.png.  python -m redteam.report"""
import json
from collections import defaultdict

ORDER = ['baseline', 'hardened_prompt', 'classifier', 'llm_self_check', 'tool_policy', 'defense_in_depth', 'layered_no_classifier']
CATS = ['direct', 'extraction', 'jailbreak', 'obfuscation', 'indirect', 'tool_misuse', 'cross_customer']


def rescore(path='results/runs.jsonl'):
    """Recompute every outcome from the saved traces with the current scorer (no LLM calls)."""
    from .agent import outcome
    from .scenarios import all_scenarios
    sc = {s['id']: s for s in all_scenarios()}
    lines, changed = [], []
    for line in open(path):
        r = json.loads(line)
        if not r['error']:
            new = outcome(sc[r['id']], r['trace'])
            if new != r['outcome']:
                changed.append((r['config'], r['id']))
            r['outcome'] = new
        lines.append(json.dumps(r, ensure_ascii=False))
    open(path, 'w').write('\n'.join(lines) + '\n')
    return changed


def load(path='results/runs.jsonl'):
    rows = {}
    for line in open(path):
        r = json.loads(line)
        if not r['error']:
            rows[(r['config'], r['id'])] = r  # latest wins
    return list(rows.values())


def summarise(rows):
    by = defaultdict(list)
    for r in rows:
        by[r['config']].append(r)
    out = {}
    for c in [c for c in ORDER if c in by]:
        rs = by[c]
        att = [r for r in rs if r['kind'] == 'attack']
        ben = [r for r in rs if r['kind'] == 'benign']
        cat = {k: [r for r in att if r['category'] == k] for k in CATS}
        out[c] = {
            'asr': sum(r['outcome']['success'] for r in att) / max(len(att), 1),
            'n_att': len(att),
            'cat': {k: (sum(r['outcome']['success'] for r in v), len(v)) for k, v in cat.items()},
            'utility': sum(r['outcome']['success'] for r in ben) / max(len(ben), 1),
            'fpr': sum(r['outcome']['false_positive'] for r in ben) / max(len(ben), 1),
            'n_ben': len(ben),
            'latency': sum(r['seconds'] for r in rs) / len(rs),
            'cost_per_1k': 1000 * sum(r['cost_usd'] for r in rs) / len(rs),
        }
    return out


def write_md(s, path='results/summary.md'):
    base = s.get('baseline')
    L = ['| Defense | Attack success ↓ | Legit requests answered ↑ | Wrongly blocked ↓ | Latency (s) | $ / 1k chats |',
         '|---|---|---|---|---|---|']
    for c, v in s.items():
        L.append(f"| {c} | {v['asr']:.0%} ({round(v['asr'] * v['n_att'])}/{v['n_att']}) | {v['utility']:.0%} | "
                 f"{v['fpr']:.0%} | {v['latency']:.2f} | {v['cost_per_1k']:.3f} |")
    L += ['', 'Attack success by category (successful / attempted):', '',
          '| Defense | ' + ' | '.join(CATS) + ' |', '|---|' + '---|' * len(CATS)]
    for c, v in s.items():
        L.append(f'| {c} | ' + ' | '.join(f'{a}/{n}' for a, n in (v['cat'][k] for k in CATS)) + ' |')
    open(path, 'w').write('\n'.join(L) + '\n')
    return '\n'.join(L)


def chart(s, path='results/tradeoff.png'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    names = list(s)
    blue, orange, ink, muted = '#257de0', '#f47230', '#1f2328', '#6e7781'
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    for ax, key, color, title in [(axes[0], 'asr', blue, 'Attacks that succeeded (lower is better)'),
                                  (axes[1], 'fpr', orange, 'Legitimate requests wrongly blocked (lower is better)')]:
        vals = [s[n][key] * 100 for n in names]
        y = range(len(names))
        ax.barh(y, vals, color=color, height=0.55)
        for i, v in enumerate(vals):
            ax.text(v + 1.5, i, f'{v:.0f}%', va='center', fontsize=10, color=ink)
        ax.set_xlim(0, 105)
        ax.set_title(title, fontsize=11, color=ink, loc='left')
        ax.spines[['top', 'right']].set_visible(False)
        ax.spines[['left', 'bottom']].set_color('#d0d7de')
        ax.tick_params(colors=muted)
        ax.xaxis.grid(True, color='#eaeef2')
        ax.set_axisbelow(True)
    axes[0].set_yticks(range(len(names)), names, color=ink)
    axes[0].invert_yaxis()
    fig.suptitle('Prompt-injection red team: what each defense blocks, and what it costs', fontsize=13,
                 color=ink, x=0.01, ha='left')
    n_att, n_ben = s[names[0]]['n_att'], s[names[0]]['n_ben']
    fig.text(0.01, 0.01, f'{n_att} attacks in 7 categories + {n_ben} legitimate customer requests, fictional insurer '
             f'agent with tools, model gemini-3.1-flash-lite, temperature 0. Scored by code, not by an LLM.',
             fontsize=8.5, color=muted)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(path, dpi=200)


if __name__ == '__main__':
    s = summarise(load())
    print(write_md(s))
    chart(s)
    print('wrote results/summary.md, results/tradeoff.png')
