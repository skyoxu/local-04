# 1.6.2 整稿检索中的版本与模式

[数据清单](scope/manifest.json) · [行为规则](scope/rules.json) · [ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md) · [评测和逐稿记录](../../assessments/mechanic-coverage/scope.md) · [1.6.1 说明](roles.md)

## 运行

仓库根目录，Python 3.11+，仅使用标准库。输入为至多 2,000,000 字节的 UTF-8 文本或 Markdown，允许 BOM。

```powershell
$reader = 'kb/tool/mechanic_scope.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.6.1 infer $gdd
python -B $reader list
python -B $reader check kb/mechanics/examples/platform-owner.json
```

`open` 接受输出里的固定引用。默认推导版本为 1.6.2，`infer` 等价于展开视图。旧版本委托原程序。此命令供本地候选复核。跨仓接口仍为 `local-kb`，不需要运行评测、访问网络或读取日志。

## 先看范围和缺口

1. 先读 `document.scope.current` 和 `gaps`。识别到现行网络或设备要求时，即使存在候选也不能据此绑定。`status` 为 partial 或 unresolved，`pairings` 为空，`suggestions` 的初始化、销毁和结算均清空，混合检索不增补。所有结果的 `h2_eligible` 均为 false。
2. `document.scope.view` 为 offline 时，单机分支及共用段落可用于解释候选。确认 `local` 中的原文依据，并处理 `confirm_offline_scope` 和 `resolve_constraints`。联机玩法仍需另行设计。仅有单机开发里程碑时，不据此拆分。whole 表示按整稿处理。
3. `requirements` 标明已有词表命中的位置与判定。current 表示现行要求，planned、deferred 和 reserved 分别表示规划章节、局部延期和技术预留，excluded 表示明确排除，optional 需要确认是否纳入本次范围。仅可选时追加 `confirm_optional_requirements`。同稿另有现行要求时仍保留缺口。未识别的表述须由设计者核实。
4. `masked` 记录本轮屏蔽范围，并纳入 `presentation.masked`。偏移以去掉 BOM 后的原文字符计数，从 0 起算，保留 CRLF，右界不含。判定基于标题层级、短语和邻近上下文。隐含的模式切换、同一行混写和非标准标题可能损失证据。文档可以把现行、远期和不同模式写成同级标题来减少歧义。

排除清单在同一句内可枚举多项。转折、另起一句或明确要求会终止排除范围。为防止移除远期限制后排序失真，已有三消候选且出现明确核心三消标题时，单凭“解谜”“计分”形成的弱证据会单列在 `document.incidental`，具体标题可作为排序依据。强操作证据和其他玩法仍按原规则竞争。

## 再核对行为证据

`document.roles.matches` 记录动作、对象、控制方和证据位置。下表为十条新增关系覆盖的六类场景。命中只参与既有排序，证据不保证进入前三。

| 主项 | 需要的依据 | 不足以认定的情形 |
|---|---|---|
| run_build | 升级时选择强化，或取得本局有效的能力 | 只有永久商店升级 |
| vehicle | 驾驶载具采集物资，或载具移动和玩家拾取对象相邻 | 船只仅作背景 |
| production | 挂机设施与产出，或离线时间与资源累积 | 仅自动战斗 |
| risk_bank | 返回保全和深入风险互斥，或撤离携带与死亡损失 | 只有返回菜单 |
| typing | 字符、正确键入和得分或推进 | 输入账号、密码或聊天 |
| waves | 答题给资源，资源用于塔防抵御 | 问答和塔防出现在不相关章节 |

证据窗口沿用 480 字符、5 行、同一段落的上限。带字母编号的相邻箭头分支只在可识别的纯文本玩法流程中合并。仅针对增益期限识别“非永久”表述，保留对动作否定的过滤。检索结果仍由人确认。H1 允许零引用，H2 暂缓。
