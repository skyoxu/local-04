# CAP-10 / E05 · 1.6.3 整稿检索精度

上游为 [PRD §2.3、UAC-05、UAC-18](../../local-04-knowledge-prd-v0.2.md) 与本轮授权。继承[上轮本地候选](mechanics-scope.md)，基线为 main 上的 [6df23baf](https://github.com/skyoxu/local-04/commit/6df23baf87273656829ff47bc29623afa6775b48) 叠加已核对的 23 份 1.6.2 成果。版本清单见本机 `logs/kb/precision163/baseline/files.json`。上轮程序锁为 `9c07f68b296dc2fc99f0cc22ef01f376a6351a56f6454d1992cfc8e17c21ef56`。

1. 消除弱线索误召回。验证播放配乐和节拍输入、局次和回合战斗、位面和载具、挂机题材和周期产出的边界。淘汰候选时同步检查固定引用、附属项、组合与生命周期操作。
2. 补充持续控制和结果证据。直接驾驶需要操作对象和操控行为，自动战斗和自主决策要有系统动作。画线占地、格子约束、回合先后、近战与种植循环从可见的局部动作中取证。证据不跨越不相干的章节、代码和否定。
3. 对明确的主操作被次要线索挤出前三的情形重新排序。复核 Paper Star、Wavelength Gems、历史五稿、技术误召回和模式限制。固定上一轮 36 份原稿及未定项，不将其再次称为盲测。另取未见来源，冻结程序和预标后按同稿对照，分别报告自然样本及机制分层样本。全量测试和七阶段复核决定本地交接。

保持 77 套机制目录、H1 零引用、H2 禁用、只读跨仓接口和固定版本。暂缓引入 Embedding、i18n 与原子模块扩充。本次不发布仓库。

## 七阶段复核

本次为本地增量候选。复核范围按项目 [AGENTS.md](../../AGENTS.md) 的 Local 七阶段指引，读取全局 review-delivery-workflow 的 Local BMAD 7.3 映射和 01–07 完整检查表。基线、授权和三项增量见上文。检查时全局 Method 和 Core Tools 均为 7.3.0，uv 为 0.13.14，项目根为 `C:\kaifa\local04`。复用现有工件，按本次增量直接实现和验证。本次未以原生 PM、PO、架构和 Amelia BUILD 流程重建历史工件或生成独立新票，不追写历史状态。

| 阶段 | 核查与结论 |
|---|---|
| 01 原始需求 | 对照用户确认的精度修订和 [§2.3](../../local-04-knowledge-prd-v0.2.md)。调用方得到候选、原文及需确认的缺口。未更改兄弟仓，保持 Embedding、原子模块、H2 和 i18n 暂缓。已知漏检明确，未设未经认可的准确率承诺。 |
| 02 产品需求 | 复用 [CAP-10 与 UAC-05、UAC-18](prd-local-04/prd-local-04.md)，更新仓库 PRD v0.2 的增量说明。H1 允许零引用，主机制仍由设计者确认。新增的是证据校验与排序，没有改变数据配额和可写权限。 |
| 03 规格 | 复查 [Initiative](initiative-local-04.md)、[E05](tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md) 和本页增量。E05-REQ-04、05、09、12 的角色、八维、只读与无 H1 锁定均保留。1.6.3 在候选命令加可选诊断段，旧命令、公开查询 Schema、共享样例不变。 |
| 04 架构 | 复用 [AD-5、7、10、11](arch-spine-local-04/arch-spine-local-04.md) 和 [ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md)，增加 [ADR-0065](../../docs/adr/ADR-0065-mechanic-evidence.md)。旧版本可直接调用，无迁移。作用域先于关系识别，重排后复建候选，固定版本重开。 |
| 05 Epic 与 Story | BMAD 原生 tickets.py status、trace 对现有 initiative 均返回 0。E05 有 14 项声明，三条历史 Story 均为 review，映射无缺项。该结果覆盖既有票据。本页三项新增行为以本页、专项测试、ADR 与实测回执追溯，未纳入三张旧票的完成声明。 |
| 06 实现与回归 | [规则读取](../../kb/tool/local_kb/evidence_source.py)、[过滤](../../kb/tool/local_kb/evidence_filter.py)、[精排](../../kb/tool/local_kb/evidence_reader.py)、[入口](../../kb/tool/mechanic_evidence.py)、[专项测试](../../kb/tool/tests/test_mechanic_evidence.py) 均按实际路径复核。初次 9 项中有 21 个子用例断言失败。补充交叉反例后最终 25 项专项和包含它们的 498 项全量回归均通过。独立审查后强化了 CLI 默认参数测试，在不改生产代码的情况下另跑了同一组 25 项。 |
| 07 联调与验收 | [逐稿回放](../../assessments/mechanic-coverage/evidence.md)和 8 个盲测协议测试通过。12 版旧命令在相同样例逐字节一致。管理校验 73 条，M00 扩展校验 10 文件，v4 数据包、23 策略与 34 组合校验通过。仅为本地命令和现有夹具验证。没有重跑兄弟仓业务联调或 Godot 场景，未取得人工盲标或创作者签认。 |

### 独立审查及整改

- 使用 BMAD 7.3 的 bmad-review，选择 edge-case-hunter 复查行为文档，补充了无合格主项、独立指南和直接驾驶的边界说明。代码按 bmad-code-review 单独渲染，使用 high、fixes=handoff。首次离线临时依赖解析失败，标准 uv run --no-cache 渲染成功。未升级项目。只读审查结束时清理了该次临时副本。
- 审查补丁以 NO_VCS 标识 11 个新增文件。按工具、数据和评测分组，审查入口控制流、跨文件引用、验证缺口、意图、项目规范、输入和并发、跨组接口并进行一次遗漏复查。审查中的历史归因受新增文件限制，提交关系另以本机 HEAD、上轮已验证文件和固定程序锁核对。原生票据只读复核和实际整改分开，未把本次高强度审查当作原生 BUILD 记录。
- 发现归并为八项可直接纠正的问题，均无须改变机制目录。第一组覆盖旧关系绕过控制方和背景过滤、否定词与跨段支持、重复局次或挂机词留下的候选，以及被通用屏蔽误截的画线和格子阻挡。第二组覆盖新稿评分版本与基线视图、直接驾驶和 CLI 参数测试、兼容用例固定与中断输出。已在独立整改中处理。修复前新增用例触发 21 个失败断言，整改后专项全绿。
- 三个独立视角复查原始触发条件。针对二次反馈，命令测试现已通过 main 解析实际参数。此前和本轮均已用子进程核对实际 CLI 与 12 个旧版本。回放加入计分依赖校验和展开视图断言，执行前后核验兼容文件并对照历史结果。历史执行器仍会重读该文件，适用于稳定的本地工作树，未验证执行中被外部进程改写又还原的情况。新回放先写同目录临时文件再以硬链接发布，输出目录须支持硬链接。
- 通过隔离故障注入验证两组计分器漂移、错误视图、兼容用例变更、中断写入和拒绝覆盖共 7 项。证据见 reviewed-guards。修订版用同样的稿件与预标复验。未要求改动 H1 或 H2 的约定。

### 缺陷与复验

- **已修复，变体冲突时残留引用。** 旧精排提前返回，保留了已决定排除的局次词命中。现在禁止在有冲突时升位，并清理无关误召回，同时保留 `resolve_constraints`。见 `test_resolution_question_survives_rejection`。
- **已修复，原文位置与大小写不一致。** 历史回放发现旧摘要折叠 Idle。拒绝依据按原文还原，偏移不匹配且不能唯一定位时放弃由该摘要产生的排除。见 `test_compact_prior_has_original_coordinates`。
- **已修复，控制者与行为范围混淆。** 1.5.0 外部样本 case298 明确手动移动，自动攻击曾误占第一。排除明确手控、协助战斗和不参战的描述后，恢复 `run_build` 首位。见 `test_manual_locomotion_does_not_create_an_auto_battler` 和 `test_assistance_is_not_primary_automation`。
- **已修复，指南随无效回合项一并消失。** GDI 的 f4d06886 有独立格斗招式证据。保留格斗指南、原文偏移及未定主项，仍拒绝不成立的回合战斗。GDI 有据子集计入同一稿件。见 `test_fighting_guide_is_independent_of_turn_order`。
- **遗留 P2，继承的网络范围识别。** 新稿中 HerbieGo 明确排除当前版本联网，五子棋只提未来扩展，两者均误报现行网络要求。`scope_evidence.partition` 的范围词与列表处理需复核，保留武将规则的现行联机正例。未据本轮盲测修改原判或标签。见[逐稿对照](../../assessments/mechanic-coverage/evidence.md)。
- **质量限制。** 上轮漏检恢复 8/9。新自然组 11/20 与新分层组 9/12 仍与旧版持平，指定机制首位从 5/12 下降到 4/12。按预标允许集合检查，所有历史组及新组均未丢失已有的首位或前三命中。两种口径必须区分。已知稿的改善不足以证明新稿泛化。

### 本机依据

`logs/kb/precision163` 中的 baseline 保存 1.6.2 原有 23 份候选身份。blind-first、review-two 和 review-three 保留首次与两次中间版本，review-three/triage.json 归并审查意见。red、red-guard、red-recovery、red-independent 与 focus-reviewed 对照修复前后，history163-reviewed、fresh163-reviewed、strata163-reviewed 为最终结果。repair-diff 记录中间复核到最终代码的逐稿变化。full-release 记录 498 项测试的原生结果，测试子进程沿用精简 PATH。cross-cases 记录 14 类输入两视图在四线程下重复 56 次与顺序结果一致。verified.json 保存交接范围和回执摘要。日志均不参与运行时读取。

`artifacts/kb/precision163` 中的 discovery 保存本机原稿和许可，pilot01、strata01 保存开发预标，human01、human-strata01 为未作答的独立复标包。
