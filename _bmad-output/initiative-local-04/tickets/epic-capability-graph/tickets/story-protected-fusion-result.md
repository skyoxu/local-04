---
title: "Protected fusion"
ticket: 14
status: built
interactive: false
review: "high"
baseline_revision: "c9fdbbb9155f3f2c147ca0e34dad0b8d03717c86"
---

# v2.17 语义首位保护与双路候选检验

[工单 9.14](story-protected-fusion.md) · [实测报告](../../../../../kb/capabilities/v217/REVIEW.md) · [命令](../../../../../kb/capabilities/v217/README.md)

仅新增维护端实验，依赖同一工作树的 v2.15 与 v2.16 内容。保留既有 9.13、正式包、查询默认配置和外部接口。与原混合相比，固定乙前 30 从 8/12 恢复到 10/12，新增一个原始负控命中。新稿前三从 6/13 到 7/13，前十 9/13，前 30 仍为 10/13。维持并行验证。

Ruling: 选择保护向量首位，前十保留语义前五与词法前三，前 30 保留语义前 25 与词法前五。按用户批准的方向，在检索前锁定，便于拆分首位与名额的贡献。可能保留原有误判，挤压仅一条路靠后出现的正确目标。

## Verification & AC Proof

以下测试回执位于 `logs/kb/capability-v2.17/verified/`，前一轮证据和抽样记录在上一级目录。相对实现位于 `kb/capabilities/v217/`。

| ID | 实现 | 已执行 | 结果 |
|---|---|---|---|
| E09-REQ-01 | protected217.py:33 | test_protected_fusion.py:12–83 | 四组并列，随机与边界次序一致，排序仅看名次 |
| E09-REQ-03 | protected217.py:63、score217.py:31 | audit、四个 cli 成功回执 | 核对 576 个列表的键、语种、顺序及绑定，按定义或一跳核算 |
| E09-REQ-09 | measure217.py:76 | verify、cli-author、cli-evaluation | 36 个包实开。515 个创作定义评分，491 个隔离定义另验 |
| E09-REQ-10 | measure217.py:48、trial217.py:51 | negative-green、negative-batches、三组异常 CLI | 缺项、错误、错版、进程失败、跨环境均被拒绝 |
| E09-REQ-11 | score217.py:70、120 | measure-run、score、audit | 分三批、两种语言报告四组的直接、部分、未定位、负控与资源使用 |
| INV-1 | protected217.py:63 | cli-author-zh、cli-evaluation-en | 只读查询无目标项目写入参数 |
| INV-2 | protected217.py:63 | verify、audit | 固定目录 ID 与引用版本一致 |
| INV-4 | protected217.py:17 | audit | 修订前后各 576 条名次逐项相同 |
| INV-10 | measure217.py:76 | missing-model、measure-run | 本机 E5 可用，缺失时失败 |
| INV-11 | measure217.py:48 | 上级 isolation、duplicate-check.json | 固定位置与正文摘要，核查 3502 份历史正文及同批原稿 |
| INV-17 | protected217.py:63 | 四组 cli、bad-mode、wrong-language | 仅查询选定视图及语种，无跨包回退 |
| INV-19 | protected217.py:71 | 四组 cli | 返回候选、依据和名次，无采纳或签认 |
| INV-20 | protected217.py:8 | verify | 原有分发内容与读取器未改动，无新增日志依赖 |
| OKR-1 | test_protected_fusion.py:12 | all、audit | 707 个用例成功，结果独立复算 |
| OKR-3 | score217.py:31 | negative-green、negative-batches | 正常工作进程可核验，异常无法出具有效计分 |
| S14A | protected217.py:43 | test_anchor_even_when_weaker_votes_agree | 首位保护和原混合分离 |
| S14B | protected217.py:17、33 | test_random_rankings_against_independent_truncation | 320 组随机输入全顺序与独立截断一致 |
| S14C | measure217.py:48、score217.py:81 | audit、comparison.csv | 72 份原稿共 144 条查询和对照，旧稿重现，新稿独立计分 |
| S14D | test_protected_fusion.py:85 | all、verify、negative-green、negative-batches | 707 项通过，36 个包通过，异常分支符合预期 |

## Review

BMAD 7.3 bmad-agent-po REPLAN 和 bmad-agent-dev BUILD，review=high，直接实施，commit=none。四个独立上下文按控制流、跨文件、测试缺口、契约和规范审查，随后用新上下文复审。采用当前会话同级审查者。未改变上游要求。

- 新模块出现前 7 项测试均失败。初测随机断言误把前 30 中间顺序当成二次选出前十后的顺序。修正独立测试的期望构造，未放松对完整顺序的要求。再跑 7 项和 704 项全套均通过。
- 复现了错误索引、布尔峰值、缺失准备与负控时间、负耗时可被错误接受的问题。增加双向索引匹配、逐项时间校验、代码与环境一致性检查及退出回执，固定旧稿向量候选与分值，补总数和未定位数。Windows 最终结果独占发布，写入中断保留待查临时文件。
- 记录修订前失败的反例及 3 项新增测试，修订后 10 项专项通过。复查未发现新增实质问题。复审时仍进行的审计、实测文档、全套测试和验包由主会话在结束前逐项复核。
- 770 号部分支持目标无一跳可达项，保留分母。单人抽样设盲，正文类型混合，实测耗时受同机其他测试影响。未用本次结果更新排序参数。

## NOT VERIFIED

整稿提取、其他硬件、线上时延、跨仓工作台、生产切换、H2、界面语言和 Godot 游戏运行时不在本轮范围。未提交或推送，不代用户接受。
