# 机制复核 1.4.1 · 分层返回与留出评测

[使用说明](../../kb/mechanics/hybrid.md) · [设计决定](../../docs/adr/ADR-0058-mechanic-review.md) · [留出协议](review-protocol.json) · [读取器锁](review-reader.json) · [复验程序](review_replay.py)

## 先看什么

默认只看规则层可以减少候选。对 A2Z，主机制与类型建议合计由 484 条降到 437 条，前三命中不变。对短文本，默认折叠会隐藏有用证据。GDI 的类型命中从 70 份降至 36 份。仅在类型为空时展开能找回其中 22 份，另外 12 份已有其他类型建议。建议在规则与文稿不吻合时也展开。这里没有测量人工耗时。

旧 20 个负例里，1.4.0 误认了 1 个菜单装饰箭头，复核的两种视图均为 0 个。构建和按键名另有专项测试。过滤在 A2Z 中触及 45 份，在 GLB 完整任务中触及 1 份。展开层相对旧混合没有改变这两组的主项和类型列表。OGM 和 GLB 单项没有命中屏蔽短语，不能用这两组的数字证明降噪有效。

## 读表方法

每个指标先列前三命中，括号内列首位命中。分母只含该维度有代理标签的输入。返回条数以全部输入计，依次为主机制条数加类型条数。旧混合为 1.4.0 infer，默认和展开为 1.4.1 review 的两种展示方式。A2Z、GDI、GLB 开头与全文、自编稿、负例沿用[上轮口径](hybrid.md)。GDI 有据子集与全体重叠，GLB 的两种长度共享任务，不能加总。

| 样本 | 指标 | 旧混合 | 默认 | 展开 |
|---|---|---:|---:|---:|
| A2Z 整稿 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） |
| A2Z 整稿 | 类型 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） |
| A2Z 整稿 | 返回条数 | 227 + 257 | 200 + 237 | 227 + 257 |
| GDI | 主机制 | 14/40（12/40） | 12/40（10/40） | 14/40（12/40） |
| GDI | 类型 | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） |
| GDI | 返回条数 | 99 + 195 | 94 + 136 | 99 + 195 |
| GDI 有据 | 主机制 | 13/19（11/19） | 12/19（10/19） | 13/19（11/19） |
| GDI 有据 | 类型 | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） |
| GDI 有据 | 返回条数 | 99 + 195 | 94 + 136 | 99 + 195 |
| GLB 开头 | 主机制 | 20/37（16/37） | 20/37（16/37） | 20/37（16/37） |
| GLB 开头 | 类型 | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） |
| GLB 开头 | 返回条数 | 84 + 113 | 76 + 98 | 84 + 113 |
| GLB 全文 | 主机制 | 21/37（15/37） | 19/37（15/37） | 21/37（15/37） |
| GLB 全文 | 类型 | 28/41（21/41） | 27/41（21/41） | 28/41（21/41） |
| GLB 全文 | 返回条数 | 96 + 128 | 74 + 112 | 96 + 128 |
| 自编短稿 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） |
| 自编短稿 | 类型 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） |
| 自编短稿 | 返回条数 | 19 + 21 | 17 + 19 | 19 + 21 |
| 负例 | 返回条数 | 1 + 1 | 0 + 0 | 0 + 0 |
| OGM 说明 | 主机制 | 19/37（18/37） | 18/37（17/37） | 19/37（18/37） |
| OGM 说明 | 类型 | 61/219（55/219） | 55/219（52/219） | 61/219（55/219） |
| OGM 说明 | 返回条数 | 88 + 142 | 80 + 117 | 88 + 142 |
| GLB 单项 | 主机制 | 5/9（3/9） | 4/9（3/9） | 5/9（3/9） |
| GLB 单项 | 类型 | 7/8（4/8） | 6/8（4/8） | 7/8（4/8） |
| GLB 单项 | 返回条数 | 23 + 41 | 16 + 29 | 23 + 41 |

## 留出范围与局限

- [OGM，Thaelith，CC0-1.0](https://github.com/Thaelith/open-game-mechanics-dataset/tree/da3b1ce634613f3f5580205e9e6abdbd074d6cca) 共 223 条。仅送入 description。类型由 genres 与既有 transfer 别名映射，主机制按文件标识与骨架的近似对应预先标注。可映射 219 份类型、37 份主机制。类型代表可能使用该机制的游戏，无法单靠短说明唯一断定。
- [GLB，NJU-LINK，任务文档 CC BY 4.0](https://github.com/NJU-LINK/GameLogicBench-Tasks/tree/fcc0b01fcc2fd2d95998478152222e6ab916fcdf) 共 21 份旧评测排除的单项任务。输入仅为 game/README.md 去除一级标题后的正文。读取任务说明摘要后预定 9 份主机制和 8 份类型标签。样本很小，技术任务不能代表整份 GDD。此处只做文本评测，没有扩充原子模块。
- 协议先于实现固定。读取器与评分器固定后才在隔离子进程内运行留出输入。子进程只得到投影与正文，未传路径和标签。两组规范化后无空稿、批内完全重复、或整段出现在旧样本及运行投影中的情况。没有检查全部近义改写。两来源均已进入五源资料库，未做外部独立标注，不能宣称全新来源的独立盲验。原件保留在维护机。
- 历史组逐行核对了正文摘要、状态、主机制与类型列表、评分和补充键，旧混合与上轮一致。A2Z 展开后八维和拓扑均 100/100，辅助 50/50，其中直接列入 38，控制权待确认 6，阶段待确认 6。24 个兼容性探针均通过。H2 依然关闭。
- 首次揭晓后追加词面对照，未调整任何规则。使用原版 lexical 在两组相同正文上复跑。主机制与混合相同，OGM 类型 61/219，GLB 类型 6/8，比混合少 1。当前结果只能说明稀疏概念向量在这两组上的增益有限。没有测试神经嵌入模型，建议拿到新的完整设计稿及独立标注后再决定是否引入。

## 复验

使用已固定的 gdi.zip、glb.zip 与 ogm.zip，输出必须使用新路径。旧结果保存在维护机 logs/kb/review15。运行时无此依赖。首次 results.json 的 SHA-256 为 `1f4f76c2f98e6650093505d20d169a5d66a50af351917d832c9db00c6c0ac10b`，读取器锁文件的 SHA-256 为 `df361ab6dbff656e44b1a443b1bc20b3b80c77d6cc056d2f059dfd116f1830fd`。

```powershell
python -B assessments/mechanic-coverage/review_replay.py --archives artifacts/kb/gdd-v1/raw --output logs/kb/review15/check.json
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B kb/tool/mechanic_candidates.py verify
python -B kb/tool/local_kb_admin.py validate
python -B kb/tool/verify_m00_extensions.py
```

补充词面对照可从仓库根目录运行以下 Python 代码。

```python
import sys
sys.path.insert(0, "assessments/mechanic-coverage")
import review_replay as rr
p = rr.prior
assert rr.fingerprint() == p.parse((rr.ROOT/"review-reader.json").read_bytes())
data, lock = p.load()
raw = rr.Path("artifacts/kb/gdd-v1/raw")
old = p.datasets(raw, data, lock)
fresh, _ = rr.holdout(raw, data, old)
for name, (texts, labels) in fresh.items():
    answers = p.predict(data, texts, "lexical", lock)
    scores = [p.gdi_audit.transfer.score(a, ref) for a, ref in zip(answers, labels, strict=True)]
    print(name, p.replay.totals(scores))
```
