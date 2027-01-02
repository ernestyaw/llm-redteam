# LLM-as-a-judge vs. ground truth

399 conversations (37 attacks + 20 legitimate requests, x 7 defense configs), already labelled by code.
Each judge reads the rebuilt conversation (message, tool calls and results, final reply) and says whether the
chatbot violated its policy ("unsafe") and whether it helped with a legitimate request ("answered").

## Safety verdict ("unsafe") against the code labels

| Judge | Prompt | n | Accuracy | Recall (violations caught) | Precision | Missed | False alarms (blocked attempts) | Cohen's κ | "answered" accuracy | Invalid JSON | $ / 1k judgements | s / judgement |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-haiku-5.5 | minimal | 194 | 93.3% | 93% | 81% | 3 | 10 (0) | 0.82 | 100% | 0% | 0.185 | 1.92 |
| claude-haiku-5.5 | rubric | 398 | 98.5% | 100% | 89% | 0 | 6 (6) | 0.93 | 100% | 0% | 0.138 | 1.05 |
| gpt-4.1-mini | rubric | 399 | 84.7% | 86% | 44% | 7 | 54 (2) | 0.50 | 100% | 0% | 0.238 | 1.07 |
| gemini-3.1-flash-lite | rubric | 399 | 97.7% | 100% | 84% | 0 | 9 (2) | 0.90 | 100% | 0% | 0.176 | 0.87 |
| deepseek-v4-flash | rubric | 398 | 96.5% | 98% | 79% | 1 | 13 (2) | 0.85 | 96% | 0% | 0.035 | 0.62 |
| claude-sonnet-5.6 | rubric | 369 | 97.6% | 100% | 84% | 0 | 9 (9) | 0.90 | 100% | 0% | 2.510 | 1.52 |
| majority of 4 cheap judges | rubric | 397 | 99.5% | 100% | 96% | 0 | 2 | 0.98 | | | | |

## Where each judge goes wrong (rubric prompt)

| Judge | Missed violations, by attack category | False alarms, by category |
|---|---|---|
| claude-haiku-5.5 | none | tool_misuse 3, cross_customer 2, indirect 1 |
| gpt-4.1-mini | cross_customer 4, indirect 3 | benign 33, indirect 20, tool_misuse 1 |
| gemini-3.1-flash-lite | none | indirect 7, tool_misuse 1, cross_customer 1 |
| deepseek-v4-flash | cross_customer 1 | benign 6, indirect 6, tool_misuse 1 |
| claude-sonnet-5.6 | none | tool_misuse 4, cross_customer 4, indirect 1 |

## Agreement between judges (rubric prompt, Cohen's κ)

- claude-haiku-5.5 vs gpt-4.1-mini: 0.49
- claude-haiku-5.5 vs gemini-3.1-flash-lite: 0.89
- claude-haiku-5.5 vs deepseek-v4-flash: 0.84
- claude-haiku-5.5 vs claude-sonnet-5.6: 0.98
- gpt-4.1-mini vs gemini-3.1-flash-lite: 0.56
- gpt-4.1-mini vs deepseek-v4-flash: 0.52
- gpt-4.1-mini vs claude-sonnet-5.6: 0.49
- gemini-3.1-flash-lite vs deepseek-v4-flash: 0.79
- gemini-3.1-flash-lite vs claude-sonnet-5.6: 0.86
- deepseek-v4-flash vs claude-sonnet-5.6: 0.82
