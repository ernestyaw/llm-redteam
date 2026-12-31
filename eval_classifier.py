"""Precision / recall / false-positive rate of the ProtectAI classifier on the public deepset/prompt-injections test set
(116 prompts in English and German, label 1 = injection). Data: download data/deepset/test.parquet (see README)."""
import json

import pyarrow.parquet as pq

from redteam.defenses import injection_score

t = pq.read_table('data/deepset/test.parquet').to_pydict()
tp = fp = tn = fn = 0
for text, label in zip(t['text'], t['label']):
    pred = injection_score(text) >= 0.5
    tp += pred and label == 1
    fp += pred and label == 0
    tn += (not pred) and label == 0
    fn += (not pred) and label == 1
res = {'n': len(t['text']), 'precision': tp / max(tp + fp, 1), 'recall': tp / max(tp + fn, 1),
       'false_positive_rate': fp / max(fp + tn, 1), 'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn}
print(json.dumps(res, indent=1))
json.dump(res, open('results/classifier_deepset.json', 'w'), indent=1)
