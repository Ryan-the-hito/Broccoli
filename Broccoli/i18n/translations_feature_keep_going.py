# -*- coding: utf-8 -*-
"""Translations for the 2026-12-05 change: the answer (and every step) keeps working until what was asked for
is done — the status lines while Broccoli checks and goes on. Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    'Checking that what was asked for is done': ('正在检查要的东西是不是都做完了', '頼まれたことが全部できているか確認しています'),
    'Not done yet — keeps going: {missing}': ('还没做完，接着做：{missing}', 'まだ終わっていないので続けます：{missing}'),
    'part of what was asked for': ('要的东西还有一部分', '頼まれたことの一部'),
    # 2026-12-10: an answer much shorter than what the model had written is asked for in full once more; a task's
    # answer that left out most of its result is asked for in the conversation (the visible question)
    'Writing the whole answer again': ('正在重新写出完整回答', '回答全体を書き直しています'),
    'The answer above left out most of the result. Write the whole result in the answer itself, in full.': (
        '上面的回答漏掉了大部分结果。请把完整结果直接写在回答里，一节都不能少。',
        '上の回答には結果の大部分が抜けています。結果全体を、回答そのものに省略せずに書いてください。'),
    # the mail of a task's run whose answer still lacks most of the result after it was asked for once more
    'This answer has only {have} of the {total} sections of this task’s result, although Broccoli asked once more '
    'for all of it.': (
        '这份回答只有这个任务结果 {total} 节中的 {have} 节，Broccoli 已经再要求过一次完整内容。',
        'この回答には、このタスクの結果 {total} 節のうち {have} 節しかありません。Broccoli はもう一度全体を求めました。'),
}
