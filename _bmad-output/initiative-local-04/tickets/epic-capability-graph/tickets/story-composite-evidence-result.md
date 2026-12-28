---
title: "Composite evidence v2.8"
ticket: "5"
status: built
interactive: true
review: "high"
baseline_revision: "b0e1e497f5f602fb681d05e2561057e5604d56f9"
---

# Composite evidence

## Verification & AC Proof

[复验命令和双模式身份](../../../../../kb/capabilities/v28/README.md) · [评分和七阶段证据](../../../../../kb/capabilities/v28/REVIEW.md)

实现路径相对 kb/capabilities/v28。命令按接入说明从根目录运行。证据目录为本机 logs/kb/capability-v2.8。v2.7 上的新增测试首先产生 24 个预期失败，v2.8 双包的 730 条历史对照无新增排序和判定偏差。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | extract28.py:42 | check28.py | 组合定义与原子明细可分别重开 |
| E09-REQ-02 | extract28.py:27 | check28.py | 保留来源作用域，历史案例与局部证据分别核对 |
| E09-REQ-03 | links28.py:18 | check28.py | 坏摘要、未知端点、非法类型与自环均拒绝 |
| E09-REQ-08 | extract28.py:61 | check28.py + matrix06.json | 反例指纹与父项一致，未定义反例返回 unknown |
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
| S5A | extract28.py:46 | test_capability_v28.py | 11 个 L2、31 个 L3，按来源固定证据 |
| S5B | extract28.py:55 | check28.py | 09B 与 10B 有边界，四源无 A2Z 组合 |

## Review

BMAD Dev high。使用会话同级独立审查者分查控制流、跨文件影响、测试缺口和契约，完成一次最终查漏。修订后复验窗口动作误召。未拒绝已证实问题。候选通过本地验证，保留原有 7 项历史偏差，组合不能当作等价证明。没有自动提交。

## NOT VERIFIED

未切换 Local 01 默认入口，未在其运行中做新签认，未采集新来源盲测。09B 逐节点撤销与 10B 先到及下游优先策略仍缺直接来源。
