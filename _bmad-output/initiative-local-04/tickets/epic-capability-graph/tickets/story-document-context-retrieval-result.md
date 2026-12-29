---
title: "Document context retrieval"
ticket: 11
status: built
interactive: true
review: "high"
baseline_revision: "8409b2ced5140af94bf1a63339e640bf8959030e"
---

# 文档结构与局部证据 v2.13

[运行与回退](../../../../../kb/capabilities/v213/README.md) · [首次开盲与复跑](../../../../../kb/capabilities/v213/REVIEW.md) · [后续同语种对照](../../../../../kb/capabilities/v213/LANGUAGE.md)

## Verification & AC Proof

实现位置相对 `kb/capabilities/v213/`，本机回执相对 `logs/kb/capability-v2.13/`。命令与退出码见同名 txt 首行。开盲版 K、补修后 L 和配对试验分别记录，L 为当前技术候选。L 创作包 `kbc-8d96d5df29e06d36836d8d4b`，整源排除包 `kbc-450362152f3fd6869319eeb0`。本机 `ledger.json` 收录 176 份证据的摘要，清单 SHA-256 为 `377e74b3e2fb242f6d724236edd2787b88b98dc55f792e7e6bd6083f927d4c55`。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | build213.py:27、check213.py:11 | post/paired、test_ambiguous_scope_under_heading | 两模式 344 和 386 条回放无变化，各 156 个短查询无变化，限定来源和仅有歧义别名的反例通过 |
| E09-REQ-06 | context213.py:28、38、69 | test_local、post/extra | 同主体续述能返回第 1、2 行依据，96 字符通过，97 不新增，错指代不补证 |
| E09-REQ-07 | structure213.py:20、34、63、68、89 | test_scope、test_resume、test_no_borrowing | 界面、说明、验收、分栏、引用、条件与主体切换反例通过，后续有效句恢复。开放原句仍有误判 |
| E09-REQ-08 | context213.py:101、110、check213.py:11 | test_reviewed_requires_full_statement、post/paired | 零效果、局部不足和未决项不借邻近效果提升强度。实验候选未接入规则 |
| E09-REQ-09 | build213.py:21、71、80 | post/build、post/verify | 同模式 v2.12 锚复建，全部 34 个登记包实开，模型与向量均未入包 |
| E09-REQ-10 | check213.py:39、63 | post/matrix、post/trust、post/extra | 错快照、错模式、缺失过滤摘要、错误视图、回执与归档拒绝。6 次公开命令替换测试均失败关闭 |
| E09-REQ-11 | check213.py:63、REVIEW.md、LANGUAGE.md | history、post/scored、post/hybrid、same-language-recheck | 四组各 24 份。新组内容 68.8、旧口径检索 40.4，事后同语种标题对照两组前十各 8/14。未证明泛化提升 |
| INV-1 | build213.py:27 | post/nine | 仅白名单 01–06、08–10 只读回放，未改项目或生产默认 |
| INV-2 | build213.py:21 | post/matrix、post/paired | 版本缺失、ID 缺失和固定引用按原约定返回，未替换基线 |
| INV-4 | build213.py:27 | post/parity、post/suite0、post/suite2 | 复跑核对公开读者投影、范围和分页，固定快照重放测试通过 |
| INV-10 | build213.py:71 | post/verify | 历史 32 包及新 2 包通过 |
| INV-11 | check213.py:11 | post/paired | 内容、节点、边和来源与同模式 v2.12 一致，反例仅换快照绑定 |
| INV-17 | build213.py:21、check213.py:11 | post/matrix、post/trust | 整源排除独立复建，跨模式和错过滤锚拒绝 |
| INV-19 | context213.py:110 | test_local、post/paired | 原句候选保留证据边界，无自动等价、写稿或作者签认 |
| INV-20 | build213.py:27 | post/verify、test_no_log_paths_in_release_or_build_tools | 发行包与构建读取不依赖评测日志。实验脚本及原稿缓存只为本地复验服务 |
| OKR-1 | check213.py:63 | post/all、history、ledger-complete | 60、74、540 三组共 674 项逐一通过，无跳过。历史 19 项命令与既有报告对齐 |
| OKR-3 | REVIEW.md、LANGUAGE.md | post/scored、same-language-recheck | 自然强组、标准词与候选分列。负控不作正例，部分支持与未定位未混入有直接依据的排名分母 |
| S11A | structure213.py:34、68、89 | test_scope、test_resume、test_event_scope_in_layout | 双语结构与恢复正反例通过，全文中少了 122 项强候选，未将其全部计作误报修复 |
| S11B | context213.py:38、69、101 | test_continuation_limits、test_no_borrowing、post/extra | 同主体、前后否定、第三行对象和混合数值专项已通过 |
| S11C | build213.py:80、check213.py:63 | post/build、post/nine、post/paired、post/all | 9 稿 1,718 个请求与 27 个标准词的离线消费投影无差异。K 至 L 四组逐行强候选与分数一致 |
| S11D | REVIEW.md、LANGUAGE.md | blindcheck、hybridK、post/hybrid、same-language-run、same-language-recheck | 新组中英各 12 份。旧混合负控出候选 18/24。同语种纯向量两组均有 24/24 负控收到候选，正文过滤后各 18/24，不宜自动采信 |

## Review

2026-12-29。七阶段按 Local BMAD 7.3 的交付范围审核。

1. 目标和边界沿用原 PRD 与本轮增量。固定稿高分不构成新稿验收，正式参考入口继续 v2.10。
2. 需求与规格在 E09 和本票核对。H1 可零引用，H2 保持关闭。后加同语种要求由独立试验完成，历史数据保留。
3. 规格对照固定引用、真实原文、来源排除、弱参考与可复查条件。结构识别只覆盖受限 Markdown 与相邻续述。
4. 架构核对同模式锚、公开读取契约与证据边界。未换知识源、默认包或引入线上模型。
5. 复核第 11 票的依赖、7 项需求、8 项不变量、2 项目标与 4 个验证场景，证据在上表。
6. 高强度实施内审和独立代码审核，整改与回执见下节。
7. 核对双包、离线消费投影、重复执行、实际执行数量和技术结论。该结果支持离线候选，未签认、未发布、未更新默认值。

## Code Review

### 2026-12-29

开发阶段 high 审查由独立视角与末轮补查覆盖。另以 BMAD 独立代码审核 high、handoff 核对控制流、跨文件、验证、意图和边界。复核后由实施方修改，合并重复意见，保留 `review-findings.json` 的原始 24 条记录。

| 组 | 处置与证据 |
|---|---|
| A | 歧义剩余别名及来源过滤，补充独立行为和范围校验，见 test_ambiguous_scope_under_heading |
| B | 标题、列表末尾分隔线、闭引号外有效正文，见 test_scope 和 test_resume |
| C | 分栏、空尾格、转义竖线和缩进，见 test_event_scope_in_layout 和 post/suite0 |
| D | 零费用与独立正效果按局部数值分别处理，见 repair-patchedauthor 与 post/suite0 |
| E | 相邻前件、指代、后置对象和否定，见 test_no_borrowing 与 test_continuation_limits |
| F | 补齐本地复验依赖、同模式回退、评测和结果链接 |
| G | 长度、错指代和真实核验命令，见 post/extra |
| S | 未模拟外部进程在两次构建之间同时更改源、回执和登记值。当前核对仅支持固定输入，见下节 |

保留 `red.txt`、`redE.txt`、`preL.txt`、`repair-oldauthor.txt` 的失败证据。开发中的中止试跑不计成功。K 版未完成的全量任务不用于 L 版验收。仅以 `post/` 下三个完整分组及验包为本次终版证据。配对脚本初次读取离线包缺少函数，后改为直接读取。首次复跑比较整数键和 JSON 字符串键失败，独立复验脚本重建逐条一致。核验清单脚本早期不识别归档尾行及带说明的测试名，改为逐项匹配唯一成功输出，未改测试和回执。

## 阶段七复核记录

独立边界审核指出原稿与译稿混读风险。已在同语种报告中单列原稿查现有可用字段的前十成绩与过滤后负控。原生中文 1/7、负控 6/12。原生英文 5/7、负控 12/12。两种语言的配对结果另表统计。对照快照中直接支持边和逐例排名复算通过。原始意见与复核见本机 `stage7.md`。

## NOT VERIFIED

无并行外部改写构建输入的保证。九稿复验限既有只读消费投影，不含工作台重启、在线业务验收或作者签认。配对译稿与实验译名尚无独立语言审核，未翻译整稿。没有新增原始来源、正式译名、Embedding 运行时、原子模块或 i18n。新组未做全量逐句人工标注，不主张全文精确率或生产泛化提升。
