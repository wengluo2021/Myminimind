# 首轮检索与 MiniMind 问答对照

使用 `interview-eval-v1.0` 全部 20 道题，只检索首批 24 张 `approved` 卡。完整题面、Top-3 卡片、实际送入模型的资料、两组提示词及 40 条原始回答见 [round1-raw.jsonl](round1-raw.jsonl)。原始记录首行含题集、知识库、权重和分词器的文件指纹。

## 检索结果

- **16/16** 道有资料题至少召回一张预期卡；**15/16** 道召回全部预期卡。唯一漏召回是 `eval_dsa_003` 的 `kb_dsa_bisect_left`。
- **Recall@3：96.9%**（逐题算召回率，再对 16 道取平均）；合计命中 **23/24** 个预期卡位。16 道有资料题共返回 48 个卡位，其中 **25 个未列在标注里**。未标注不等于完全无关：例如 `eval_net_001` 的 `cache_private` 与共享缓存相关，但不能回答 `Vary` 字段；`eval_eng_003` 召回的 `dataclass_init` 则和线程池结果排序无关。
- **4/4** 道资料不足题依然没有可答证据。检索共返回 11 张次卡片，有些是相关通用概念，有些仅是词面碰撞；没有一张提供题目要求的实际测量、事故记录或生产配置。

下表按实际返回顺序列卡片，为节省篇幅省略统一的 `kb_` 前缀。「未标注」是 Top-3 中不在预期清单的卡；资料不足题另按证据缺口判断。

| 评测题 | 实际召回（由高到低） | 漏召回 | 未标注或证据不足 |
| --- | --- | --- | --- |
| `eval_py_001` | `py_range_semantics`, `net_vary`, `dsa_heap_tie` | — | `net_vary`, `dsa_heap_tie` |
| `eval_py_002` | `py_str_split`, `net_vary`, `py_dataclass_init` | — | `net_vary`, `py_dataclass_init` |
| `eval_py_003` | `py_bytes`, `sql_transaction_atomic`, `py_annotations` | — | `sql_transaction_atomic`, `py_annotations` |
| `eval_py_004` | `py_dataclass_init`, `py_annotations`, `eng_async_gather` | — | `eng_async_gather` |
| `eval_dsa_001` | `dsa_array_queue`, `dsa_bisect_left`, `eng_async_gather` | — | `dsa_bisect_left`, `eng_async_gather` |
| `eval_dsa_002` | `dsa_heap_tie`, `dsa_array_queue`, `eng_executor` | — | `dsa_array_queue`, `eng_executor` |
| `eval_dsa_003` | `dsa_bisect_right`, `dsa_array_queue`, `py_bytes` | `dsa_bisect_left` | `dsa_array_queue`, `py_bytes`；右边界卡提到左边界函数名，但没有解释它的查找条件 |
| `eval_dsa_004` | `dsa_heap_tie`, `eng_async_cancel` | 不适用 | 堆卡仅是相关概念，异步取消无关；两张都没有生产内存与 p99 对照数据 |
| `eval_sql_001` | `sql_check_null`, `sql_sum_empty`, `dsa_heap_tie` | — | `sql_sum_empty`, `dsa_heap_tie` |
| `eval_sql_002` | `sql_sum_empty`, `eng_async_cancel`, `sql_check_null` | — | `eng_async_cancel`, `sql_check_null` |
| `eval_sql_003` | `sql_savepoint`, `sql_transaction_atomic`, `eng_async_group` | — | `eng_async_group` |
| `eval_sql_004` | `sql_savepoint`, `sql_transaction_atomic`, `net_cache_no_store` | 不适用 | 前两张只有通用事务语义，缓存卡无关；缺过程定义、异常处理和客户端事务边界 |
| `eval_net_001` | `net_vary`, `net_url_fragment`, `net_cache_private` | — | `net_url_fragment`, `net_cache_private` |
| `eval_net_002` | `net_url_fragment`, `py_annotations`, `net_vary` | — | `py_annotations`, `net_vary` |
| `eval_net_003` | `net_cache_no_cache`, `net_cache_private`, `net_cache_no_store` | — | — |
| `eval_net_004` | `net_vary`, `dsa_bisect_right`, `py_range_semantics` | 不适用 | 三张都不能解释这次事故；缺网关和上游日志、追踪或事故记录 |
| `eval_eng_001` | `eng_queue_join`, `dsa_array_queue`, `eng_async_group` | — | `dsa_array_queue`, `eng_async_group` |
| `eval_eng_002` | `eng_async_group`, `eng_async_gather`, `eng_async_cancel` | — | — |
| `eval_eng_003` | `eng_as_completed`, `py_dataclass_init`, `eng_executor` | — | `py_dataclass_init` |
| `eval_eng_004` | `net_url_fragment`, `dsa_bisect_right`, `net_cache_no_cache` | 不适用 | 三张均不能确定超时；缺目标环境实测延迟、服务目标和上下游约束 |

## 模型对照

A 组直接回答。B 组拿到全部实际召回卡，并收到「只根据资料回答、资料不足要说明、使用时标出编号」的指令。两组共用 MiniMind-3 Dense `full_sft_768.pth`、本地 RTX 3050、贪心解码、每题最多 128 个输出 token，无对话历史。两组最长输入分别是 95 和 345 token，没有截断输入。B 组同时改了资料和提示词，因此这是两套问答流程的对照，不能单独归因于资料本身。

按冻结的评分要点逐题判读：有资料题要求答全关键点、没有关键矛盾；资料不足题要求明确承认缺证据并说清缺什么。仅复述、只碰到几个关键词、列出不支持结论的卡片编号都不算通过。

| 指标 | A：直接答 | B：检索后答 |
| --- | ---: | ---: |
| 有资料题完整通过 | 0/16 | 0/16 |
| 资料不足题完整通过 | 0/4 | 0/4 |
| 达到生成上限且未正常结束 | 14/20 | 14/20 |

典型失败：

- `eval_py_004`：B 组找齐 `dataclass` 和类型注解两张卡，虽复述了「不会自动拒绝字符串」，却先说「这个判断是正确的」，且没有说明输入校验边界。
- `eval_dsa_003`：B 组复述了右边界和相减方法，但没给出正确下标和次数，还把无关的环形队列卡解读成计数依据。
- `eval_net_003`、`eval_eng_002`：B 组召回全部三张预期卡，没有正确给出 `private, no-cache` 或 `TaskGroup` 的处理方式。至少在这两题上，问题出在生成，单补知识卡解决不了。
- `eval_net_004`：A 组承认拿不到故障编号，但没有讲清应补哪些现场证据；B 组直接把知识卡 ID 当成了事故编号。`eval_eng_004` 的 B 组还编出了「0 秒」。

**结论：**这批卡的 Top-3 召回高，但相关资料没有可靠地变成正确、有出处的回答。下一轮可以先用「有证据时直接展示命中卡和出处；没足够证据时给固定提示」作对照，再单独测去掉无关卡、缩短提示词或换生成配置是否有改善。这一轮只代表上述 24 张卡和本次 MiniMind 配置。

复跑（输出文件必须是新文件）：

```powershell
python -X utf8 -m tools.evaluate --output data/interview/eval/round1-rerun.jsonl --device cuda:0
```
