# -*- coding: utf-8 -*-
"""Translations for 2026-12-08: what a step had already found is never lost (an attempt that stopped early keeps
its tool results, a check nobody could read is "not checked", a value that says a part was not found counts as
missing, a search runs several short queries). Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    'The check’s answer could not be read: asking once more.': (
        '检查的答复读不懂：再问一次。',
        'チェックの回答が読み取れませんでした。もう一度聞きます。'),
    'The check of this step could not be read: it counts as not checked, and what it may lack is looked up directly.': (
        '这一步的检查读不懂：算作"没检查"，可能缺的东西会直接去查。',
        'このステップのチェックが読み取れませんでした。「未チェック」として扱い、足りないかもしれない点を直接調べます。'),
    '; a part still missing in {n} of them': (
        '；其中 {n} 项还缺一部分',
        '；うち {n} 項目は一部がまだ不足'),
    'filled in later:': ('后来补上：', '後から補完：'),
    'a part still missing': ('还缺一部分', '一部がまだ不足'),
    'still missing:': ('还缺：', 'まだ不足：'),
    '[This attempt stopped before it finished; the {n} tool results it had already got are kept below.]': (
        '[这次尝试没做完就停了；它已经拿到的 {n} 条工具结果保留在下面。]',
        '[この試行は途中で止まりました。すでに得た {n} 件のツール結果を下に残しています。]'),
    'All of them in full: {path}': ('完整内容在：{path}', '全文：{path}'),
    'Tool results this attempt already got:': ('这次尝试已经拿到的工具结果：', 'この試行ですでに得たツール結果：'),
    'Searched {n} queries, {pages} pages each: {queries}': (
        '分 {n} 条搜索词搜，每条 {pages} 个网页：{queries}',
        '{n} 個の検索語で検索、各 {pages} ページ：{queries}'),
    '[Not checked. {shown} of {total} characters of this step’s output are shown here; the whole output is in this step’s archive.]': (
        '[没检查。这里只显示这一步输出的 {shown} / {total} 个字；完整输出在这一步的存档里。]',
        '[未チェック。このステップの出力 {total} 文字のうち {shown} 文字だけを表示しています。全文はこのステップのアーカイブにあります。]'),
}
