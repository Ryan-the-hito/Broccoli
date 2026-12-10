# -*- coding: utf-8 -*-
"""Translations for 2026-12-04: what became of an AI edit is said in the conversation, under the answer
(written / not written), and an edit of a file that is no longer in the editor is written on the file itself.
Loaded by i18n/gen_ts.py."""

FEATURE_TRANSLATIONS = {
    '“{name}” was changed as proposed and saved. A copy of the file as it was before is kept.': (
        '“{name}”已按上面的修改写入并保存，改之前的文件留了备份。',
        '「{name}」は提案どおりに変更して保存しました。変更前のファイルは控えを残してあります。'),
    '“{name}” has unsaved changes in the editor, so the AI’s change was not applied. Open the file in the '
    'editor, save it and send your request again.': (
        '“{name}”在编辑器里有还没保存的改动，所以 AI 的修改没有写入。请在编辑器里打开这个文件并保存，再发一次请求。',
        '「{name}」にはエディタでまだ保存していない変更があるため、AI の変更は書き込みませんでした。'
        'エディタでこのファイルを開いて保存し、もう一度依頼してください。'),
}
