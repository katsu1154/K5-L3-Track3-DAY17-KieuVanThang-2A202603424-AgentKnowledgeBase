# Benchmark results

25 questions · generator = MODEL_STRONG (`gemma-4-31b-it`) · judge = same model, judge cost excluded

prices (USD per 1M tokens in / out, as recorded per row): strong 0.3 / 2.5 · fast 0.1 / 0.4

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 34% | 0% | 3.50 | 1.0 | 41 / 101 | 0.0003 | 0 |
| flat | 96% | 93% | 16.16 | 1.0 | 1051 / 69 | 0.0005 | 0 |
| agentic | 16% | 92% | 128.76 | 2.2 | 1952 / 75 | 0.0005 | 0 |
| wiki | 12% | 88% | 95.35 | 1.0 | 1001 / 16 | 0.0003 | 0 |
| graph | 20% | 82% | 92.60 | 1.0 | 2633 / 48 | 0.0009 | 0 |
| hybrid | 0% | 100% | 86.06 | 1.0 | 2657 / 24 | 0.0009 | 0 |

## Accuracy by question type

| type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|
| aggregation (n=2) | 0% | 75% | 0% | 0% | 50% | – |
| conflict (n=1) | 50% | 50% | 0% | 100% | 0% | – |
| cross_component (n=3) | 50% | 100% | 0% | 0% | 33% | – |
| multi_hop (n=4) | 12% | 100% | 25% | 0% | 25% | – |
| single_hop (n=13) | 38% | 100% | 8% | 0% | 0% | 0% |
| unanswerable (n=2) | 50% | 100% | 100% | 100% | 100% | – |

## One-off indexing cost

| index | LLM calls | tokens in / out | LLM time (s) | cost (USD) |
|---|---|---|---|---|
| wiki | 122 | 196992 / 30596 | 548.7 | 0.0479 |
| graph | 100 | 109495 / 57340 | 695.1 | 0.0508 |

## Per-question scores

| id | type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|---|
| q01 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q02 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q03 | single_hop | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| q04 | single_hop | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| q05 | single_hop | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q06 | multi_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q07 | aggregation | 0.0 | 0.5 | 0.0 | 0.0 | 0.0 | – |
| q08 | single_hop | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | – |
| q09 | cross_component | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q10 | cross_component | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | – |
| q11 | conflict | 0.5 | 0.5 | 0.0 | 1.0 | 0.0 | – |
| q12 | single_hop | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q13 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q14 | cross_component | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q15 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q16 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q17 | multi_hop | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | – |
| q18 | multi_hop | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q19 | single_hop | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q20 | single_hop | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q21 | aggregation | 0.0 | 1.0 | 0.0 | 0.0 | 1.0 | – |
| q22 | single_hop | 0.5 | 1.0 | 0.0 | 0.0 | 0.0 | – |
| q23 | multi_hop | 0.0 | 1.0 | 0.0 | 0.0 | 1.0 | – |
| q24 | unanswerable | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | – |
| q25 | unanswerable | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | – |

Prices come from PRICE_* in .env at run time (placeholders unless you set them); indexing cost is priced when the index is built. Latency = max(wall time, recorded LLM time): cache hits replay the original call latency.
