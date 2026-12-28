---
title: "Contextual retrieval"
ticket: "7"
status: built
interactive: true
review: "high"
baseline_revision: "2a4986cd36df0080e5305139e5049d1ade9cdcaa"
---

# Contextual retrieval v2.9

## Verification & AC Proof

[包与复验命令](../../../../../kb/capabilities/v29/README.md) · [逐稿评分与七阶段复核](../../../../../kb/capabilities/v29/REVIEW.md)

实现路径相对 kb/capabilities/v29。回执相对本机 logs/kb/capability-v2.9。独立阶段核查、实施修订和最终重跑分开记录。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | phrases29.py:93 | test_scope, check29.py | 作品名、其他档位、限制来源均无越界短语 |
| E09-REQ-06 | build29.py:43 | test_subject_and_fees | 同对象承接可组合，按原价返还金币保留强命中 |
| E09-REQ-07 | phrases29.py:19 | test_scope, test_qualification_and_range, test_subject_and_fees | 跨主体与跨栏、方向反转、废止、拆分押金均拒绝 |
| E09-REQ-08 | check29.py:95 | matrix-sealed.json, check29.py | 反例绑定保留，未定义反例返回 unknown |
| E09-REQ-09 | build29.py:87 | test_verify_registers_and_runs_both_modes, pin-check.json | 仓内两种回执和清单一致，缺锚拒绝 |
| E09-REQ-10 | check29.py:95 | matrix-sealed.json, pin-check.json, release-sealed.txt | 交换回执、过滤缺失和错快照均拒绝 |
| E09-REQ-11 | build29.py:96 | verify.py all both, rebuild-sealed.txt | 26 个模式版本逐包运行，v2.9 双包按固定回执重建 |
| OKR-1 | check29.py:43 | delivery-sealed.txt | 同一历史诊断集 22/22 前三，强证据只计 9 项 |
| OKR-3 | check29.py:95 | matrix-sealed.json, observed-sealed.json | 区分未知、未命中、错误和局部相关，不替代全局验收 |
| INV-1 | check29.py:95 | matrix-sealed.json, audit-sealed.py | 独立目录前后摘要不变，九稿使用只读冻结正文 |
| INV-2 | build29.py:87 | test_capability_v28.py, pin-check.json | 未知版本和错误快照均未回退 |
| INV-4 | phrases29.py:93 | matrix-sealed.json | 各模式 24 个请求重复两遍，响应逐字节一致 |
| INV-10 | build29.py:25 | verify.py all both | 两种固定 ZIP 均支持离线读取 |
| INV-11 | check29.py:95 | matrix-sealed.json, test_capability_v28.py | 原件与证据锚未改，组合按身份可重开 |
| INV-17 | build29.py:43 | check29.py | 排除 A2Z 和派生。四源只暴露出售组合的短语 |
| INV-19 | phrases29.py:93 | test_two_languages, observed-sealed.json | 参考保持候选，整行补查不产生签认 |
| INV-20 | build29.py:109 | test_offline_releases.py, verify.py | 分发清单与入口一致，运行不依赖日志和构建缓存 |
| S7A | phrases29.py:66 | test_evidence_precedes_hints, check29.py | 22 个原查询、22 个改写，另核同一请求内行为优先 |
| S7B | phrases29.py:24 | check29.py, unit-sealed.txt | 每模式 156 条短语正反例、13 条移动归属核验，历史 730 项无变化 |
| S7C | Local 01 workbench/kb_source_lines.py | audit-sealed.py, observed-sealed.json | 冻结九稿每版 51 页，同原行和同输入。碎片 17、含分组 18、含原行 27。误报由 1 降至 0 |

## Review

BMAD 7.3 Dev high 加独立 Code Review high。基线和证据见七阶段表。控制流、跨文件、契约、测试及后续查漏均按实测判定。独立交接的 11 项已核对整改结果，不把早期跑次当作封版证明。读取器保留有界的规则匹配，未知自然语言不可据此排除漏查。

## NOT VERIFIED

未新增盲测来源，未改正式默认选择，未做 H2、生产发布、人工采纳或签认。09B 与 10B 的部分规则仍缺直接依据，历史 7 项偏差保留。Local 01 为入口相关回归，全仓回归范围为 Local 04。

## Code Review

### 2026-12-29

High · change / sharded · 2a4986cd + 工作区 · 同级独立审查 · 6 个视角和一次查漏。

- [x] [Review][Patch] 资格失效误作规则作废 [phrases29.py:10]
- [x] [Review][Patch] 移动距离方向与修饰 [phrases29.py:27]
- [x] [Review][Patch] 反向宾语的被动语序 [author.psv:8]
- [x] [Review][Patch] 未强制发布锚 [build29.py:93 / check29.py:87]
- [x] [Review][Patch] 重复构建写同一目录 [build29.py:95–106]
- [x] [Review][Patch] 例外裁剪掩盖否决 [phrases29.py:86]
- [x] [Review][Patch] 端到端证据在差异外 [README.md:34]
- [x] [Review][Patch] 改写样本未双向核验 [check29.py:40]
- [x] [Review][Patch] 自动测试没有运行实际发布选择 [test_offline_releases.py:13]
- [x] [Review][Patch] 拆分押金绕过强路径否决 [build29.py:62]
- [x] [Review][Patch] 跨主体拼接 [phrases29.py:52]

冷却范围混合查询沿用范围未知。它和完整行为有不同证据强度，弱词组不覆盖范围判定。

复核证据见 review-handoff.json、red-handoff.txt、red-aspect.txt、pin-check.json、delivery-sealed.txt、unit-sealed.txt 与 observed-sealed.json。
