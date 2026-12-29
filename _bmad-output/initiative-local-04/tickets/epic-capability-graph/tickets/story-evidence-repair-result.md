---
title: "Evidence repair"
ticket: 8
status: built
interactive: true
review: "high"
baseline_revision: "1254e6728a181add563025477d85d310e8178499"
---

# Evidence repair v2.10

## Verification & AC Proof

[用法与回退](../../../../../kb/capabilities/v210/README.md) · [七阶段审核与逐稿对照](../../../../../kb/capabilities/v210/REVIEW.md)

实现位置相对 kb/capabilities/v210，证据相对本机 logs/kb/capability-v2.10。下表“矩阵”和“九稿”分别指 matrix-kbc-641c66550ecc35355fd8c9db.json 与 nine-kbc-641c66550ecc35355fd8c9db.json。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | events210.py:121 | test_limits, test_work_prefix | 作品名、限定来源、不同层与档位没有越权补入退款行为，作品前缀下否定继续生效 |
| E09-REQ-06 | events210.py:57 | test_review_paths, check210.py | 重复同一发射动作返回两行，原词证含主体、动作、等待和时长。冷却标题未覆盖明确证据 |
| E09-REQ-07 | events210.py:76 | test_event_boundaries, test_single_reserve, test_review_paths | 跨人恢复不命中，单独消耗仍有弱参考。否定与明确重力分句分别核验 |
| E09-REQ-08 | build210.py:50 | check210.py, models210.py | 创作包两项各追加两条构造对照，逐字段比对。未提供对照返回 unknown |
| E09-REQ-09 | build210.py:23 | rebuild-final.txt | 固定父回执、归档与原件，重建两包摘要一致 |
| E09-REQ-10 | check210.py:52 | delivery-final.txt, 矩阵 | 交换模式、替换回执、过滤值及快照分别拒绝 |
| E09-REQ-11 | build210.py:107 | release-final.txt, 九稿 | 28 个模式版本验包。正式默认 v2.9 与 v2.10 显式候选按包分列 |
| INV-1 | check210.py:92 | formal29/verified.json, 矩阵 | 九稿只读，查询目录输入字节不变 |
| INV-2 | build210.py:98 | 矩阵 | 错版本返回 version_missing，整源排除的 ID 返回 id_missing |
| INV-4 | events210.py:121 | matrix210-full.py | 每模式 24 请求各两次，输出字节及快照相同 |
| INV-10 | build210.py:68 | verify.py all both | 双模式均在本机临时目录重开 |
| INV-11 | check210.py:52 | sources.json, delivery-final.txt | 原件、父项、许可和节点与 v2.9 相同，构造内容独立标明来源 |
| INV-17 | build210.py:68 | check210.py | 评测包对照除快照外不变。两项创作定义在评测不可见 |
| INV-19 | events210.py:37 | test_event_boundaries | 强行为仍是候选，向心吸引本身是弱参考。无自动采纳 |
| INV-20 | build210.py:107 | test_offline_releases, release-final.txt | 启动目录和包验证不依赖日志与开发缓存 |
| OKR-1 | check210.py:38 | delivery-final.txt | 两个模式各修正原有七项，其他 716 条历史响应不变 |
| OKR-3 | check210.py:92 | 正式九稿、候选九稿、矩阵 | 27/27 个目标有候选，25/27 有直接依据，另两项有部分依据 |
| S8A | check210.py:16 | probe-final.txt, unit-confirmed.txt | 复查四个漏查、一个过强、一次未接续和一个误报，并保留跨人和主体变换等反例 |
| S8B | models210.py:38 | check210.py | 选择撤销保留其他支撑，汇流按到达、行列和下游顺序验证，24 种输入排列一致，拒绝环路 |
| S8C | check210.py:92 | formal29.py, compare210.py | 51 页同快照封版对象一致。1,718 个输入和 27 次标准词查询在两版离线读取结果一致 |

## Review

BMAD 7.3 Dev high 单 Story 直接实施。控制流、跨文件、测试和契约四个角度按可用并行槽分组，另有一次独立查漏。后续独立代码审核与整改分开。首次红灯见 red29.txt。迭代版失败和交接见 red-*.txt、review-handoff.json。最终范围和结果以 REVIEW.md、unit-confirmed.txt 和 final-verified.json 为准。

## NOT VERIFIED

未对正式工作台切换 v2.10，未新增来源或独立新稿，未执行并发压力测试。09B 和 10B 的构造策略仍缺完整原件。未解锁 H2 或引入 i18n，未迁移、签认或推送候选。全仓回归限 Local 04，Local 01 是相关入口测试。

## Code Review

### 2026-12-29

BMAD high，fixes=handoff。审查基线 1254e672，功能、跨文件、验证、意图、规范、信任边界和一次交叉查漏。按根因合并下列整改。

- [x] [Review][Patch] 跨人恢复按相邻证据判断，覆盖标题、同句、状语、编号和甲乙
- [x] [Review][Patch] 同主体与重复动作、宾语及冷却标题覆盖
- [x] [Review][Patch] 否定限定词与其他主体分句
- [x] [Review][Patch] 显式重力与向心吸力强度
- [x] [Review][Patch] 作品意图保留约束并过滤错误证据
- [x] [Review][Patch] 一次读取验包与父回执固定
- [x] [Review][Patch] 原词证、双语对照字段与模式验证
- [x] [Review][Patch] 按最终锚复跑九稿并补齐验收文档
