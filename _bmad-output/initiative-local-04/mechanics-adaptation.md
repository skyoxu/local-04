# CAP-10 / E05 · 机制适配增量

用户确认前五步。依据 [PRD §2.3、R02-03](../../local-04-knowledge-prd-v0.2.md)、ADR-0052、ADR-0053 及 [百稿基线](../../assessments/mechanic-coverage/README.md)。c4465f74 已在 local-04/main 核对。保留原文、参考判断、历史程序与候选包。

1. 对六类主循环缺口新增七套通用骨架。区域规则与自主决策分离，核实传递关系和拒绝路径。
2. 核实七份拓扑差异。固定基础引用，用独立变体描述空间、交互、运动、镜头、依赖和冲突。取证不足不得自动选择。已有匹配骨架被漏检时修复检索。
3. 追溯十份辅助遗漏。优先复用现有能力、骨架和变体，新增独立状态行为需有适用范围和证据。
4. 基线及新版本同稿运行，分开报告主项、辅助、实选拓扑、冲突及退化。执行全量知识库回归并七阶段复审。无独立盲测、原子模块新增、i18n 或 H2 签认。

## 交付与复验

[机制入口](../../kb/mechanics/adaptation.md) 和 [ADR-0054](../../docs/adr/ADR-0054-mechanic-adaptation.md) 约束 1.1.0 候选。延用 [E05](tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md) 的八维、冲突、可复验及签认边界，不更改存量快照。此次新增 7 套循环与 6 套辅助候选。13 份变体独立核算。规则和记录已通过清单摘要绑定。

[100 份回放与逐稿差异](../../assessments/mechanic-coverage/adaptation.md) 记录命中、首位、辅助的组合情况和限制。首次测试在新增候选缺失处失败。补全后 13 项专项用例纳入知识库全量回归，共 331 项通过。维护校验 73 条、M00 v2 的 10 个文件、v4 候选校验以及 24 个兼容性探针均通过。

本机原始证据位于 `logs/kb/adaptation/`，含 red.txt、full.txt、second.json、repeat.json、admin.txt、m00.txt、v4.txt 与 example.txt。原文和标签存放在 assessments 中。回放可重新生成证据，运行时不读取日志。仅支持离线候选复核，未作独立盲测和正式签认。
