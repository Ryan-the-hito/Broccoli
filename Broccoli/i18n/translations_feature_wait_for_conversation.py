# -*- coding: utf-8 -*-
"""Translations for a conversation waiting for another one's result (2026-12-17). Loaded by i18n/gen_ts.py (one
table per feature)."""

FEATURE_TRANSLATIONS = {
    'Wait for another conversation': ('等待别的对话的时间', '別の会話を待つ時間'),
    'When an answer needs what another conversation is recording or changing right now, it waits until that one '
    'is done and takes in its result. After this time it goes on with what is known so far, and says that the '
    'rest is still being recorded.': (
        '回答需要用到另一个对话正在记录或修改的内容时，会等它做完，再把它的结果算进来。超过这个时间就先用目前知道的内容继续，并说明其余的还在记录中。',
        '別の会話がいま記録・変更している内容が回答に必要なときは、その会話が終わるのを待って結果を取り入れます。この時間を過ぎたら、'
        'そのとき分かっている内容で先へ進み、残りはまだ記録中であることを伝えます。'),
    '{n} min': ('{n} 分钟', '{n} 分'),
    'Waiting for the result of “{title}”: this answer needs it': (
        '等「{title}」的结果：这个回答要用到它', '「{title}」の結果待ち：この回答に必要です'),
    '“{a}” waits for the result of “{b}”': ('「{a}」在等「{b}」的结果', '「{a}」が「{b}」の結果を待っています'),
    '“{a}” went on after waiting {s} s: “{b}” is not done yet': (
        '「{a}」等了 {s} 秒后先继续：「{b}」还没做完', '「{a}」は {s} 秒待って先へ進みました：「{b}」はまだ終わっていません'),
    '“{a}” has the result of “{b}” (waited {s} s)': (
        '「{a}」拿到了「{b}」的结果（等了 {s} 秒）', '「{a}」が「{b}」の結果を受け取りました（{s} 秒待ち）'),
    'Waiting for another conversation\'s result': ('正在等另一个对话的结果', '別の会話の結果を待っています'),
}
