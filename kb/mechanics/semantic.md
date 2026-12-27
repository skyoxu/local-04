# 整稿推导 1.3.0

[候选清单](semantic/manifest.json) · [组合复核](pairing.md) · [ADR-0056](../../docs/adr/ADR-0056-mechanic-semantic.md) · [分组评测](../../assessments/mechanic-coverage/semantic.md)

从仓库根目录，用 Python 3.11+ 运行。当前默认 [1.4.0](hybrid.md)。复验 1.3.0 时指定版本。继续使用 77 套机制、46 份指南和 13 份条件变体。每套机制至少有一组中文、一组英文检索条件。规则为 Local 04 自编，版本清单固定原件。沿用原条目来源、角色和许可。无需网络或评测语料。

```powershell
python -B kb/tool/mechanic_infer.py --edition 1.3.0 list
python -B kb/tool/mechanic_infer.py --edition 1.3.0 infer C:\design\brief.md
python -B kb/tool/mechanic_infer.py --edition 1.2.0 infer C:\design\brief.md
python -B kb/tool/mechanic_infer.py --edition 1.3.0 check kb/mechanics/examples/platform-owner.json
```

## 判断一条建议是否可靠

先看 `retrieval.mode`。短稿走 compact。超过 1,600 字符且原有检索已有主项时走 established，保留原有建议。其余长稿走 fallback，只补检概述和玩法段落。省去 Markdown 一级标题后，长稿从前 6,000 字符抽取段落，最多观察 2,400 个规范化字符。单条短句应写清操作、对象、代价或结果。

例如“玩家避开岗哨，穿过巡逻区”同时出现了规避行为和观察者，支持潜行追逐。只写“一座岗哨”不足以触发这条补充规则。“不需要跳跃，躲过巡逻守卫”保留后一项行为。原有单词检索仍有效，提到机制名称仍可能返回相邻候选。

- `retrieval.signals` 是新增规则命中的词组，offset 是规范化文本内的位置。它列出参与计算的证据，最终结果以 loops、related、guides 和 references 为准。
- `needs_clarification` 提示调用方复核。没有主项时，questions 分别提示补充玩家操作、作用对象或约束、结果或结束条件。已有主项但有冲突或范围缺口时先看 gaps、ambiguous 和 skipped。
- 规则使用字面匹配、部分英语词形、同句共现及简单否定处理。不能完整解析多重否定、跨句指代或省略。所有组合仍需宿主复核，H2 继续关闭。
