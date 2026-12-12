---
ADR-ID: ADR-0036
title: Provenance and fidelity of recovered Local 04 sources
status: Accepted
decision-time: '2026-12-12'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/entries/engineering-template/
    assert: Preserve the original archive bytes separately from reproducible builds
  - path: kb/tool/tests/
    assert: Reopening a snapshot with a missing archive stays unavailable after restoration
impact-scope: [kb/entries/engineering-template/, kb/tool/]
tech-tags: [local-kb, archive, provenance]
depends-on: [ADR-0033, ADR-0034, ADR-0035]
depended-by: []
supersedes: []
---

# ADR-0036 原始模板与确定性构建包

## Context

先前无法读取 PRD §1.3 的外部链接。现已取得原件，两个模板的 ZIP CRC 及内嵌清单逐文件 SHA-256 均通过。原件用 DEFLATE 与原始时间戳，无法同 ADR-0035 的 ZIP_STORED 输出逐字节相等。上游规定 GameMount 提供挂载点，两个原件均使用直属 Node。

## Decision

本记录修订 ADR-0035 §1 中关于挂点类型和原件缺失的假设。其余打包、宿主隔离、验证约束继续适用。

- 0.1.1 保存原始 ZIP，按原件提取源文件。保留直属 Node 类型的 GameMount，UI 宿主自带铺满视口的 Control。保持引擎配置、场景、UID、输入脚本和冒烟原文不变。
- 确定性分发包另存，按 ADR-0035 从源树重建。原件的内嵌清单与 artifacts/.gdignore 保留在原包，派生包重算清单且过滤 artifacts/。两种 ZIP 标注用途和摘要。校验同时核对原始 ZIP 的清单、源树和派生包，禁止将不同实现伪装成同一版本。
- 0.1.0 初次登记时固定预期 SHA-256，缺档快照只返回 unavailable。E07 通过显式补档命令导入原始 ZIP 后，新快照返回 ok，缺档快照的结果不变。补档不得发布条目，正式目录仍为 candidate。原始 ZIP 不套用派生包构建规则。
- 仅维护入口串行生成正式快照，测试与演练使用隔离副本。对原始 ZIP 拒绝路径穿越、重复文件、软链接、清单或身份不符。外部 URL 仅供追溯，读取器无需访问网络。

## Consequences

固定字节以原始 ZIP 为准。要修改脚本或场景时必须分配新版本。新包能重建，原件可以独立校验。

## Verification

| 原件 | 字节 | SHA-256 |
|---|---:|---|
| local-04-godot-project-template-v0.1.1.zip | 6652 | 01e3892fb4af8f63ef6461b35940d577fc4237ec06d2c39ed86864d7a8a34994 |
| local-04-godot-project-template-v0.1.zip | 5742 | c651f4daa3e2d6d8c4a80681a0c08f7fffa140a61546b1be4a87bdf5f4dbe0ac |
| local-04-godot-starter-v0.1.zip | 138635 | ca08a623c18bb9808a00df1a1d80475db40173ca8cc70c89a322909cfb20398c |

Windows 4.5.1 mono 预检记录见 logs/kb/verify/source-1a4c36efa7 与 logs/kb/verify/probe-5cd7841ca8。两个模板均通过导入与冒烟，0.1.1 释放触发变异在按下时失败。三个隔离项目的 PCK 与无界面 EXE 均能从空目录启动。正式包须另行复测。
