# v2.4 同一对象的证据与弱相关参考

上游为 Local 01 本地 7ae168e6bcacb5fc6769b6eefbdd761cb3815a7b 的 `docs/workflows/kb-cd23-results.md`，SHA-256 为 `c4bc553be9233c38cddbd8941e25360ee46221e5ed9f37af0ca9fd50f55a9abd`。基线 Local 04 `721d97518198b2c71c9714b50f6b23ea027e6c9f`。[ADR-0044](../../../docs/adr/ADR-0044-bounded-evidence.md) 记录边界。864 个旧命中未保留，原因需逐项判定。这里不按候选总量设目标。

## 验收口径

[controls.psv](controls.psv) 固定场景、目标、预期依据、查询原句四列。转义换行为真实换行。目标为 OGM 短名、g: 开头的 GDI 名或 map. 开头的实例名。! 表示前十不得含指定 ID，允许其他合理结果。减号要求无候选。正例分开检查指定 ID 首位和前十，另查证据强度，joined 要求确有相邻行证据。作品反查单列。固定对照、历史回归、后写保留题分开计分，不以此估计真实稿准确率。

## Local 01 接入预告

v2.4 沿用 v2 报文和 v2.3 的 basis 值。新入口 reader24.py，需更新启动器固定包校验和模块白名单，新增 evidence.py。原文按真实顺序用 LF 保留行界，跨出处、组、表头、非相邻原文之间必须分段或留空行。行号相对于当前请求，从 1 开始。comparison.strength 标识 strong、reference、work 或 reviewed，reference 只能展示。任何候选都不得自动签认或阻塞编辑。
