---
ADR-ID: ADR-0038
title: Bind a one-shot archive recovery and restrict the reader distribution
status: Accepted
decision-time: '2026-12-12'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_admin_archive.py
    assert: Restore only once, preserve old results and replay the distribution
scope: [kb/tool/, kb/contracts/, kb/decisions/]
tech-tags: [local-kb, archive, distribution]
depends-on: [ADR-0033, ADR-0034, ADR-0036, ADR-0037]
depended-by: []
supersedes: []
---

# ADR-0038 补档记录与只读分发范围

## Context

ADR-0033 要求原件缺失时能追溯一次补档。普通生命周期决定只有发布与退役两类。若补档改写生命周期，首轮候选就会失去原本语义。ADR-0034 还要求分发时剔除管理代码与决定记录。

## Decision

- 新增 [补档记录契约](../../kb/contracts/local-kb-restore.v1.schema.json)，与生命周期决定共用按序追加的 DR 编号、日期检查、写锁和快照事务。补档前后候选状态不变。新的目录行、查询和成功重开结果通过 `details.archive_restoration` 返回归档摘要与原件是否缺少预期摘要的标记。用户可据此判断来源是否经过比对。
- 命令为 `python kb/tool/local_kb_admin.py restore-archive <id@version> --archive <file> --decider <actor> --date YYYY-MM-DD --reason <reason> --catalog-version <version>`。提供缺档时登记的原件。模板只登记原包 `original.zip`。类型指南可用原正文，视觉参考可用唯一媒体文件，其他多文件版本使用只含普通文件的 ZIP，文件路径以版本目录为根。拒绝覆盖清单、路径穿越、重名、链接和超过 64 MiB 展开量的多文件输入。绑定输入包和完整登记清单两份摘要。条目自身的种类校验照常执行。
- 摘要不符或指针切换失败时，恢复原登记并支持重试。若 Windows 同时锁住指针和回滚目标，保留完整补档及其决定，读取仍指向旧快照。按明确的恢复提示解锁并执行同一版本号的 `snapshot`。禁止重复登记。
- `python kb/tool/local_kb_admin.py export-readonly --output <new-directory>` 将读取器、运行所需模式、指针、台账、历史快照及快照实际声明的原件和证据放入新目录。缺档版本无可读取的原件，保留其目录行。排除未登记草稿、测试、夹具、管理代码与决定原文。已存在目标不覆盖。使用现有快照标识验证位置，输出不回显本机绝对路径。

## Consequences

只读副本可以重放所有已登记快照，无法用来代替完整维护库。维护库须另做备份。物理断电恢复不在此次事务验证范围。
