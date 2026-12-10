# -*- coding: utf-8 -*-
"""Translations for the 2026-12-09 change: one reasoning effort for a whole conversation / group (🧠 Models ›
By capability, top row), what each step really ran with ("· last High", the plan panel's "High (model refuses
it)"), and the new model test (accepted = sent). Plan: editor_handoff/PLAN_20261209_对话统一思考强度.md.
Loaded by i18n/gen_ts.py; the other ten languages are in i18n/languages/."""

FEATURE_TRANSLATIONS = {
    'Tested: the model accepts it': ('测过：模型接受这个参数', 'テスト済み：モデルが受け付けます'),
    'Tested: the server refuses it': ('测过：服务器拒绝这个参数', 'テスト済み：サーバーが拒否します'),
    'Tested again the next time the model is used': ('下次用到这个模型时重新测', '次にこのモデルを使うときに再テストします'),
    '{level} (model refuses it)': ('{level}（模型不收）', '{level}（モデルが非対応）'),
    '{level} (model not tested yet)': ('{level}（模型还没测）', '{level}（モデル未テスト）'),
    '{level} (off for this model)': ('{level}（这个模型已关）', '{level}（このモデルではオフ）'),
    '{level} (not used by this step)': ('{level}（这一步用不上）', '{level}（このステップでは不使用）'),
    'Follow default: {value}': ('跟随默认：{value}', '既定に従う：{value}'),
    'One effort for every step and the final answer of this group’s conversations. The planner keeps its own '
    '(Planner / Router). High makes every step think longer and use more.': (
        '这个分组里所有对话的每一步和最终回答都用这一档。规划器用自己那一档（Planner / Router）。'
        '选「高」会让每一步都想得更久、用得更多。',
        'このグループの会話のすべてのステップと最終回答にこの強さを使います。プランナーは自分の設定'
        '（Planner / Router）を使います。「高」にすると各ステップがより長く考え、より多く使います。'),
    'One effort for every step and the final answer of this conversation. The planner keeps its own '
    '(Planner / Router). High makes every step think longer and use more.': (
        '这个对话的每一步和最终回答都用这一档。规划器用自己那一档（Planner / Router）。'
        '选「高」会让每一步都想得更久、用得更多。',
        'この会話のすべてのステップと最終回答にこの強さを使います。プランナーは自分の設定'
        '（Planner / Router）を使います。「高」にすると各ステップがより長く考え、より多く使います。'),
    'Follow conversation: {value}': ('跟随对话：{value}', '会話に従う：{value}'),
    '{follow} · last {level}': ('{follow} · 上次 {level}', '{follow} · 前回 {level}'),
    'last {level}': ('上次 {level}', '前回 {level}'),
    'The latest answer ran this step with: {level}': ('最近一轮回答里这一步用的是：{level}',
                                                      '直近の回答でこのステップに使われた強さ：{level}'),
}
