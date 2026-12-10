# -*- coding: utf-8 -*-
"""Translations for the 2026-12-05 change: one result sheet per step — a step that is tried more than
once (another round, a retry, the look-up of what is still missing) hands on ONE result merged by content.
What a person sees of it: the progress lines, the headings between the attempts, the sheet's own marks.
Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    'Result sheet: {found} of {asked} items found, {missing} still missing, {conflict} with differing values.': (
        '成果表：{asked} 项里查到 {found} 项，还缺 {missing} 项，{conflict} 项几处来源说法不一样。',
        '結果表：{asked} 項目中 {found} 項目が見つかり、{missing} 項目が未取得、{conflict} 項目は出典によって値が異なります。'),
    'What it finds goes into the same result sheet.': (
        '它查到的会并进同一张成果表。', '見つかった内容は同じ結果表にまとめられます。'),
    'Some items are still missing: added a step that looks them up directly.': (
        '还有几项没查到：加了一步，直接去查这几项。',
        'まだ見つかっていない項目があります：それらを直接調べるステップを追加しました。'),
    'Looked up {asked} missing items directly: {filled} found.': (
        '直接去查了还缺的 {asked} 项：查到 {filled} 项。',
        '未取得の {asked} 項目を直接調べました：{filled} 項目が見つかりました。'),
    'The reviewer asked for another kind of step: it runs after this group and fills the same result sheet.': (
        '审核要求换一种步骤来补查：这一组跑完后执行，查到的并进同一张成果表。',
        'レビューが別の種類のステップを求めました：このグループの後に実行し、結果は同じ結果表にまとめます。'),
    'No third web search: what is still missing is looked up directly instead.': (
        '不再搜第三次：还缺的几项改为直接去查。', '3 回目の検索は行いません：未取得の項目は直接調べます。'),
    'Attempt {n} of {total} ({kind})': ('第 {n} 次（共 {total} 次，{kind}）', '{total} 回中 {n} 回目（{kind}）'),
    'Goal of this attempt:': ('这一次的目标：', '今回の目標：'),
    'Result sheet ({attempts} attempts): {found} of {asked} items found, {missing} not found, {conflict} with differing values': (
        '成果表（共 {attempts} 次）：{asked} 项里查到 {found} 项，{missing} 项没查到，{conflict} 项几处来源说法不一样',
        '結果表（{attempts} 回分）：{asked} 項目中 {found} 項目が見つかり、{missing} 項目は見つからず、{conflict} 項目は出典によって値が異なります'),
    'not found': ('没查到', '見つかりません'),
    'values differ, all kept:': ('几处说法不一样，都留着：', '値が異なるため、すべて残しています：'),
    'Other findings (not asked for):': ('另外查到的（目标里没要求）：', 'そのほかに見つかったこと（依頼外）：'),
    '[From attempt {n}]': ('［第 {n} 次的内容］', '［{n} 回目の内容］'),
    '[Cut here; the full text is in the step archive.]': (
        '［这里截断了；完整内容在步骤存档里。］', '［ここで省略しました。全文はステップの保存先にあります。］'),
    '[Result sheet cut here; the full sheet is in the step archive.]': (
        '［成果表在这里截断了；完整的表在步骤存档里。］', '［結果表はここで省略しました。完全な表はステップの保存先にあります。］'),
    '+{n} more in the step archive': ('另有 {n} 个在步骤存档里', 'ほかに {n} 件がステップの保存先にあります'),
    '({n} more findings are only in the step archive.)': (
        '（另有 {n} 条发现只留在步骤存档里。）', '（ほかに {n} 件の内容はステップの保存先にのみあります。）'),
    # 2026-12-05 later: the steps of a parallel group share their result sheets (the fact board is gone)
    '%d found · %d differing · %d missing': ('查到 %d 项 · %d 项说法不同 · 还缺 %d 项',
                                             '%d 項目取得 · %d 項目で値が相違 · %d 項目未取得'),
    '📌 Shared result sheets · %d found · %d differing · %d missing': (
        '📌 共享成果表 · 查到 %d 项 · %d 项说法不同 · 还缺 %d 项',
        '📌 共有の結果表 · %d 項目取得 · %d 項目で値が相違 · %d 項目未取得'),
    'Shared result sheets': ('共享成果表', '共有の結果表'),
    'Shared result sheets · ': ('共享成果表 · ', '共有の結果表 · '),
    'Parallel steps share their result sheets': ('并行步骤共享成果表', '並列ステップで結果表を共有'),
    ('Off by default. When on, each parallel step is reviewed after every round and runs up to 3 rounds; '
     'between rounds the steps see each other\'s result sheets, and a value one step finds for another '
     'step\'s item goes into that step\'s sheet. Costs roughly 2-3x more model calls per parallel group.'): (
        '默认关闭。开启后，每个并行步骤每查完一轮都会审核一次，最多查 3 轮；轮与轮之间，各步骤能看到彼此的成果表，'
        '一个步骤查到了另一个步骤要的某一项，会填进那个步骤的成果表。每个并行组大约多花 2–3 倍的模型调用。',
        '既定ではオフ。オンにすると、並列ステップはラウンドごとにレビューされ、最大 3 ラウンド実行します。'
        'ラウンドの合間に各ステップは互いの結果表を参照でき、あるステップが別のステップの項目の値を見つけると、'
        'その値はそのステップの結果表に入ります。並列グループごとのモデル呼び出しはおよそ 2〜3 倍になります。'),
    'Notes for the parallel group': ('给这个并行组的备注', 'この並列グループへのメモ'),
    'Notes:': ('备注：', 'メモ：'),
    'Sources:': ('来源：', '出典：'),
}

# shown through _tr(capability_label) in the answer's step block: not a _tr literal in the source
FEATURE_EXTRA_SOURCE_STRINGS = ['Notes for the parallel group']
