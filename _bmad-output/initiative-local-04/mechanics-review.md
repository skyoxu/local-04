# CAP-10 / E05 · 候选复核 1.4.1

承接 [混合检索](mechanics-hybrid.md) 和 ADR-0057。只改 Local 04。保持 H2 关闭、H1 零引用和历史固定版本，不扩充原子模块，不引入 i18n。

1. 先固定 [留出协议](../../assessments/mechanic-coverage/review-protocol.json)。输入限定为原有本机归档。OGM 只用 description，按独立 genres 和文件标识映射至候选，沿用 transfer.json 类型别名。GLB 只用旧测试明确排除的 21 个单项 README 去标题正文，按独立任务说明预先映射。都是代理标签，无对应映射的维度不计分。检查历史正文与索引原型重复、批内重复。开发期间只查看元数据与独立标签，读取器及评分脚本冻结后才揭晓结果。既有五源曾用于库建设，不能推定来源完全独立。
2. 先写正反例，处理装饰性说明、按键名与构建语境。新增 review，复核默认只展示过滤后的规则层，展开后补充证据。infer 维持 1.4.0。不得因新增建议绕过原有未决条件。复验中文、英文、位置、组合和历史兼容。
3. 同一正文比较原混合、默认复核与展开复核的首位、前三和返回量。复跑旧来源、控制探针和全量测试。首次留出结果保留，揭晓后不能调参重报为盲测。只交付本地候选复核，不签认业务验收。

## 交付记录

核对了用户范围、主 PRD §2.3 与 BMAD CAP-10、initiative 与 E05、架构和 [ADR-0058](../../docs/adr/ADR-0058-mechanic-review.md)、本计划、实现与[复验证据](../../assessments/mechanic-coverage/review.md)。交付范围为本地 CLI 候选复核。未改兄弟仓和正式目录，未发布远端或业务签认。

- logs/kb/review15 下的 red.txt 记录入口尚未实现时的失败。focus.txt 在菜单导航误认移动时失败，修正后的 focus2.txt 为 5 项通过。示例命令在哈希种子 7、617 下逐字节一致。
- full.txt 中 19 处 Windows 包装脚本失败。原进程 PATH 长达 32073 字符，cmd 无法解析 python。只在测试进程设置精简 PATH，包括当前 Python 3.12 目录、System32、Windows、Windows PowerShell 和 Git cmd，启动脚本恢复工作。相同测试选择器重跑 full-final.txt 共 370 项通过。没有修改系统环境。v4.txt、m00.txt、admin.txt 均通过。
- 结果与来源限制见报告。原有五源已入库，未完成全新来源的独立整稿验收。新增代码、文档和首轮 1.4.0 改动留在工作区。
