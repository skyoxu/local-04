# 推导 1.1.0 同稿回放

[1.0.0 基线、样本与许可](README.md) · [候选及调用方式](../../kb/mechanics/adaptation.md) · [固定参考判断](reference.json) · [复验程序](adapt.py)

100 份 A2Z 原稿和原有标签未改。big 与 small 各 50 份，只有 big 标注辅助。规则制定者看过原稿。下面衡量对已知样本的回归表现。独立盲测暂缓，不能由此推算新游戏、Steam 全部类型或可运行组合的覆盖率。

| 指标 | 1.0.0 | 1.1.0 | big | small |
| --- | ---: | ---: | ---: | ---: |
| 主循环首位 | 86/100 | 90/100 | 41/50 | 49/50 |
| 主循环前三 | 94/100 | 100/100 | 50/50 | 50/50 |
| 指南首位 | 83/100 | 83/100 | 38/50 | 45/50 |
| 指南前三 | 98/100 | 100/100 | 50/50 | 50/50 |
| 实际候选拓扑 | 87/100 | 100/100 | 50/50 | 50/50 |
| 匹配候选八维齐备 | 94/100 | 100/100 | 50/50 | 50/50 |
| 辅助前六 | 40/50 | 50/50 | 50/50 | 无标注 |

先严格重放 1.0.0 并校验历史输出摘要，再以同一组正文运行 1.1.0。独立临时目录只放置筛选与适配程序，输入为正文和候选数据，未向预测过程传入标签、参考路径或历史得分。父进程按返回的根引用及其实际八维资料计算拓扑，歧义不计入。覆盖指标允许命中任意一个参考主项。首位统计另列。前版 6 个缺失主项均已有候选，缺口检出率在本批次没有分母。原 24 个兼容性探针按预期返回，12 个冲突和 12 个对照。逐条比较没有原本为真、现在为假的计分项。

首轮开发回放曾把参考像素网格判成玩法格位，也曾让收集玩法挤掉抓钩动作指南。已增加排版尺寸排除与动作类型证据，固定同分顺序，并加入反例测试。

## 检索与实际组合

50 份辅助参考均出现在前六项。按参考主项对应的建议检查，27 份包含辅助成员，20 份只检索到相关项，3 份被输入所有权冲突拦截。前版缺失的 10 份均已有包含该辅助的候选组合。列入组合仍需核实适配器、宿主事件与接线。此统计是附加观察，未修改参考标签或原版得分。

- afterglow 的近身自动攻击与平台移动都申领 move_x。
- afterglow_network 的生存与制作都申领 gather。
- borrowed_faces_2d 的伪装与叙事选择都申领 choose。

以上保留冲突。需要宿主明确控制权、阶段或转发方式，不能为提高数据直接重命名输入绕过校验。

## 复验

从根目录执行，输出路径须为新文件。结果含两版逐稿得分和新版候选、证据、歧义与冲突。日志仅供核查，推导命令不读取日志。

```powershell
python -B assessments/mechanic-coverage/adapt.py --output logs/kb/adaptation/review-01.json
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
```

两次回放逐字节一致。结果 SHA-256 为 `8062360eeb2510b06f2d822e6592c98be2888bf9d163ea89cbccb99bddb5932c`。版本清单为 `d49d1a1d3cdd05c7385ff742c2f574f8305707f578f3a1b5f4adcfc9732c7821`。

## 逐稿明细

序号按固定参考顺序从 1 开始。名次为首次匹配位置。主项列使用实际匹配的固定引用。

| # | 稿件 | 指南名次 | 主项名次 | 主项 | 拓扑 | 辅助 | 组合情况 |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| 1 | `abyssal_chain` | 1 | 1 | `skeleton.chain_blast@0.5.0` | grid | grid_place | 仅关联 |
| 2 | `afterglow` | 1 | 2 | `skeleton.proximity_attack@0.6.0` | continuous | platform_jump | 冲突待解 |
| 3 | `afterglow_network` | 2 | 1 | `variant.survival_cycle.side@0.1.0` | continuous | craft | 冲突待解 |
| 4 | `alias_alchemy_shop` | 1 | 1 | `skeleton.production@0.2.0` | slots | market | 已列入 |
| 5 | `anomaly_factory` | 2 | 1 | `skeleton.logistics@0.3.0` | grid | production | 仅关联 |
| 6 | `ashen_citadel` | 2 | 1 | `skeleton.orders@0.3.0` | grid | grid_place | 仅关联 |
| 7 | `backwalker_camp` | 1 | 3 | `skeleton.pursuit@0.3.0` | continuous | topdown_move | 仅关联 |
| 8 | `beat_reroute` | 1 | 1 | `skeleton.beat_window@0.2.0` | slots | route | 仅关联 |
| 9 | `beatstorm` | 1 | 1 | `skeleton.aim_evade@0.2.0` | continuous | projectile | 仅关联 |
| 10 | `borrowed_faces_2d` | 2 | 1 | `variant.disguise.field@0.1.0` | continuous | branch_choice | 冲突待解 |
| 11 | `chameleon_slide` | 1 | 2 | `skeleton.slide@0.5.0` | grid | pursuit | 仅关联 |
| 12 | `chroma_bastion` | 1 | 1 | `variant.waves.field@0.1.0` | continuous | projectile | 已列入 |
| 13 | `chromashade` | 1 | 1 | `skeleton.platform_jump@0.2.0` | continuous | light_shadow | 已列入 |
| 14 | `cloud_cast` | 1 | 1 | `skeleton.beat_window@0.2.0` | slots | fishing | 已列入 |
| 15 | `cold_case_archive` | 1 | 1 | `skeleton.deduction@0.5.0` | slots | constraints | 仅关联 |
| 16 | `dh001_echo_gate_guild` | 1 | 1 | `skeleton.companion@0.6.0` | continuous | orders | 已列入 |
| 17 | `fable_knot` | 1 | 2 | `skeleton.push@0.4.0` | grid | relationship | 已列入 |
| 18 | `fogfall_delivery` | 1 | 1 | `skeleton.route@0.5.0` | grid | fishing | 已列入 |
| 19 | `four_of_the_depths` | 1 | 1 | `skeleton.turn_combat@0.3.0` | slots | equipment | 已列入 |
| 20 | `gateline_2d` | 1 | 1 | `skeleton.tactics@0.3.0` | grid | run_build | 仅关联 |
| 21 | `golem_workshop` | 2 | 1 | `skeleton.aim_evade@0.2.0` | continuous | equipment | 仅关联 |
| 22 | `grand_atelier_2d` | 1 | 1 | `skeleton.geometry@0.5.0` | continuous | craft | 仅关联 |
| 23 | `harukaze_student_council_casebook` | 3 | 2 | `skeleton.branch_choice@0.2.0` | slots | schedule | 仅关联 |
| 24 | `hell_casino` | 1 | 1 | `skeleton.production@0.2.0` | slots | grid_place | 仅关联 |
| 25 | `last_announcement` | 1 | 3 | `skeleton.pursuit@0.3.0` | continuous | branch_choice | 已列入 |
| 26 | `last_catch` | 2 | 1 | `skeleton.match@0.4.0` | continuous | schedule | 仅关联 |
| 27 | `linkbound` | 1 | 1 | `skeleton.turn_combat@0.3.0` | slots | capture | 已列入 |
| 28 | `magma_arc` | 1 | 1 | `skeleton.projectile@0.4.0` | continuous | waves | 已列入 |
| 29 | `neon_spray` | 2 | 1 | `skeleton.platform_jump@0.2.0` | continuous | paint | 已列入 |
| 30 | `night_shift_rx` | 1 | 1 | `skeleton.typing@0.5.0` | slots | triage | 已列入 |
| 31 | `pixel_pennant` | 1 | 1 | `skeleton.ball@0.4.0` | continuous | schedule | 仅关联 |
| 32 | `rainbow_hoof` | 1 | 1 | `skeleton.tame@0.6.0` | continuous | market | 已列入 |
| 33 | `rainwright` | 1 | 1 | `skeleton.platform_jump@0.2.0` | continuous | terrain | 已列入 |
| 34 | `reef_bistro` | 1 | 1 | `skeleton.waves@0.3.0` | grid | craft | 已列入 |
| 35 | `rhythm_of_response` | 1 | 1 | `skeleton.beat_window@0.2.0` | slots | recall | 仅关联 |
| 36 | `seamline` | 2 | 3 | `skeleton.melee@0.3.0` | continuous | combo | 已列入 |
| 37 | `siege_deck_2d` | 1 | 1 | `skeleton.card_battle@0.1.0` | slots | deck_cycle | 已列入 |
| 38 | `snowfall_draw` | 2 | 2 | `skeleton.draw_path@0.5.0` | continuous | gravity | 已列入 |
| 39 | `ssitgim` | 1 | 1 | `skeleton.platform_jump@0.2.0` | continuous | combo | 仅关联 |
| 40 | `strata_keepers` | 2 | 2 | `skeleton.excavation@0.6.0` | continuous | equipment | 已列入 |
| 41 | `the_librarians_hook` | 2 | 1 | `skeleton.grappling@0.5.0` | continuous | collect | 已列入 |
| 42 | `todays_best_spot` | 1 | 1 | `skeleton.platform_jump@0.2.0` | continuous | run_build | 仅关联 |
| 43 | `toybox_rider` | 1 | 1 | `skeleton.vehicle@0.4.0` | continuous | stunt | 已列入 |
| 44 | `turning_keep` | 1 | 1 | `skeleton.platform_jump@0.2.0` | continuous | gravity_turn | 已列入 |
| 45 | `u001_toyfit` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | packing | 已列入 |
| 46 | `u003_acting_human_again` | 1 | 1 | `skeleton.branch_choice@0.2.0` | slots | relationship | 已列入 |
| 47 | `wham_bam_logistics` | 1 | 1 | `skeleton.logistics@0.3.0` | grid | route | 仅关联 |
| 48 | `whispers_of_the_wild` | 1 | 1 | `skeleton.photography@0.5.0` | continuous | topdown_move | 仅关联 |
| 49 | `wind_winter_camp` | 1 | 1 | `variant.survival_cycle.field@0.1.0` | continuous | market | 已列入 |
| 50 | `xl001_edens_debt` | 1 | 1 | `skeleton.zoning@0.6.0` | continuous | logistics | 已列入 |
| 51 | `beat_bistro` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 52 | `bin_bit` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 53 | `blackout_dispatch` | 2 | 1 | `skeleton.allocation@0.5.0` | slots | - | - |
| 54 | `blink_count` | 2 | 1 | `skeleton.recall@0.5.0` | slots | - | - |
| 55 | `bloom_or_weed` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 56 | `centerline` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 57 | `chalk_escape` | 1 | 1 | `skeleton.tracking@0.5.0` | continuous | - | - |
| 58 | `chord_snap` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 59 | `clue_lock` | 1 | 1 | `skeleton.deduction@0.5.0` | slots | - | - |
| 60 | `color_flood` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 61 | `crate_corner` | 1 | 1 | `skeleton.push@0.4.0` | grid | - | - |
| 62 | `cursor_pursuit` | 1 | 1 | `skeleton.tracking@0.5.0` | continuous | - | - |
| 63 | `echo_three` | 1 | 1 | `skeleton.recall@0.5.0` | slots | - | - |
| 64 | `equal_slice` | 1 | 1 | `skeleton.geometry@0.5.0` | continuous | - | - |
| 65 | `greedy_die` | 1 | 1 | `skeleton.risk_bank@0.5.0` | slots | - | - |
| 66 | `half_beat_bell` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 67 | `hidden_spot` | 2 | 1 | `variant.recall.grid@0.1.0` | grid | - | - |
| 68 | `key_under_cups` | 2 | 1 | `skeleton.recall@0.5.0` | slots | - | - |
| 69 | `last_match` | 1 | 1 | `skeleton.take_away@0.6.0` | slots | - | - |
| 70 | `lighthouse_mirrors` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 71 | `magnet_dock` | 2 | 1 | `skeleton.inertia@0.5.0` | continuous | - | - |
| 72 | `mini_nonogram` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 73 | `mobile_balance` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 74 | `no_response_test` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 75 | `odd_even_flash` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 76 | `odd_patch` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 77 | `one_fold_letter` | 1 | 1 | `skeleton.geometry@0.5.0` | continuous | - | - |
| 78 | `one_segment_equation` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 79 | `ooga_ooga_tower` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 80 | `orbit` | 1 | 1 | `skeleton.lane_switch@0.5.0` | continuous | - | - |
| 81 | `ozone_dash` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 82 | `pancake_prefix` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 83 | `peg_garden` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 84 | `pocket_curling` | 1 | 1 | `skeleton.inertia@0.5.0` | continuous | - | - |
| 85 | `reaction_test` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 86 | `rooftop_rumble` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 87 | `safe_dial` | 1 | 1 | `skeleton.timing@0.5.0` | slots | - | - |
| 88 | `same_or_shift` | 1 | 1 | `skeleton.recall@0.5.0` | slots | - | - |
| 89 | `shadow_pair` | 1 | 1 | `skeleton.constraints@0.3.0` | continuous | - | - |
| 90 | `stamp_register` | 1 | 1 | `skeleton.tracking@0.5.0` | continuous | - | - |
| 91 | `still_cursor` | 1 | 1 | `skeleton.tracking@0.5.0` | continuous | - | - |
| 92 | `three_letter_delivery` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 93 | `three_switches` | 1 | 2 | `skeleton.constraints@0.3.0` | grid | - | - |
| 94 | `tile_merge` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 95 | `tiny_moving_van` | 1 | 1 | `skeleton.constraints@0.3.0` | grid | - | - |
| 96 | `traces_left` | 1 | 1 | `variant.deduction.graph@0.1.0` | graph | - | - |
| 97 | `untangled_cords` | 1 | 1 | `skeleton.geometry@0.5.0` | continuous | - | - |
| 98 | `warm_ascent` | 1 | 1 | `skeleton.inertia@0.5.0` | continuous | - | - |
| 99 | `wheel_steps` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
| 100 | `whisper_compass` | 1 | 1 | `skeleton.response@0.5.0` | slots | - | - |
