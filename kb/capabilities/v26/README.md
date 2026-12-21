# 第二阶段 · 按定义版本读取可选反例

[第一阶段](../v25/README.md) 固定了不含新增反例的完整定义及回放。第二阶段提交 fa95fd94 固定评测，cd32b269 完成创作和兼容性测试。反例仅供核对当前陈述，不能否定整篇 GDD、压制其他共存机制、阻塞预审、代签或自动改稿。其余七项继续暂缓。两阶段仅供候选联调，未切换正式服务。

## 包、回执与切换点

下表路径相对于仓库的 [kb/releases 发布目录](../../releases/README.md)，发布文件与维护机原件逐字节一致。下表每个路径下都有 bundle.zip 和 receipt.json。使用受信任的 [v2.5 摘要](../v25/receipts.json) 和 [v2.6 摘要](receipts.json)。后者额外给出本机 receipt.json 文件自身的 receipt_sha256。禁止把待校验包自身当作可信锚。

| 目录 | ZIP SHA-256 | 回执文件 SHA-256 |
|---|---|---|
| v2.5/evaluation | 942a95b0d4ad5c72cbaf48c28ecab480a0fcd1e24c544c40cb5eff0fff9293fe | cf933031bd007cd5781fe13956ef517c607b326e7071074baf8aad44e893eadf |
| v2.5/author | e763146c476a40a2bfa989daa6adb57cd535b5323989819cf6959cedc385134e | 6fd650b5c3036530cd9a9a785ed355be62006ab1f396ebe90db1cc95284e8b21 |
| v2.6/evaluation | 3f0a531b73f8edaacb0bb3681ff26abf7fece93868671834a6ce0ec0024fe5fb | 53cb1bbee33fa6bd8ec9ea78e1c5efe398a08cb63805d96434b3db5f9ab598c1 |
| v2.6/author | 2f7d3eaecc2dffd215f6306b5ad06049fdd7b4ff22811789431604d12c722bc7 | 57199c9b2551bef1c091c0757c4ed7611e9ab1c3f6720882e2021f5becbc12a4 |

- 两阶段的定义版本均为 2026.12.6。创作快照为 kbc-365d668d7e98551589fe43b8，评测快照为 kbc-bcd56361544859dc1955c93b。第二阶段新增 ZIP、回执和索引摘要，保持 view.json、原件和全部旧读法逐字节一致。用 ZIP 摘要或 counterexamples_sha256 区分同一快照的实验臂，不能只用 snapshot_id 作缓存键。
- Local 01 的工作台只使用 author，隔离测评只使用 evaluation。显式选择试验包时更新 PACK、RECEIPT、SNAPSHOT、VERSION 和 ENTRY。入口为 reader25.py，执行白名单包括 reader.py、reader25.py、evidence.py、senses.py、ranking.py 与 view.json。照旧校验 retrieval 和 view_sha256。open 需对应 objects。沿用请求 v2 和 comparison.basis，保留 strength、candidate_only、lines、signals、reason。不要把领取的全部关联直接算成命中。
- 第二阶段随包增加 contrast.py 和 counterexamples.json。旧读取器不访问它们。读取反例可直接用仓库中受信任的 [contrast.py](contrast.py)，或在校验 reader_sha256 后使用随包文件。先验证本地回执文件、包、视图、索引、模式、过滤摘要及快照，按精确 ref 和定义内容摘要取值。索引中 parents 可回查同模式 view.documents 的语言原件、版本与许可。索引不含评测标签或旧回执。缓存至少区分 mode、snapshot_id、filter_sha256、ZIP 或索引摘要和完整 ref。缺失或不匹配不得回退其他模式或快照。
- 反例按 description、similarity、distinction 的 zh/en 对照展示，origin=constructed 表示人工构造，并继承所绑定定义的来源隔离。different 表示当前行为有关键差异，insufficient 表示尚缺证据，coexists 表示两种解释可同时有据。缺少已审示例返回 unknown，错误版本或不可见引用返回 ref_missing，校验失败返回 isolation_or_integrity_failed。以上都不能解释为机制一定不存在。

## 最小读取示例

在本机保存成 UTF-8 Python 脚本运行。已实际验证四种 stage、mode 组合。stage 取 v25 或 v26，mode 取 evaluation 或 author。第一行应返回 definition.c:shield_absorb@0.1.0、ok 和 1。v26 增加三类线索。示例只解压通过固定 ZIP 摘要校验的归档。

```python
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json, subprocess, sys

root = Path.cwd()  # Run from the Local 04 repository root.
stage, mode = "v26", "evaluation"
src = root / "kb/capabilities" / stage
pack = root / "kb/releases" / {"v25": "v2.5", "v26": "v2.6"}[stage] / mode
pin = json.loads((src / (mode + ".json")).read_text("utf-8"))
bundle = pack / "bundle.zip"
if sha256(bundle.read_bytes()).hexdigest() != pin["zip_sha256"]:
    raise ValueError("wrong archive")
payload = {k: pin[k] for k in ("mode", "snapshot_id", "filter_sha256")}
ref = "definition.c:shield_absorb@0.1.0"
payload.update(schema="local-capability.request.v2", items=[
    dict(command="query", id="q", text="扣除护盾点数抵消伤害", level="L2", profile="D"),
    dict(command="open", id="o", ref=ref),
    dict(command="relations", id="r", ref=ref, direction="in", kind="uses_definition")])
with TemporaryDirectory() as tmp, ZipFile(bundle) as archive:
    archive.extractall(tmp)
    args = [sys.executable, "-B", "-I", "reader25.py", "--mode", mode,
            "--view-sha256", pin["view_sha256"]]
    result = json.loads(subprocess.check_output(args, cwd=tmp, input=json.dumps(payload).encode()))
    query, opened, edges = result["items"]
    print(query["matches"][0]["node"]["ref"], opened["status"], edges["total"])
if stage == "v26":
    args = [sys.executable, "-I", "-B", str(src / "contrast.py"), "--folder", str(pack),
            "--mode", mode, "--receipt-sha256", pin["receipt_sha256"],
            "--snapshot-id", pin["snapshot_id"], "--filter-sha256", pin["filter_sha256"], "--ref", ref]
    print([r["kind"] for r in json.loads(subprocess.check_output(args))["counterexamples"]])
```

护盾例中，明确扣减容量抵消已命中伤害是正例。触身前避开攻击没有消耗护盾的证据，伤害数字为零也不能说明发生了吸收。先格挡再由屏障承担剩余伤害时两者都可保留。具体反例见随包索引。

## 对照与限制

- 本轮对完整目录按类型筛查，对新增候选及选定的旧易混项逐条编写。评测 31 项定义有 37 条双语反例，创作 45 项有 51 条。14 条创作增量只在创作包，四源反例完全相同。其余 459 条来源定义尚无已审反例，两条既有变体保留原比较，9,969 条图谱引用属于实例，72 项任务及创作再加的 104 项玩法分组保留项目语境。缺失理由逐项见 review.json。未给每个定义设置占位或指标。
- 评测 344 条、创作 155 条查询各自比较两臂，另各 14 条混合操作，返回完全一致。原有误配减少 0，新增误拒 0，丢失正例 0。这里的 0 只是两个版本输出相同。没有把反例当作排序信号，也未测试模型读取反例的收益。
- [另写的 28 条改述](independent.psv) 与索引示例不重复，同一实施方拟题，不是外部盲测。两包均为正例首位 3/7、前十 4/7，共存例首位及前十 3/7。不同机制 7 条和信息不足 7 条均未返回目标。未命中的正例涉及护盾容量、每次挥击去重、同格争用，共存例另有重力和浮力，不能把无匹配算成语义识别成功。已单列在 comparison.json 的 independent 中。
- **暂不建议正式切换。** 旧引力行为提示在缺少重力依据时可能过强。独立例 probe16 中掩体盲射排第二，首项躲藏缺少隐蔽证据。两类未经核对的强提示均移出可直接采信范围，仅供人工复核。原始对照保留实际输出。不得将这些提示当作已正确匹配。独立样例和未决题不用于反向编词。Local 01 另行做同稿、同预算、同题、同模型复测并区分两段增量，拆分前原单元最多计一次，新增有据项另列。100 组来自 75 份 GDD。验证 A2Z 的增量需另有无来源重叠的样本。

## 本地复验

新检出可直接执行 `python -B kb/capabilities/rebuild.py --through v2.6`，按顺序复建至本版。以下分步命令需要前一版的维护输出，当前结果写入 `artifacts/kb/capability-v2.6/`。

```powershell
python -B -X utf8 kb/capabilities/v26/build26.py
python -B -X utf8 kb/capabilities/v26/check26.py
python -B -X utf8 kb/capabilities/v26/author26.py
python -B -X utf8 -m unittest discover -s kb/tool/tests -v
```

两阶段侧录文件均在本机 `artifacts/kb/capability-v2.5/` 与 `artifacts/kb/capability-v2.6/` 对应模式的目录中，未打入读取 ZIP。v2.6 各模式目录含 review.json、comparison.json、timing.json，逐项摘要见 [评测验证](evaluation.verified.json) 和 [创作验证](author.verified.json)。ledger_sha256 指向第一阶段同模式台账。专测 9 项通过，全套 233 项通过，日志在 logs/kb/capability-v2.6/quality.log 和 tests.log。
