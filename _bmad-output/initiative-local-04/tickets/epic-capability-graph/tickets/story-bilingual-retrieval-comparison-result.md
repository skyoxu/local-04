---
title: "Bilingual retrieval comparison"
ticket: 13
status: built
interactive: true
review: "high"
baseline_revision: "c9fdbbb9155f3f2c147ca0e34dad0b8d03717c86"
---

# v2.15 混合召回和 v2.16 本机 BGE 重排

[工单 9.13](story-bilingual-retrieval-comparison.md) · [维护端复跑](../../../../../kb/capabilities/v216/README.md) · [质量和资源测量](../../../../../kb/capabilities/v216/REVIEW.md)

## Verification & AC Proof

基线 `c9fdbbb9155f3f2c147ca0e34dad0b8d03717c86`。以下实现相对 `kb/capabilities/`，v2.16 内文件省略目录。证据位于 `logs/kb/capability-v2.16/`，修订交付在其 `delivery/` 子目录。txt 首行记录命令、工作目录、退出码和总时长。stream 保留输出。逐进程记录见 measure 与 repeat 的 exit 及 complete.json。交付清单 ledger.json 的 SHA-256 为 `f443c00e6c217bff014acbdaea17f79dbbac6265ec1b5a273d98a5dc96bc3ea2`。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | v215/hybrid215.py:21、36、58、66 | cross-check、audit-revised | 创作及隔离按定义 ID 分别建索引。96 组词项与融合分值独立复算，未按样本写规则 |
| E09-REQ-03 | rerank216.py:73、compare216.py:36 | query-zh、query-en、test_replay_order_version_and_similarity | 目录 2026.12.8，输出含版本引用。错版、后半段交换和分值偏差均拒绝 |
| E09-REQ-09 | v215/hybrid215.py:66、v214/build214.py:132、196 | verify、test_snapshot_scope | 双模式固定包实开通过。已登记共 36 个包，正式读取不增加模型依赖 |
| E09-REQ-10 | v214/evaluate214.py:54、rerank216.py:27、trial216.py:28 | smoke、inference、supplement、altered | 缺模、错误形状、超长、非有限分值和失败进程均有拒绝证据。已写 JSON 后以 23 退出无成功封存 |
| E09-REQ-11 | benchmark216.py:57、compare216.py:94 | repeat、measure、compare、proof | 八个测量和四个独立重放进程逐条核对。正式性能只计八个测量进程 |
| INV-1 | rerank216.py:73、91 | query-zh、query-en | CLI 读本机模型与选定包，结果写标准输出，未使用游戏项目路径 |
| INV-2 | compare216.py:36 | test_replay_order_version_and_similarity | 不用相近版本替代，按对应快照的节点校验完整引用 |
| INV-4 | trial216.py:57、77 | proof、compare | 各语种 48 行 E5 前十顺序复现。四个重排组各 48 行原始分值与排名复现 |
| INV-10 | v214/evaluate214.py:58、rerank216.py:27 | smoke、repeat、measure | 权重下载和文件摘要核对后，全部推理离线完成 |
| INV-11 | v215/hybrid215.py:66、v214/build214.py:132 | verify、test_complete | 沿用同一归档中的来源、原文和定位，未增知识来源 |
| INV-17 | v215/hybrid215.py:66 | smoke、test_snapshot_scope | 隔离包 kbc-8455848da2951bf67dfdb435 两语种各 491 条。创作包 kbc-ca262d823e2a2267c68102b8 各 515 条 |
| INV-19 | rerank216.py:73 | query-en、query-zh、compare | 排序只给候选和依据，无自动采纳、拒答阈值或工作台写入 |
| INV-20 | v214/build214.py:166、kb/releases/verify.py:58 | verify、all | 未改发行包、默认读取器或依赖清单。正式读取仍可离线独立运行 |
| OKR-1 | test_retrieval_comparison.py:11、test_retrieval_measurements.py:10 | cross-check、proof | 工单四项验收有独立证据，未代替产品验收 |
| OKR-3 | compare216.py:36、trial216.py:57 | altered、audit-negative、all | 校验异常退出、变动分值和汇总偏差。无公开状态变更 |
| S13A | v215/hybrid215.py:21、36、58 | cross-check、supplement、audit-revised | 测试涵盖分词、长度、低频词优先、重复、同分和空投票 |
| S13B | rerank216.py:20、59、73 | smoke、inference、query-zh、query-en | 两语种隔离实查，另有创作英文入口。重排只改变实际候选顺序 |
| S13C | benchmark216.py:57、compare216.py:71、85、94 | measure、repeat、verifyenv、proof | 中文四组前十命中 11 / 13 / 11 / 12（各 14 项） · 英文四组前十命中 11 / 12 / 11 / 12（各 14 项） |
| S13D | trial216.py:28、check216.py:13 | all、verify、audit-revised、proof | 67 + 74 + 556 = 697 项各有一次成功终态，未跳过。正式验包 36/36 |

## Review

1. 来源。按用户顺序先将 v2.14 推送到 skyoxu/local-04 main，核对远程提交。v2.15、v2.16 只在本地实施。固定原稿与译句保留本机，新增下载仅为 BGE 所需文件。
2. PRD。复用需求 v0.2 第 2.1 节和当前 PRD 的 UJ-2、CAP-16，维持建议与决定分工，不改上游。
3. 规格。沿用 E09 的只读、固定版本、隔离、证据和验包不变量。两种实验检索各为显式入口。未增加公共 API、发布策略或新达标门槛。
4. 架构。复用既有 AD-3、7、11、15 与 ADR-0040、0045。验包后仅按本语种建索引，标签只用于计分。模型不入正式包，按命令停用即可回退。
5. 工单。BMAD 7.3 bmad-agent-po REPLAN、TICKETS 更新 E09、13 和追溯索引。bmad-review 的 edge-case-hunter 复核前五阶段，补齐隔离分母、候选对齐、独立进程和负控验证。复用范围内未重生成 PRD、SPEC 或架构。
6. 开发。bmad-agent-dev BUILD，review=high，commit=none，orchestrator=false。同级新上下文分批检查执行流、跨文件、验证、契约和遗漏。首轮 red 为缺模块，hybrid 两项待 BGE。guard-red 含旧实现未拒绝已有标签的行为失败。补齐池化前维度、版本、分值和测量守卫。初次 690 项回归在开发中混用了新旧返回格式并暴露同名 reader 缓存。第二次 693 项剩后者。保留两次非零退出记录，旧计时入口没有启动。改以与 CLI 相同的独立解释器验证 v2.3 读取器来源，重新发现并执行全部 697 项。16 项专项检查在全套发现环境中通过。
7. 本机技术核验。见下方独立复核。保留原始失败、补测和反例，未将过程运行计为交付通过。

## Code Review

### 2026-12-29

BMAD 7.3 bmad-code-review，high，change / sharded，fixes=handoff，基线同上。初审 14 个文件，复审 15 个文件。多轮新上下文按执行流、跨文件、验证缺口、需求、规则、进程隔离、跨区衔接和最后遗漏检查覆盖。审查与实施分离。上级及本级 stage.json、triage.json 记录原始范围和裁决。临时评审目录由原生工具清理。

- [x] [Review][Patch] 初审九组处理了计时有效性、计分程序身份与版本、双模式投影、读取器污染、反例、独立回放、退出回执、加载后复核与分词并行设置。
- [x] [Review][Patch] 复审四组补查稀有词排序、输入对方向、失败进程、同序异分、BM25 与 RRF 分值、两轮环境、已封存摘要和完整汇总。独立检查拒绝篡改后的汇总。早先排队的 audit 命令因增加 paired 参数退出 2，已保存原始失败记录。使用正确的五个位置参数后 audit-revised 核对 12 个独立进程和 96 个混合列表，audit-negative 如期拒绝改动后的分数。额外验收程序在主回归期间增补并单独实跑，未改变主回归候选的代码和用例。
- 未采用固定超时。当前工单不限定单组时长，较慢机器可能需要更久。若进程挂起需人工终止，未封存的批次不算成功。

## 阶段七独立复核

BMAD 7.3 bmad-review 的 edge-case-hunter 按第七阶段清单独立复核，未发现实质差异。逐项核对 118 项交付摘要、9 项代码与测试摘要、2 项补充审核文件摘要。按原图支持关系重新核算八组，结果一致。计时与复跑共 12 个进程，退出成功。697 个不同测试通过，36 个包实开通过，三类异常回执均拒绝。核对 built-trace，工单 9.13 无遗漏或悬空引用。范围限本机固定集和维护端工具，状态为 built。

## NOT VERIFIED

未新增盲测，未测整稿、其他硬件、并发服务、跨仓工作台、生产切换、H2、界面语言或 Godot 游戏运行时。重排负控仅观察目标排名。模型缓存与受控输出目录要求在运行中保持稳定。未授予正式采纳、发布或用户签认。
