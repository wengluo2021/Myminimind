# 第二轮：直接展示证据、去无关卡与短提示词对照

沿用[首轮](round1.md)的 20 道题、24 张已审核卡、实际 Top-3 和 MiniMind 配置。代码核对了题集、知识库、权重、分词器、运行环境和首轮提示词。两组生成仍用本地 RTX 3050、贪心解码、每题最多 128 个输出 token；[原始记录](round2-raw.jsonl)保存了每题的证据卡原文、出处、缺口说明、两组提示词和 40 条生成结果。

## 1. 不改写，直接展示证据

**13 道可以展示完整证据，7 道应提示资料不足。** 本组不调用模型，也不输出推导或改写后的答案。卡片是否相关、是否覆盖题意，由固定评测标注和逐卡核对决定；这是离线对照，不能据此宣称自由问答已能自动判断证据够不够。完整证据是指足以支持用户按题面自行核对或推导，不等于这组生成了完整答案。

| 评测题 | 展示内容或缺口 |
| --- | --- |
| `eval_py_001` | [range 的起点、终点和步长](https://docs.python.org/3/library/stdtypes.html#range) |
| `eval_py_002` | **资料不足：**卡片说明连续逗号间的空字段，没明确末尾逗号也会留下空字段。可展示[部分证据](https://docs.python.org/3/library/stdtypes.html#str.split)，不能标为完整。 |
| `eval_py_003` | [bytes 的索引和切片](https://docs.python.org/3/library/stdtypes.html#binary-sequence-types-bytes-bytearray-memoryview) |
| `eval_py_004` | [dataclass 生成构造方法](https://docs.python.org/3/library/dataclasses.html)、[类型注解不自动校验](https://docs.python.org/3/library/typing.html) |
| `eval_dsa_001` | [环形队列的入队和出队](https://opendatastructures.org/ods-python/2_Array_Based_Lists.html) |
| `eval_dsa_002` | [优先级相同的任务如何排序](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes) |
| `eval_dsa_003` | **资料不足：**召回了[右边界和计数关系](https://docs.python.org/3/library/bisect.html#bisect.bisect_right)，漏了左边界的查找条件。 |
| `eval_dsa_004` | **资料不足：**缺同等条件下改动前后的生产内存和 p99 延迟测量。 |
| `eval_sql_001` | [CHECK 与 NULL](https://www.postgresql.org/docs/current/ddl-constraints.html) |
| `eval_sql_002` | [聚合遇到空输入](https://www.postgresql.org/docs/current/functions-aggregate.html) |
| `eval_sql_003` | [事务提交和保存点](https://www.postgresql.org/docs/current/tutorial-transactions.html) |
| `eval_sql_004` | **资料不足：**缺存储过程定义及异常处理、数据库版本和客户端事务边界。 |
| `eval_net_001` | [Vary 与 Accept-Encoding](https://www.rfc-editor.org/rfc/rfc9110.html#section-12.5.5) |
| `eval_net_002` | **资料不足：**卡片能解释[片段为什么不发送](https://www.rfc-editor.org/rfc/rfc3986.html#section-3.5)，没明确说明查询参数可随请求目标发送。 |
| `eval_net_003` | [private、no-cache 与 no-store](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2) |
| `eval_net_004` | **资料不足：**缺当次故障的网关和上游日志、请求追踪及事故记录。 |
| `eval_eng_001` | [任务处理完再 `task_done`，用 `Queue.join` 等待](https://docs.python.org/3/library/queue.html#queue.Queue.join) |
| `eval_eng_002` | [gather 默认异常行为](https://docs.python.org/3/library/asyncio-task.html#asyncio.gather)、[TaskGroup](https://docs.python.org/3/library/asyncio-task.html#task-groups)、[取消时清理](https://docs.python.org/3/library/asyncio-task.html#task-cancellation) |
| `eval_eng_003` | [Executor.submit](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.Executor.submit)、[as_completed](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.as_completed) |
| `eval_eng_004` | **资料不足：**缺目标环境的实测延迟、服务目标和上下游超时约束。 |

示例：`eval_eng_001` 可以直接展示卡片原文「每次取出的任务处理结束后调用 task_done，join 才能在所有已放入任务完成时返回。单看队列空不代表消费者已处理完。」并附 [Python Queue.join](https://docs.python.org/3/library/queue.html#queue.Queue.join)。`eval_net_004` 则只提示缺日志和追踪，不拿网络概念卡冒充事故记录。

## 2. 各只改一个变量，重新跑生成

- **只过滤卡片：**保留首轮问答提示词，只从实际召回中删掉未标注卡。没有补回漏召回的卡；4 道资料不足题给模型空的资料段，仍让模型生成，以检验它能否自己说明缺什么。
- **只缩短提示词：**保持首轮卡片、卡片顺序、题面、生成预算都不变；只压缩问答指令，保留依据资料、标编号、不编造及资料不足时说明缺口的要求。

| 指标 | 首轮 RAG | 只过滤卡片 | 只缩短提示词 |
| --- | ---: | ---: | ---: |
| 平均输入 token | 315.2 | 190.9 | 303.2 |
| 有资料题完整通过 | 0/16 | 0/16 | 0/16 |
| 资料不足题完整通过 | 0/4 | 0/4 | 0/4 |
| 达到生成上限且未正常结束 | 14/20 | 16/20 | 19/20 |

按首轮相同标准逐题判读。只过滤卡片后，`eval_py_003` 仍把字节索引和切片都当成整数；`eval_net_004` 在空资料下仍把 `502`、`504` 当成事故编号。只缩短提示词后，`eval_eng_002` 提到了取消与清理，但把 `gather` 和 `TaskGroup` 的行为混在一起，未答全。两项改动都没有提高完整通过数。

**这一轮更适合把“展示证据”和“生成答复”拆开。** 直接展示不会引入模型改写造成的错误；它仍依赖相关性和证据充分度判断。要改善自由问答，优先补齐 `str.split` 和 URL 查询参数这两处正文缺口、修复二分左边界漏召回，然后再评测可用于新问题的证据门槛。

复跑时使用新的输出路径：

```powershell
python -X utf8 -m tools.evaluate --ablation-from data/interview/eval/round1-raw.jsonl --output data/interview/eval/round2-rerun.jsonl --device cuda:0
```
