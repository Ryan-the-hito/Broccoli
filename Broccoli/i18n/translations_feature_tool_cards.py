# -*- coding: utf-8 -*-
"""Translations for the tool calls shown in the conversation's cards and for Browser Use moving on to the next
model when a model's answers cannot be read (2026-12-14; style book 5.7.24).
Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    # a tool call's card: its kind, where a command runs, how it came back
    'Reading a web page': ('读取网页', 'ウェブページを読み込み中'),
    'in {folder}': ('在 {folder}', '{folder} で'),
    'exit code {n}': ('退出码 {n}', '終了コード {n}'),
    'no output': ('没有输出', '出力なし'),
    # Browser Use: the model answered, but not in a form that could be used
    'The answers of {model} could not be read — switching to {next}': (
        '{model} 的回答读不出来 — 换成 {next}', '{model} の回答を読み取れません — {next} に切り替えます'),
}
