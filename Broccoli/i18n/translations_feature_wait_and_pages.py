# -*- coding: utf-8 -*-
"""Translations for the limit on waiting for the conversation's summary and for the browser page tool (2026-12-14).
Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    'Wait for the summary': ('等待摘要更新', '要約の更新を待つ時間'),
    'Before a question is answered, a model brings the summary of the conversation up to date. When that takes '
    'longer than this, the question goes on with the summary as it was; the update is finished in the '
    'background.': (
        '回答问题之前，会先让模型更新这段对话的摘要。超过这个时间还没更新好，就先用原来的摘要继续，更新在后台做完。',
        '質問に答える前に、モデルがこの会話の要約を更新します。この時間を過ぎても終わらないときは、元の要約のまま先へ進み、'
        '更新はバックグラウンドで続けます。'),
    'Using a page in Chrome': ('在 Chrome 里使用网页', 'Chrome でページを操作中'),
    'Off in General › Browser Use': ('已在 通用 › Browser Use 里关闭', '一般 › Browser Use でオフ'),
}
FEATURE_EXTRA_SOURCE_STRINGS = ['Off in General › Browser Use']
