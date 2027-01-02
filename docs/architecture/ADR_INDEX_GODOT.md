# ADR 索引 — Godot 迁移（Accepted + Addenda）

本文件用于快速定位与 Godot + C# 模板相关的 ADR（以 `docs/adr/` 为唯一口径）。

## 已采纳（Accepted）
- ADR-0015: 性能预算与门禁（Godot） — `docs/adr/ADR-0015-performance-budgets-and-gates.md`
- ADR-0018: Godot 运行时与分发 — `docs/adr/ADR-0018-godot-runtime-and-distribution.md`
- ADR-0019: Godot 安全基线 — `docs/adr/ADR-0019-godot-security-baseline.md`
- ADR-0020: Contracts 落盘位置标准化 — `docs/adr/ADR-0020-contract-location-standardization.md`
- ADR-0021: C# 领域层架构 — `docs/adr/ADR-0021-csharp-domain-layer-architecture.md`
- ADR-0022: Godot Signal 与契约约定 — `docs/adr/ADR-0022-godot-signal-system-and-contracts.md`
- ADR-0023: Settings SSoT = ConfigFile（user://） — `docs/adr/ADR-0023-settings-ssot-configfile.md`
- ADR-0024: 模板谱系与命名口径（Template Lineage & Naming） — `docs/adr/ADR-0024-template-lineage-and-naming.md`
- ADR-0025: Godot 测试策略（xUnit + GdUnit4） — `docs/adr/ADR-0025-godot-test-strategy.md`
- ADR-0026: 事件发布失败策略（PublishAsync Failure Semantics） — `docs/adr/ADR-0026-event-publish-failure-strategy.md`
- ADR-0027: 所有权唯一写入口（Ownership Write Entry） — `docs/adr/ADR-0027-ownership-write-entry.md`
- ADR-0028: 事件用途分级（Gameplay vs UI vs Audit/Observability） — `docs/adr/ADR-0028-event-usage-tiering.md`
- ADR-0029: 错误处理口径（Exceptions vs Try*/Result vs Fail-Fast） — `docs/adr/ADR-0029-error-handling-policy.md`
- ADR-0030: Core 线程模型（Single-Thread Core + 明确跨线程边界） — `docs/adr/ADR-0030-core-threading-model.md`
- ADR-0031: Security Profile（host-safe 默认，strict 可选） — `docs/adr/ADR-0031-security-profile-host-safe-default.md`
- ADR-0032: Review Evidence Gate — `docs/adr/ADR-0032-review-evidence-gate.md`
- ADR-0033: Local 04 条目、生命周期、快照与只读查询契约 — `docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md`
- ADR-0034: Local 04 仓内布局与 `local-kb` 工具栈 — `docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md`
- ADR-0035: GDScript 工程模板打包与 Windows 验证 — `docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md`
- ADR-0036: 固定原件与确定性分发包 — `docs/adr/ADR-0036-local-kb-source-archives.md`
- ADR-0037 首次联调的结果模式与证据核验 — `docs/adr/ADR-0037-local-kb-consumer-baseline.md`
- ADR-0038 补档记录与只读分发范围 — `docs/adr/ADR-0038-local-kb-archive-recovery.md`
- ADR-0039 独立的 GDD 资料索引与隔离读取 — `docs/adr/ADR-0039-local-gdd-isolated-views.md`
- ADR-0040 分层能力目录与只读关系查询 — `docs/adr/ADR-0040-capability-views.md`
- ADR-0041 原文证据粒度与范围比较 — `docs/adr/ADR-0041-granularity-and-scope.md`
- ADR-0042 定义与实例的适用范围 — `docs/adr/ADR-0042-material-review.md`
- ADR-0043 作品身份、机制词和语境证据 — `docs/adr/ADR-0043-query-evidence.md`
- ADR-0044 有限的相邻行证据与参考强度 — `docs/adr/ADR-0044-bounded-evidence.md`
- ADR-0045 先固定定义，再单独验证反例 — `docs/adr/ADR-0045-definition-contrast.md`
- ADR-0046 本地 C# 最小工程的固定交付与复核 — `docs/adr/ADR-0046-managed-windows-template.md`
- ADR-0047 M00 默认发布核验与按语言交付的配套示例 — `docs/adr/ADR-0047-m00-publication-and-extensions.md`
- ADR-0048 八维机制候选与类型指南关联 — `docs/adr/ADR-0048-mechanic-candidates.md`
- ADR-0049 机制候选修订与历史重开 — `docs/adr/ADR-0049-mechanic-revision.md`

- ADR-0050 原子模块的接入契约与检索 — `docs/adr/ADR-0050-module-contract.md`

- ADR-0051 双语类型检索与机制候选包 v3 — `docs/adr/ADR-0051-guide-expansion.md`

- ADR-0052 八维机制深化与组合校验 — `docs/adr/ADR-0052-mechanics-depth.md`

- ADR-0053 独立的机制候选推导和同稿评测 — `docs/adr/ADR-0053-mechanic-inference.md`
- ADR-0054 机制变体与独立版本回放 — `docs/adr/ADR-0054-mechanic-adaptation.md`
- ADR-0055 机制组合的控制权与排序复核 — `docs/adr/ADR-0055-mechanic-pairing.md`
- ADR-0056 短文本行为检索与跨来源证据 — `docs/adr/ADR-0056-mechanic-semantic.md`
- ADR-0057 离线概念向量与确定性规则混合检索 — `docs/adr/ADR-0057-mechanic-hybrid.md`
- ADR-0058 机制候选分层复核 — `docs/adr/ADR-0058-mechanic-review.md`
- ADR-0059 整稿分段检索与候选重排 — `docs/adr/ADR-0059-mechanic-document.md`
- ADR-0060 整稿中的技术标识符与操作语境 — `docs/adr/ADR-0060-mechanic-precision.md`
- ADR-0061 以同句行为证据识别技术语境 — `docs/adr/ADR-0061-mechanic-context.md`
- ADR-0062 文档结构与跨句行为证据 — `docs/adr/ADR-0062-mechanic-chains.md`
- ADR-0063 整稿检索中的控制权与动作对象 — `docs/adr/ADR-0063-mechanic-roles.md`
- ADR-0064 整稿候选中的版本范围和单机证据 — `docs/adr/ADR-0064-mechanic-scope.md`
- ADR-0065 整稿候选的弱证据排除与控制关系 — `docs/adr/ADR-0065-mechanic-evidence.md`
- ADR-0066 双语 L2 目录修订与历史引用 — `docs/adr/ADR-0066-l2-revision.md`
- ADR-0067 双语 L2 的场景证据和整批发布 — `docs/adr/ADR-0067-l2-scoped-publication.md`
- ADR-0068 双语 L1 候选与关联证据 — `docs/adr/ADR-0068-bilingual-l1-support.md`
- ADR-0069 双语 L1 和 L3 正文读取 — `docs/adr/ADR-0069-bilingual-node-text.md`
- ADR-0070 固定 R5 双语检索规则与目录身份 — `docs/adr/ADR-0070-r5-retrieval.md`
- ADR-0071 按原文片段保留 R5 双语检索证据 — `docs/adr/ADR-0071-r5-fragment-evidence.md`

## 附录（Addenda）
- ADR-0005 Addendum: Godot+C# 质量门禁补充 — `docs/adr/addenda/ADR-0005-godot-quality-gates-addendum.md`
- ADR-0006 Addendum: Godot 数据存储补充 — `docs/adr/addenda/ADR-0006-godot-data-storage-addendum.md`

## Security Baseline Bundle

- Evaluate security decisions as a bundle: `ADR-0019` + `ADR-0031` + `ADR-0005`.
- Default posture is `host-safe`; `strict` is phase-based and explicit.
