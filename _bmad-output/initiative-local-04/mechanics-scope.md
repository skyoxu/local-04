# CAP-10 / E05 · 1.6.2 模式边界、机制证据与分层盲测

承接[1.6.1](mechanics-roles.md)。以 main 上的 [6df23baf](https://github.com/skyoxu/local-04/commit/6df23baf87273656829ff47bc29623afa6775b48) 为基线。上游为 [PRD §2.3、UAC-05、18](../../local-04-knowledge-prd-v0.2.md) 及本轮授权。沿用只读契约，H1 允许零引用，H2 保持关闭。不增加原子模块、Embedding 或 i18n。

1. 区分当前玩法、规划、可选和单机分支。Paper Star 固定验收为两种视图均恢复 projectile 首位，同时保留联机缺口。未确认的候选无配对和生命周期操作。仅提到里程碑、没有独立本地玩法的项目仍按原约束处理。
2. 在已冻结目录内用可核验的近邻动作、对象和结果识别局内构筑、驾驶采集、挂机产出、风险撤离、字符输入、答题塔防。覆盖中英文正反例和前版漏检。防止把背景、旁观、否定或不同模式拼成玩法。
3. 重放历史全套与五稿，另取 24 份新来源整稿（中文、英文各 12 份）。独立报告机制定向抽样，不混入自然样本分母。冻结检索和评分后预标、封存，再对同稿运行两个版本。保留未定项、退化和人工复标边界。全量回归及七阶段审核决定候选交付。

## 七阶段审核与复查

范围为本页基线后的本地 1.6.2，最终[程序锁](../../assessments/mechanic-coverage/scope-reader.json)为 `9c07f68b296dc2fc99f0cc22ef01f376a6351a56f6454d1992cfc8e17c21ef56`。以本次明确授权和本地实际实现为准。见[逐稿评测](../../assessments/mechanic-coverage/scope.md)、[运行说明](../../kb/mechanics/scope.md)。

| 阶段 | 对账与结论 |
|---|---|
| 1 原始需求 | 核验 1.6.1 的 22 份文件后先提交，远端 main 与提交 6df23baf 相同。按 [PRD §2.3](../../local-04-knowledge-prd-v0.2.md) 和用户确认的三批执行，Paper Star 两种视图恢复射击首位，联机约束保留。未跨仓写入。 |
| 2 BMAD PRD | 核对 [CAP-10、UAC-05、UAC-18](prd-local-04/prd-local-04.md)。H1 允许零引用，H2 继续暂缓。没有引入 Embedding、原子模块或 i18n。候选和设计确认边界保持。 |
| 3 SPEC 和故事 | [initiative](initiative-local-04.md)、[E05](tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md) 和本页增量相符。十条关系只指向已有主项。既有 JSON Schema、共享样例、77 套机制、13 个变体和 46 份指南未改。 |
| 4 架构 | 按 [AD-10、AD-11、AD-15](arch-spine-local-04/arch-spine-local-04.md) 和 [ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md) 核验。旧命令及固定清单保持，11 个旧版经新命令转发的样例结果逐字节一致。正式接口仍为 local-kb。新增命令仅依赖本仓数据和 Python 标准库。 |
| 5 实施计划 | 三批均可追溯到专项用例、固定回归和未见稿。自然 24 稿与另 12 份机制分层材料无项目、所有者或正文重复。两批预标均于首次预测前封存。修订后按相同标签复测，记录与首次揭晓分开。 |
| 6 实现 | 14 项专项包含在 473 项全量测试内。另 8 项盲测协议通过。验证 24 个控制探针和 23 个策略的 34 种组合，保留主机确认和 H2 关闭。另核对 6 个非法规则包变体、4 个无效输入及 12 个模式与约束情形。两项回退见下，已复查。 |
| 7 结果 | 支持本地候选交接。22 份旧结果重跑逐字节对齐。固定 1.6.1 主项前三 9/23 提至 18/23，未见自然组 15/22、分层组 10/12，与旧版相同。没有未见稿整体增益证据。未执行独立双人复标、真实 H2 或跨仓业务验收。 |

### 发现与复查

1. **P2 已修复，阶段 4、6、7。** A2Z 的 `dd2701b6` 在排除项中隔着几项枚举提及联机。首次版本将原本可复核的取物机制标为部分支持。旧有候选命中率无法反映该回退。按排除标题、同句枚举和转折边界重新判定后，两种视图均无联机缺口。当前联机和设备要求、不同句和显式转折仍有效。
2. **P2 已修复，阶段 6、7。** Wavelength Gems 在未来规划里写 VR，解除错误限制后，通用解谜和计分词把已有的三消首选挤到第三位。保留明确核心三消标题的优先级后，两种视图均恢复 cascade 首位，无 VR 缺口。Paper Star 及实际在线校园项目仍保留网络限制。
3. **检索质量限制。** 自然组 CHROMONIA 的排除范围判断正确，新增候选没有表达画线圈地，误召回的原因是旧版局次、敌人及播放配乐证据过弱。此项不计为命中。分层组两份漏检分别是直接驾驶与自动战斗。未以首次盲测反馈调节这三份原稿的排序。所有候选须复核，不能从命中率推断自动选型能力。

### 本机复查依据

- `logs/kb/scope162` 的 red-scope、red-evidence、red-list 与 focus-candidate 保存前后对照。full-release、blind-release、admin-release、m00-release、v4-release 为最终检查。管理校验 73 条，M00 校验 10 份文件，v4 候选包检查通过。全量回归子进程使用缩短的 PATH。
- 同目录的 before-N、before-S 记录原文行号及预测前的封存摘要。blind-first 内保存首次程序和文件摘要。history162、fresh162、strata162 是首次结果，对应的 -release 文件为修订版。两批新稿逐稿结果在去掉程序摘要后完全相同。repair-diff 仅列出两个历史项目在两个视图的变化。paper、adversarial、contract-release、cli-release、entrypoints-release、online-recheck 记录命令和边界核验。verified.json 记录最终文件身份及证据摘要。
- `artifacts/kb/scope162` 内 discovery 保存原文及许可，scope-source 和 strata-source 为入选全文，pilot01 和 strata01 保存模型预标，human01 与 human-strata01 均为空白复标包。仓库只增加公开来源元数据，不分发原稿。
