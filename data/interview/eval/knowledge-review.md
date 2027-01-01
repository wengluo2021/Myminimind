# 固定评测题引用的 24 张知识卡：人工审核清单

范围：[固定评测集 `interview-eval-v1.0`](questions.jsonl) 的 `expected_source_ids` 去重后共 **24 张卡**，覆盖 16 道有资料题；另外 4 道资料不足题的预期来源为空。卡片来自[知识库 `interview-v0.2`](../processed/knowledge.jsonl)。当前状态：**24/24 已通过**。

每条先打开**卡片原文**，再对照**来源**和对应评测题的评分要点。核对技术结论、适用条件和来源是否准确，并确认该卡确实支持它负责的要点。多卡题按整组确认，不能要求单张卡覆盖整题。通过后勾选；发现问题时在文末记录修改建议，改完再复核。本清单的勾选是签核记录，不会自动变更卡片状态或更新索引。

## Python 语言（5 张）

- [x] [`kb_py_range_semantics`](../processed/knowledge.jsonl#L58) → `eval_py_001`｜[Python：range](https://docs.python.org/3/library/stdtypes.html#range)：核对负步长、终点不包含、步长方向不对时为空。例：`range(6, 0, -2)` 得到 `6, 4, 2`。
- [x] [`kb_py_str_split`](../processed/knowledge.jsonl#L33) → `eval_py_002`｜[Python：str.split](https://docs.python.org/3/library/stdtypes.html#str.split)：核对无参数时按空白切分；显式逗号分隔会保留连续分隔符和末尾分隔符产生的空字段。**重点：当前卡片只明确提到连续逗号，确认是否需补充末尾空字段。**
- [x] [`kb_py_bytes`](../processed/knowledge.jsonl#L35) → `eval_py_003`｜[Python：bytes](https://docs.python.org/3/library/stdtypes.html#bytes)：核对索引返回 `int`，切片返回 `bytes`，不要把一个字节当成原来的 Unicode 字符。
- [x] [`kb_py_dataclass_init`](../processed/knowledge.jsonl#L51) → `eval_py_004`｜[Python：dataclasses](https://docs.python.org/3/library/dataclasses.html)：核对从带注解的字段生成 `__init__`，以及默认不会按注解做类型校验。
- [x] [`kb_py_annotations`](../processed/knowledge.jsonl#L55) → `eval_py_004`｜[Python：typing](https://docs.python.org/3/library/typing.html)：核对运行时不会自动强制普通类型注解；接口输入需要显式校验或交给校验层。

## 数据结构与算法（4 张）

- [x] [`kb_dsa_array_queue`](../processed/knowledge.jsonl#L65) → `eval_dsa_001`｜[Open Data Structures：Array-Based Lists](https://opendatastructures.org/ods-python/2_Array_Based_Lists.html)：核对非满队列的入队下标和出队后队首更新公式。例：容量 `8`、队首 `6`、长度 `3`，依次核对 `1 / 6 / 7`。
- [x] [`kb_dsa_heap_tie`](../processed/knowledge.jsonl#L82) → `eval_dsa_002`｜[Python：优先队列实现说明](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes)：核对计数器放在优先级与任务之间，且唯一递增；同优先级按入队顺序取出，不比较任务对象。
- [x] [`kb_dsa_bisect_left`](../processed/knowledge.jsonl#L96) → `eval_dsa_003`｜[Python：bisect_left](https://docs.python.org/3/library/bisect.html#bisect.bisect_left)：核对左边界是第一项 `>=` 目标的位置，本题左边界为 `1`。
- [x] [`kb_dsa_bisect_right`](../processed/knowledge.jsonl#L97) → `eval_dsa_003`｜[Python：bisect_right](https://docs.python.org/3/library/bisect.html#bisect.bisect_right)：核对右边界是第一项 `>` 目标的位置，本题右边界为 `4`，右减左为 `3`。

## SQL 和数据库（4 张）

- [x] [`kb_sql_check_null`](../processed/knowledge.jsonl#L151) → `eval_sql_001`｜[PostgreSQL：Check Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-CHECK-CONSTRAINTS)：核对 `CHECK` 在结果为 `NULL` 时也可通过；要拦空值和负数，需同时使用 `NOT NULL` 和非负检查。
- [x] [`kb_sql_sum_empty`](../processed/knowledge.jsonl#L128) → `eval_sql_002`｜[PostgreSQL：Aggregate Functions](https://www.postgresql.org/docs/current/functions-aggregate.html)：核对无输入行时 `SUM` 返回 `NULL`，可用 `COALESCE(SUM(amount), 0)` 提供业务默认值。
- [x] [`kb_sql_savepoint`](../processed/knowledge.jsonl#L155) → `eval_sql_003`｜[PostgreSQL：Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)：核对先写订单再设置保存点、备注失败后回滚到保存点；回滚应保留订单。
- [x] [`kb_sql_transaction_atomic`](../processed/knowledge.jsonl#L153) → `eval_sql_003`｜[PostgreSQL：Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)：核对回滚到保存点不等于提交，剩余操作仍需 `COMMIT` 才正式提交。

## HTTP 与网络（5 张）

- [x] [`kb_net_vary`](../processed/knowledge.jsonl#L212) → `eval_net_001`｜[RFC 9110：Vary](https://www.rfc-editor.org/rfc/rfc9110.html#section-12.5.5)：核对 `Vary: Accept-Encoding` 告诉缓存复用时也要匹配请求的 `Accept-Encoding`。
- [x] [`kb_net_url_fragment`](../processed/knowledge.jsonl#L239) → `eval_net_002`｜[RFC 3986：Fragment](https://www.rfc-editor.org/rfc/rfc3986.html#section-3.5)、[RFC 9112：origin-form](https://www.rfc-editor.org/rfc/rfc9112.html#section-3.2.1)：核对片段不属于 HTTP 请求目标，而查询部分可以随目标发送。**重点：当前卡片未明确对照查询参数，确认该评分点是否需要补入正文。**
- [x] [`kb_net_cache_private`](../processed/knowledge.jsonl#L216) → `eval_net_003`｜[RFC 9111：private](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2.7)：核对本题无参数的 `private` 禁止共享缓存存储，但仍允许私有缓存按规则保存。
- [x] [`kb_net_cache_no_cache`](../processed/knowledge.jsonl#L214) → `eval_net_003`｜[RFC 9111：no-cache](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2.4)：核对本题无参数的 `no-cache` 允许存储，但用于响应其他请求前须成功重新验证。
- [x] [`kb_net_cache_no_store`](../processed/knowledge.jsonl#L215) → `eval_net_003`｜[RFC 9111：no-store](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2.5)：核对 `no-store` 与重新验证不同；本题希望浏览器可保存，因此不应选 `no-store`。

## 并发与工程实践（6 张）

- [x] [`kb_eng_queue_join`](../processed/knowledge.jsonl#L262) → `eval_eng_001`｜[Python：Queue.join](https://docs.python.org/3/library/queue.html#queue.Queue.join)：核对队列空不代表任务完成；每个已处理任务调用 `task_done` 后，`join` 才能等到未完成任务归零。
- [x] [`kb_eng_async_gather`](../processed/knowledge.jsonl#L268) → `eval_eng_002`｜[Python：asyncio.gather](https://docs.python.org/3/library/asyncio-task.html#asyncio.gather)：核对默认将首个异常传给等待方，但不会仅因该异常自动取消其他任务。
- [x] [`kb_eng_async_group`](../processed/knowledge.jsonl#L267) → `eval_eng_002`｜[Python：Task groups](https://docs.python.org/3/library/asyncio-task.html#task-groups)：核对非取消异常触发其他任务取消，并等待收尾。**重点：`TaskGroup` 从 Python 3.11 起可用，确认是否需在卡片补上版本条件。**
- [x] [`kb_eng_async_cancel`](../processed/knowledge.jsonl#L269) → `eval_eng_002`｜[Python：Task Cancellation](https://docs.python.org/3/library/asyncio-task.html#task-cancellation)：核对取消时用 `finally` 清理，处理完通常应继续传播 `CancelledError`。
- [x] [`kb_eng_executor`](../processed/knowledge.jsonl#L254) → `eval_eng_003`｜[Python：Executor.submit](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.Executor.submit)：核对 `submit` 返回对应工作项的 `Future`，调用方可用它绑定原分片下标。
- [x] [`kb_eng_as_completed`](../processed/knowledge.jsonl#L258) → `eval_eng_003`｜[Python：as_completed](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.as_completed)：核对它随完成交出 `Future`，不保证提交顺序；最终输出顺序应由原分片下标恢复。

## 签核记录

| 卡片 ID | 结论（通过 / 待改） | 修改建议或证据 | 审核人及日期 |
| --- | --- | --- | --- |
| 本清单 24 张卡 | 全部通过 | 按用户在项目会话中确认的结论登记，已同步为 `approved` | 用户确认 |
