---
title: "Natural mechanism recall"
ticket: 9
status: built
interactive: true
review: "high"
baseline_revision: "4497898a3c813e8e8dc4cb1426e282ada3c0581b"
---

# 自然语言机制召回 v2.11

## Verification & AC Proof

[离线用法](../../../../../kb/capabilities/v211/README.md) · [评测与七阶段审核](../../../../../kb/capabilities/v211/REVIEW.md)

实现相对 kb/capabilities/v211。命令、退出码及本地记录相对 logs/kb/capability-v2.11。初测与修订分开保留。J 为首次封存包，K 为盲测期间收到的独立终审意见修订，仅用另行构造的边界例实施。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | context211.py:190 | test_scopes、check211.py | 指定作品、来源、档位、层级不跨范围扩召 |
| E09-REQ-06 | roles211.py:6、context211.py:27 | test_roles、test_signal_bounds | 角色证据互不重叠，原行三段原词、96 与 97 字符边界成立 |
| E09-REQ-07 | context211.py:59、context211.py:122、scope211.py:1 | test_event_boundaries、test_event_ownership、test_shared_denial | 四类旧误报、引语、否定、主体与分页配对检查见 sweepK 和 unitK，全文仍有语义偏差 |
| E09-REQ-08 | check211.py:32 | pairedK | 两模式反例除绑定外不变，缺对照返回 unknown |
| E09-REQ-09 | build211.py:21、build211.py:57 | rebuildK、verifyK | 同模式继承并按外部可信锚重建 |
| E09-REQ-10 | check211.py:32 | matrixK、pairedK | 快照、模式、过滤器、视图、回执错误拒绝 |
| E09-REQ-11 | fixed211.py:66 | fixedK、primary-score.json、复核记录 | 旧稿、独立稿、技术回放按版本与用途分列 |
| INV-1 | context211.py:190 | nineK、matrixK | 九稿明确白名单，未遍历项目或写入项目数据 |
| INV-2 | build211.py:21 | matrixK | 原件缺失与版本缺失分开，禁止换包恢复 |
| INV-4 | scope211.py:1 | test_page、matrixK | 保留独立行为的总数与排序，同模式重开两次逐字节对照 |
| INV-10 | build211.py:66 | verifyK | 本地离线包验证，不调用外部服务 |
| INV-11 | check211.py:32 | pairedK | 原件、节点、父项、许可和支持边全量与基线核对 |
| INV-17 | build211.py:57 | pairedK、verifyK | 评测仍整源排除 A2Z，不合模式不回退 |
| INV-19 | context211.py:176 | test_roles | 新行为为候选，关系为 related，不作等价判断或签认 |
| INV-20 | build211.py:27 | test_offline_releases、verifyK | 发行包脱离本机日志及评测材料独立实开 |
| OKR-1 | check211.py:12 | pairedK、fixedK | 双模式历史 344 加 386 项及短句每模式 156 项，旧 24 稿原行 1 到 13 |
| OKR-3 | check211.py:56 | nineK、primary-score.json | 九稿离线对照与新 24 稿分列，新稿原行未证明改善 |
| S9A | fixed211.py:12、fixed211.py:37 | fixedK、test_roles | 固定每模式 76 项，直接与部分分别记账，候选 24 项标准词均在前三 |
| S9B | context211.py:122 | test_false_friends、test_context、sweepK | 四条旧误报未再出现，正向行为仍可查 |
| S9C | check211.py:56 | primary-score.json、revision-score.json、nineK、unitK | 12 中文与 12 英文独立原行均无直接命中，严格负控无误报。按原公式 49.2 分，不能认定已泛化 |

## Review

BMAD 7.3 Dev high 使用四个新上下文审查和一次独立补漏。已核验并处理有效词证分配、主体、极性、引用、兼容、原件读界与截断。独立代码审核按七个视角及一次补漏完成。使用同级审查者，无模型降级。详见下方记录及本地 triage.json。修订由开发环节执行。技术回放支持保留本机候选，当前不推荐升为默认。E09-REQ-06、07 仅在所列用例范围内验证。友军减伤可能被判为范围攻击，独立原行未见改善。两个限制均单独记录。第七阶段独立审核的三项核对见 REVIEW.md 的终审核对。样本去重、清单版本、实测输入及快照绑定、负例种类经 acceptance.py 复核，退出码 0。

## Code Review

### 2026-12-29

**Code review complete.** 0 `decision-needed`, 22 `patch`, 0 `defer`, 0 rejected.

high · change / sharded · 基于 4497898a 的工作区差异及未跟踪文件。记录见本文件和本机 `logs/kb/capability-v2.11/triage.json`。下列 31 条意见归为 22 项，位置以审查定位为准，勾选表示开发环节已修订并核查。审查处理数不代表通过正式验收。

- [x] [Review][Patch] F1 上下文跨主语借词 [kb/capabilities/v211/context211.py:59] — 使用连词和从句边界，证据未落在同一个有效事件就放弃该候选。分开已识别的时间从句。
- [x] [Review][Patch] F2 引语切断问号 [kb/capabilities/v211/context211.py:54] — 保留原句极性，先遮盖引语，再分句。
- [x] [Review][Patch] F3 否定检查阻挡免疫等本身有效的谓词 [kb/capabilities/v211/context211.py:78] — 按对应机制识别内层效果和外层否定。为效果限定例外范围。效果例外限定到单一机制。
- [x] [Review][Patch] F4 台词抹去独立的英文动作 [kb/capabilities/v211/context211.py:122] — 核对实际信号和声明所在语句。旧证据也检查原词是否仅在引语内。对共有证据核对引语内外的信号。
- [x] [Review][Patch] F5 冷却回退吞掉独立躲藏 [kb/capabilities/v211/scope211.py:1] — 保留独立的原有候选，按完整列表重新分页。局部同主体冷却先行判定，保留独立事件及已核跨行证据。
- [x] [Review][Patch] F6 否定耗费与整句撤销 [kb/capabilities/v211/context211.py:59] — 检查完整句子的撤销谓词和否定。检查否定与主体分界。
- [x] [Review][Patch] F7 其他分句频率为伤害解禁 [kb/capabilities/v211/context211.py:122] — 要求伤害与频率关联。
- [x] [Review][Patch] F8 中间包与修改后的源码不一致 [kb/capabilities/v211/build211.py:27] — 重新复建并核对登记文件和两份回执。
- [x] [Review][Patch] F9 相同词在台词外的否定句重复时误判为肯定 [kb/capabilities/v211/context211.py:122] — 要求完整、未被引用和未否定的独立分句，保留实际正例。
- [x] [Review][Patch] F10 并列动作未继承前置否定 [kb/capabilities/v211/context211.py:59] — 共享否定按原语句检查，独立句仍然可命中。
- [x] [Review][Patch] F11 作用域重检按整句丢掉不同主体 [kb/capabilities/v211/scope211.py:1] — 重复使用准入路径的分句、行号、极性与局部主体检查。
- [x] [Review][Patch] F12 英文时间单位越界 [kb/capabilities/v211/roles211.py:19] — 要求完整时间单位，忽略永久状态。
- [x] [Review][Patch] F13 显示器电量与水下氧气混淆 [kb/capabilities/v211/context211.py:12] — 排除界面显示描述。复用领域排除检查。
- [x] [Review][Patch] F14 掩体躲避被当作闪避 [kb/capabilities/v211/context211.py:122] — 保留存在进入掩体动作的正例。
- [x] [Review][Patch] F15 词证完整性和跨度断言缺失 [kb/tool/tests/test_capability_v211.py:224] — 校验三个原词和 96 与 97 字符分界。
- [x] [Review][Patch] F16 交易模拟反例没有覆盖有效词组 [kb/tool/tests/test_capability_v211.py:127] — 使用相同商品交易动词和货币的成对语句。
- [x] [Review][Patch] F17 独立多事件截断断言缺失 [kb/tool/tests/test_capability_v211.py:233] — 验证两页总数、状态和前缀顺序。
- [x] [Review][Patch] F18 固定脚本不足以证明整稿与盲评 [kb/capabilities/v211/fixed211.py:37] — 整稿、原行、未见样本均由单独协议和消费者回放核证。对行为证据验证行号与信号并保留候选引用。
- [x] [Review][Patch] F19 固定清单摘要与解析分两次读取 [kb/capabilities/v211/fixed211.py:12] — 只解析核验过的字节。
- [x] [Review][Patch] F20 换行符被引语屏蔽导致行号变化 [kb/capabilities/v211/context211.py:54] — 保留全部分隔符并复测。
- [x] [Review][Patch] F21 固定缓存原件读取无长度约束 [kb/capabilities/v211/fixed211.py:12] — 清单绑定字节数并限制读取。
- [x] [Review][Patch] F22 说明缺最终审核记录 [kb/capabilities/v211/README.md:23] — 补入 REVIEW.md 与工单核验证据。

**Rejected**  无。

## NOT VERIFIED

未切换 Local 01，未把新版本注册到正式 HTTP 或工作台。对照使用同一只读消费代码与九稿固定入口的离线输入。未逐条签认整稿所有候选，未运行外部数据采集、未开放 H2 或实施 i18n。保留用户签认和后续联调决定。
