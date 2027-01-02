---
ADR-ID: ADR-0071
title: Preserve local rule evidence across bilingual R5 lookups
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_l2_query_evidence.py
    assert: Isolate polarity, questions and reviewed effects and check vocabulary errors at the CLI
  - path: kb/capabilities/l2r1/verify_query.py
    assert: Check the same Chinese and English rule pairs in every retained version and mode
scope: [kb/capabilities/l2r1/, kb/releases/l2-query-v1.json, kb/releases/l2-query-history/, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0070]
depended-by: []
supersedes: []
---

# ADR-0071 按原文片段保留 R5 双语检索证据

## 背景

同一段设计稿可能先禁止一种操作，随后说明解锁条件，并对另一条规则提问。若在归并候选时共用否定状态或问号，查到的原文位置和判断会互相矛盾。不同操作中各自出现的词也可能被拼成没有依据的效果。

## 决策

1. [查询协议 v1](../../kb/capabilities/l2r1/QUERY.md)保持请求和已有响应字段，增加片段级问句标记和多处命中的证据列表。以原始输入的字符位置定位每条证据。摘要优先选取证据充分的匹配，再按分数选择，保留同一引用的其他命中及原顺序。命中已收录的完整原文时仍可整段回查。
2. 否定和问句按片段判断。这些线索可以召回候选，不能获得定义和 Curated 实例的联合加分。只按明确核对过的表达比较具体效果。背包处理分支需要完整的原句。炮塔与冷却必须在同一片段，只有核对过的独立或共享冷却行为才能产生专门的效果命中。其余陈述即使有普通文字命中也保留为依据不足。
3. 读取器创建时读取并检查双语词表，解析和身份计算使用同一份内容。词表缺失或格式损坏时，诊断和批量入口遵循现有的错误响应及退出码。批次不返回部分结果。
4. 各版本和模式分别更新读取器身份。保留[上一版读取器和清单](../../kb/releases/l2-query-history/6a9d2d18cac666f6.zip)供隔离重放。已固定旧身份的调用方不会自动接受新规则。原图、版本化引用、数据包、回执和签认依据保持原样。

## 后果

查询结果保留限制和解锁条件，供调用者逐条核实。分句和否定识别依靠有限的词形及标点规则，不能解决任意跨句指代或替项目裁定冲突。仍由项目依据原始 GDD 作出 H1 决定。
