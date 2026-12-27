# 独立来源整稿预评测

[盲测程序](blind_gdd.py) · [来源清单](blind-sources.json) · [给独立标注员的说明](blind-annotation.md) · [1.4.1 回归](review.md)

**结论。** 7 份完整设计稿来自旧五源之外的 5 个仓库。按本轮运行前锁定的模型预标注，主机制前三 0/6，类型前三 5/6。首位分别 0/6、4/6。原混合、原规则加词面、默认复核和展开复核四组相同。列表本身有差异。本轮没有测试神经网络模型。

**适用范围。** 这是一次小样本预评测。标注者与实现者是同一开发会话，已知机制字典及算法。外部来源与评测执行隔离不代表人工标注独立。含两篇中文、五篇英文，三篇来自同一作者仓库。稿件长度约 9,200 到 19,800 字符。均为单项目设计，包含玩法、过程和目标或结束条件。一个混合多项目目录的文件未入选，翻译稿仅取一版。探索性选样不推断 Steam 或整个资料库的表现。两个维度各有一份缺少可靠映射，分母不同。标签允许同维多选，有一个命中即算通过。代理标签仍可能存在判读分歧。

## 首轮样本

以下链接指向固定提交，仅保留来源信息和分析，不在 Git 中分发原文。评测读取完整 UTF-8 文本，去 BOM、归一化换行，保留标题、正文和原有标记。主机制参考是本轮预标注。

| 设计稿 | 来源与许可 | 主机制参考 | 展开时的主机制 | 类型前三 |
|---|---|---|---|---|
| [The Others](https://github.com/glitch144420/game-design-documents/blob/4839b192ed75e3a34bc8e94ce82e00a795eeaa63/the-others.md) | glitch144420 / APACHE-2.0 | survival_cycle | topdown_move | 命中 |
| [BREACH](https://github.com/breach-game/docs/blob/b0b621ec84246a6c56225ce28bf99418a48feac2/gdd/game-design-document.en.md) | breach-game / CC-BY-4.0 | — | — | 未中 |
| [Paper Star](https://github.com/PaperStar/GDD/blob/7269501b81a4db9496bc23308e2285a0599b3cef/README.md) | PaperStar / MIT | aim_evade, projectile | geometry | 命中 |
| [The University](https://github.com/glitch144420/game-design-documents/blob/4839b192ed75e3a34bc8e94ce82e00a795eeaa63/the-university.md) | glitch144420 / APACHE-2.0 | branch_choice | route | — |
| [The Lone Engineer](https://github.com/glitch144420/game-design-documents/blob/4839b192ed75e3a34bc8e94ce82e00a795eeaa63/lone-engineer.md) | glitch144420 / APACHE-2.0 | branch_choice | — | 命中 |
| [Pixel Gold Miner](https://github.com/jangyoyo/yuanquanquan-cocos-minigame/blob/1a18b59582b4886db5c14aef100326eeca35adc8/skills/yuanquanquan-cocos-minigame/assets/examples/pixel-gold-miner/GDD-%E5%83%8F%E7%B4%A0%E6%B7%98%E9%87%91%E7%8E%8B.md) | jangyoyo / MIT | timing | beat_window, recall, constraints | 命中 |
| [STRAIN](https://github.com/poleaxe0224/STRAIN-Game-Design-Document/blob/f28148c6bedf2bc25ac6cc56a86b059a55e6e8bc/README.md) | poleaxe0224 / CC-BY-4.0 | melee | pursuit | 命中 |

## 原因与复验

- 旧规则在长文已有主项时走 established 分支，语义补充只能填空位。Paper Star 的美术几何与折叠操作触发 geometry。像素淘金王的节奏、记忆与约束占满三席，计时出钩无法进入。STRAIN 把潜行线索放在首位，预标注选择了近战。独立标注需要判断两者是否同为可接受的循环。
- 入口只读取有限段落。The Others 的昼夜准备证据在字符 9553 处，超过概念窗口。The Lone Engineer 的投票选择在 5589 处。The University 的叙事路径触发了空间规划 route。BREACH 未给出可靠主项标签，类型也未命中。原文中的技术术语可能被误作游戏类型证据。
- 揭晓后，取每份首段证据起点向前 400 字符开始的 1,000 字符，起点下限为零。再跑展开复核，The Lone Engineer 和 STRAIN 恢复主机制命中。这项分析依赖已知标签位置，不能算盲测增益。其他四份仍未命中。建议先验证多段玩法选择、非玩法标题上下文和候选重排，再用新稿比较模型。旧 1.4.0 和 1.4.1 读取器均未修改。

## 复验协议

1. 准备来源清单列明的固定原件，按 file 放入独立目录并把清单复制为 sources.json。按正文 SHA-256 去重，对旧回归、前版留出与当前候选投影检查规范化全文包含关系。对 900 至 250,000 字符的历史比较对象另做 48 字符片段集合重合检查，阈值为较小集合的 70%。这里只筛查明显重复，无法判断改写与译文同源。原始 ZIP 沿用[上次约定](review.md)。
2. prepare 在新目录生成 manifest.json 与 packet，输出批次摘要。分发给人工标注者的目录仅限 packet，附上独立标注说明。不要让标注者看到本报告、预测、来源清单或预标注结果。人名代号与独立性由组织者确认，程序不认证身份。标注者先各自完成，按维度比对选择集合，未解决分歧会阻止评分。
3. seal 仅接受一份 pilot 或两份 reviewer 不同且同意的 human 表单。校验完整分母、标签资格与原文证据，绑定评测器、目录、正文和表单摘要。score 在新进程中只向检索器传投影和正文，禁止传入标签和原件路径。程序拒绝覆盖同批评分。该隔离不替代操作系统权限。若以后依据首轮结果修改算法，这批材料只能用于已揭晓回归。

已有可用人工批次位于维护机 artifacts/kb/independent-gdd/human01。人工表单未收到，尚无人工评分。以下为新批次运行示例。

```powershell
$runner = 'assessments/mechanic-coverage/blind_gdd.py'
$base = 'artifacts/kb/independent-gdd'
$pin = python -B $runner prepare "$base/source" artifacts/kb/gdd-v1/raw "$base/new-batch"
# After independent annotation
$seal = python -B $runner seal "$base/new-batch" $pin reviewer-a.json reviewer-b.json
python -B $runner score "$base/new-batch" $seal
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

## 本机证据

原件和批次保存在 artifacts/kb/independent-gdd 下，运行记录保存在 logs/kb/independent-gdd 下。均不参与运行时查询。全量知识库 370 项通过，另有 8 项盲测协议测试通过。测试子进程沿用精简 PATH，未改系统设置。

| 文件 | SHA-256 |
|---|---|
| blind_gdd.py | `6a6d65a850a8d4817dc06e02471a387378cd88d1435676c98c6042570424f270` |
| manifest.json | `54de8bfa8d71bfaaf21bec25a312fc5c134c41cc892b4e61f9c7c7586aa96406` |
| sealed.json | `54f3dbb356603e76d11cf4377c8487e35c5548d60737441b19a18b93e5c6b1ca` |
| result.json | `518de5613289f24766f8193c253f12b5ec464e3ec0dd1091f5607c1f99d7ffd2` |
| posthoc.json | `f36dfa4904f5e9465911344cb6898560facc4a6467fb0e9079af609c40a02ca4` |
