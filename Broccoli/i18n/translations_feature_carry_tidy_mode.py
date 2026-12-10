# -*- coding: utf-8 -*-
"""Translations for 2026-12-09: Settings › Memory › Permanent memory, how the lists and notes a scheduled task keeps
for its next run are tidied after each run (only what the next run needs / by days), and the days row's tooltip
that no longer says "once a week" for them. Loaded by i18n/gen_ts.py (one table per feature); the other ten
languages are in i18n/languages/<code>.json."""

FEATURE_TRANSLATIONS = {
    'Scheduled tasks, after each run': (
        '定时任务每次跑完后',
        '定期タスクの実行後'),
    "What's needed": (
        '只留要用的',
        '必要な分だけ'),
    'By days': (
        '按天数保留',
        '日数で残す'),
    'After each run Broccoli tidies the lists and notes a scheduled task keeps for its next run. "What\'s '
    'needed": each matter\'s current state, its latest change, what is still open and the dates to watch stay; '
    'what the next run need not read again is condensed or removed, also from the last days. "By days": the '
    'days set above stay exactly as written, older text is folded into short summaries. A full copy is kept before '
    'each tidy.': (
        '定时任务每次跑完后，Broccoli 会整理它留给下一期的清单和记录。「只留要用的」：每件事只留当前状态、最近一次变化、'
        '还没有结论的事和接下来要盯的日期；下一期不需要再看的，就算是这几天的也会压缩或去掉。「按天数保留」：上面设的'
        '天数内的内容一字不改，更早的压成简短摘要。每次整理前都会先存一份完整副本。',
        '定期タスクの実行が終わるたびに、Broccoli は次の回に引き継ぐリストや記録を整理します。「必要な分だけ」：各事項の'
        '現在の状態、最新の変化、未解決の点、注目すべき日付だけを残し、次の回に読み返す必要のないものは、直近の数日分でも'
        '要約するか削除します。「日数で残す」：上で設定した日数の内容は一字も変えず、それより古い内容は短い要約にまとめます。'
        '整理の前には毎回、全体のコピーを保存します。'),
}
