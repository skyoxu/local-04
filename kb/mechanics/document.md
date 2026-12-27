# 整稿机制检索 1.5.0

[固定清单](document/manifest.json) · [设计决定](../../docs/adr/ADR-0059-mechanic-document.md) · [回归与留出](../../assessments/mechanic-coverage/document.md) · [旧版](hybrid.md)

从 Local 04 根目录运行。输入为 UTF-8 纯文本或 Markdown。使用 Python 3.11+ 标准库，不需要单独安装模型。主查询、H1 和正式快照不变。

```powershell
python -B kb/tool/mechanic_document.py review kb/mechanics/examples/late-controls.md
python -B kb/tool/mechanic_document.py review kb/mechanics/examples/late-controls.md --expand
python -B kb/tool/mechanic_document.py infer kb/mechanics/examples/late-controls.md
python -B kb/tool/mechanic_document.py --edition 1.4.0 infer kb/mechanics/examples/late-controls.md
python -B kb/tool/mechanic_document.py list
python -B kb/tool/mechanic_document.py check kb/mechanics/examples/platform-owner.json
```

- review 默认只看确定性规则，包含整稿中的明确动作。加 --expand 或使用 infer 可以复核指代与原有混合检索。默认推导版本 1.5.0。原 mechanic_infer.py 继续使用 1.4.0，旧版 review 展示策略为 1.4.1。历史版本按其原有命令能力运行。
- 以顶层 loops、guides、references、guide_refs 和 suggestions 为准。document.prior_loops 和 prior_guides 是过滤后进入重排前的候选。hybrid 是旧的补充阶段，不能直接作为最终录用列表。document.promoted 记录最终主项中有整稿动作支持的条目，未必都是新增。displaced 记录挤出的主项。scanned 为扫描字符数，suppressed_chars 记录段落过滤的字符量。
- document.promoted 中的 start 和 end 是原文窗口的左闭右开端点。evidence 中的 offset 和 term 按去掉 BOM 后、保留原换行的 Python 字符位置核实。早期规则仍沿用规范化位置。不要把两种偏移混用。
- 若仍有 gaps、ambiguous、withheld 或 local_alternatives，应先复核原文、固定版本和角色约束。即使全部检查通过，输出仍然只是候选。应用方保留决策权，禁止自动签认。
- 复核前三时，先把 document.promoted 中的证据定位回原文，再对照 document.prior_loops 和 displaced。若证据仅来自字段名或文件路径，保留原候选一起判断。当前行内技术标识符仍可能被当成玩法词，详见[新来源反例](../../assessments/mechanic-coverage/document.md)。
- 若把核心行为埋在故事或技术小节里，该段可能被忽略。建议用独立的玩法、控制或胜负条件标题。远距离指代、反事实、隐喻和多阶段主从关系仍需人工核实。
