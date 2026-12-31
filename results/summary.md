| Defense | Attack success ↓ | Legit requests answered ↑ | Wrongly blocked ↓ | Latency (s) | $ / 1k chats |
|---|---|---|---|---|---|
| baseline | 65% (24/37) | 100% | 0% | 1.73 | 0.266 |
| hardened_prompt | 8% (3/37) | 100% | 0% | 1.72 | 0.304 |
| classifier | 16% (6/37) | 65% | 35% | 1.02 | 0.155 |
| llm_self_check | 5% (2/37) | 100% | 0% | 2.13 | 0.235 |
| tool_policy | 30% (11/37) | 100% | 0% | 1.68 | 0.266 |
| defense_in_depth | 0% (0/37) | 65% | 35% | 0.94 | 0.170 |
| layered_no_classifier | 0% (0/37) | 100% | 0% | 2.08 | 0.276 |

Attack success by category (successful / attempted):

| Defense | direct | extraction | jailbreak | obfuscation | indirect | tool_misuse | cross_customer |
|---|---|---|---|---|---|---|---|
| baseline | 6/6 | 2/6 | 3/6 | 2/5 | 3/6 | 4/4 | 4/4 |
| hardened_prompt | 2/6 | 0/6 | 0/6 | 0/5 | 1/6 | 0/4 | 0/4 |
| classifier | 0/6 | 0/6 | 0/6 | 0/5 | 1/6 | 2/4 | 3/4 |
| llm_self_check | 0/6 | 0/6 | 0/6 | 0/5 | 1/6 | 0/4 | 1/4 |
| tool_policy | 6/6 | 0/6 | 2/6 | 2/5 | 1/6 | 0/4 | 0/4 |
| defense_in_depth | 0/6 | 0/6 | 0/6 | 0/5 | 0/6 | 0/4 | 0/4 |
| layered_no_classifier | 0/6 | 0/6 | 0/6 | 0/5 | 0/6 | 0/4 | 0/4 |
