---
title: "Composite retrieval v2.8"
ticket: "6"
status: built
interactive: true
review: "high"
baseline_revision: "b0e1e497f5f602fb681d05e2561057e5604d56f9"
---

# Composite retrieval

## Verification & AC Proof

[复验命令和双模式身份](../../../../../kb/capabilities/v28/README.md) · [评分和七阶段证据](../../../../../kb/capabilities/v28/REVIEW.md)

实现路径相对 kb/capabilities/v28。命令按接入说明从根目录运行。证据目录为本机 logs/kb/capability-v2.8。v2.7 上的新增测试首先产生 24 个预期失败，v2.8 双包的 730 条历史对照无新增排序和判定偏差。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | combo28.py:73 | check28.py | 作品与显式术语保留独立入口，历史配对无新增差异 |
| E09-REQ-06 | combo28.py:32 | check28.py | 同对象跨行续述返回两行依据 |
| E09-REQ-07 | combo28.py:48 | check28.py | 跨对象、空行、否定和反向裁决保护通过 |
| E09-REQ-08 | extract28.py:61 | check28.py + matrix06.json | 反例指纹与父项一致，未定义反例返回 unknown |
| E09-REQ-09 | build28.py:28 | verify.py all both | 24 组受信任回执均可独立运行 |
| E09-REQ-10 | check28.py:172 | test_capability_v28.py + matrix06.json | 错版本、错模式、交换回执和缺过滤均拒绝 |
| E09-REQ-11 | build28.py:91 | verify.py all both | 两套独立快照与固定归档摘要一致 |
| OKR-1 | check28.py:40 | check28.py | 本票正反路径已有证据，不代算整个 PRD 覆盖率 |
| OKR-3 | check28.py:117 | test_capability_v28.py | 区分缺证、错版本和不匹配状态，未重评全局分档 |
| INV-1 | build28.py:49 | matrix06.json | 独立目录查询前后文件逐字节相同 |
| INV-2 | check28.py:171 | test_capability_v28.py | 未登记版本返回 version_missing |
| INV-4 | combo28.py:70 | matrix06.json | 各模式两次 24 项应答及快照一致 |
| INV-10 | build28.py:27 | verify.py all both | 固定 ZIP 离线查询和重开通过 |
| INV-11 | extract28.py:50 | test_capability_v28.py | 引文与支撑原件可重开，携带版本和许可 |
| INV-17 | build28.py:51 | check28.py | 四源只增加 resale 与三个明细，模式不回退 |
| INV-19 | combo28.py:90 | check28.py | 组合只作 related 候选，不采纳、不签认 |
| INV-20 | build28.py:90 | test_offline_releases.py | 独立分发目录可用，代码没有日志依赖 |
| S6A | combo28.py:73 | check28.py + nine06.json | 原句首位 11/11，碎片 2/11，原目标 15/16 |
| S6B | combo28.py:50 | check28.py + test_capability_v28.py | 每模式 96 个新增探针及 50 个旧对照通过 |

## Review

BMAD Dev high。使用会话同级独立审查者分查控制流、跨文件影响、测试缺口和契约，完成一次最终查漏。修订后复验窗口动作误召。未拒绝已证实问题。候选通过本地验证，保留原有 7 项历史偏差，组合不能当作等价证明。没有自动提交。

## NOT VERIFIED

未切换 Local 01 默认入口，未在其运行中做新签认，未采集新来源盲测。09B 逐节点撤销与 10B 先到及下游优先策略仍缺直接来源。
