# 机制推导 1.4.0

[索引清单](hybrid/manifest.json) · [原规则](semantic.md) · [组合格式](pairing.md) · [设计决定](../../docs/adr/ADR-0057-mechanic-hybrid.md) · [三组对照](../../assessments/mechanic-coverage/hybrid.md)

在仓库根使用 Python 3.11+，输入为 UTF-8 正文。推导使用标准库，在本地完成。没有常驻进程、模型下载或远程请求。原有 77 套机制、46 份指南和 13 个变体保持版本不变。

```powershell
python -B kb/tool/mechanic_infer.py infer kb/mechanics/examples/night-crossing.md
python -B kb/tool/mechanic_infer.py --edition 1.3.0 infer kb/mechanics/examples/night-crossing.md
python -B kb/tool/mechanic_infer.py list
python -B kb/tool/mechanic_infer.py check kb/mechanics/examples/platform-owner.json
```

## 人工复核 1.4.1

```powershell
python -B kb/tool/mechanic_infer.py review kb/mechanics/examples/night-crossing.md
python -B kb/tool/mechanic_infer.py review kb/mechanics/examples/night-crossing.md --expand
```

复核仅支持推导版本 1.4.0。默认只展示过滤后的规则结果，空结果时请先展开。示例“沿途有岗哨。你要避开他们。”在默认层没有主项，展开后可核实追避机制和潜行类型。传入其他推导版本会报错，原始 infer 命令保持不变。

- `presentation.view` 为 rules 或 expanded。折叠时不运行原型补充，不返回 hybrid，展开时读取 hybrid.added 识别新增项。两次运行须使用同一份正文和版本。
- `presentation.masked` 列出被屏蔽短语的原因和原文字符区间 [start, end)。例如装饰箭头与构建命令。原稿不变，偏移按解码后去除 BOM 的字符串计算。普通规则仍沿用旧版规范化位置。
- 过滤只覆盖限定短语。若正文中的按键或装饰本身就是玩法，请用 infer 对照原文。两层结果均需人工确认。详见 [设计决定](../../docs/adr/ADR-0058-mechanic-review.md) 和 [评测](../../assessments/mechanic-coverage/review.md)。

## 如何核实新增候选

比较示例的两次输出。前句提供观察者，后句说明玩家要避开他们。补充检索允许两句共同支持 pursuit。先看 `hybrid.original_loops` 和 `hybrid.original_guides`，这是本次输入原有的规则候选。新项只能排在已有项后面。候选已满或有原有未决约束时，`reason` 说明跳过原因。

- `hybrid.added` 按 items 或 guides 和短名列出本次补入。lexical 是基于原型词频权重的余弦分，semantic 是共享概念维度的余弦分。score 用于排序，不代表正确概率。单凭词面足够时，semantic 可以为零。
- `axes` 以机制短名和从零开始的词组序号指向 [词组原件](semantic/signals.json)。`spans` 采用原始正文字符的左闭右开区间，`evidence` 最多展示六段。历史规则的规范化偏移继续按原方式解读。
- `withheld` 列出因条件互斥而未补入的变体。读取 `references`、`guide_refs` 和 `conditions` 查看实际版本。补入主项会提示 confirm_mechanism，仍需人工确认玩家动作与结算责任。已登记组合继续使用原有控制权及阶段校验。

## 适用范围

把关键决策、动作对象和结果放在同段开头，有助于短稿召回。无关场景请分段。若答案只存在于远距离上下文、未收录的表达或复杂否定中，仍可能漏检。术语相似也可能带出相邻玩法。发生误判时可显式指定 1.3.0 复查。保留原稿、推导版本、清单摘要、读取器和实际引用。H2 继续关闭。
