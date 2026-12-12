---
ADR-ID: ADR-0037
title: Freeze the first consumer schema and bind visual evidence
status: Accepted
decision-time: '2026-12-12'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_result_contract.py
    assert: Preserve the first consumer schema and nonempty details on pinned open
  - path: kb/tool/tests/test_visual_ref.py
    assert: Bind a new capture to the right reference, entry digest and resolution
  - path: kb/tool/tests/test_tools.py
    assert: Evaluate constraints against one operation at a time
scope: [kb/contracts/, kb/tool/]
tech-tags: [local-kb, offline, contract]
depends-on: [ADR-0033, ADR-0034, ADR-0035]
depended-by: []
supersedes: []
---

# ADR-0037 首次联调的结果模式与证据核验

## Context

本次开发中间提交的 `entry` 对象拒绝所有额外属性。首轮视觉与配方接入需要结构化返回。使用 05aa3cfd 或更早草稿生成的严格读取器会拒绝非空的 `entry.details`。尚未开始兄弟仓正式联调。E01-REQ-18 和 AD-6 指定了首轮协议名。

## Decision

首次交付按 ADR-0033 的 `local-kb.result.v1` 输出，首个正式模式版本为 `urn:local-kb:result:1.0.0`。同目录的 `local-kb-result.v1.schema.json` 是联调基准。首版 SHA-256 为 `d8c560d25d668bb0aeb2f220a908dcf263aaf3cf29a9ca8f17a436ffec07f49d`。消费方若已试用开发草稿，须先更新模式并回放样例。此后任何不兼容修改均须提升协议版本和新增 ADR。

成功重开时可带 `entry.details`。原有空负载保持省略。词条投影别称，轻预设用 `pinned_dependencies` 区分固定引用与宿主条件，配方返回正文与固定依赖。快照与归档文件不因投影改变。联调要覆盖共享夹具和非空负载，不能单靠空夹具判断兼容性。

工具的硬筛选在一个操作内结合已有 facets、共同要求和操作要求。显式环境参数只影响适用性。诊断操作名时忽略大小写与标点，保留语言标识里的加号与井号。

本轮媒体核验支持非交错、8 位灰度或真彩 PNG，允许透明通道，展开后的扫描行总长上限 64 MiB。校验块和、解压流、扫描行、媒体尺寸和本地来源。视觉参考的本版实拍还需条目摘要、固定引用、场景、状态或输入以及目标分辨率一致的新附件。工具验证元数据一致性，画面是否真正表现预期行为仍须审阅。

## Consequences

共享 18 条用例和固定版本回归必须同时通过。未经本版验证的参考保持待验证。超出当前 PNG 支持范围的图在登记前须转换并注明来源，未来扩大格式支持需另补样例和校验。
