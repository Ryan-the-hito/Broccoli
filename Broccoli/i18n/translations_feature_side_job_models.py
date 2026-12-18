# -*- coding: utf-8 -*-
"""Translations for Settings › Models › Side-job models and when the background vision rests (2026-12-17). Loaded by
i18n/gen_ts.py (one table per feature). The row names and what they cover are shown through a variable
(SIDE_JOB_ROWS): FEATURE_EXTRA_SOURCE_STRINGS."""

FEATURE_EXTRA_SOURCE_STRINGS = [
    # SIDE_JOB_ROWS — Settings › Models › Side-job models (_tr(name), _tr(what))
    'Voice', 'Screen vision', 'Names and next question', 'Translation', 'Memory and summaries', 'Reports and formats',
    'Editor and screenshots', 'External answers', 'Computer Use rules',
    'Tidying up what was heard, and translating it while you speak.',
    'The look at the screen in the background (Settings › General › Background vision).',
    'Naming conversations, and the next question suggested after an answer.',
    'Translating selected text, a screenshot or a PDF page.',
    'Conversation summaries, shortening long earlier messages, the daily memory, the Wiki, the weekly tidy, learning '
    'from your edits, online memory.',
    'Task reports, an answer written again in its task\'s format, Task Capsules.',
    'The AI in the editor (finding bugs, diagrams, explaining, revising), the screenshot deep dig, Apple Notes export.',
    'Tidying up an answer taken from a web page (@ ChatGPT, Gemini and the like): page clutter out, the layout put right, '
    'the content unchanged.',
    'Turning each experience rule of Computer Use (Settings › General › Computer Use experience rules) into the steps it '
    'follows.',
    # the review's row, moved here from Settings › Automatic approval (its translations are the ones it had there)
    'Review model',
    'Reviews every command first, switch on or off: should it be done this way, how risky, what exactly it changes. '
    'The approval window shows its explanation. Automatic: the planner\'s model, or a chat model other than the one '
    'that wrote the command.',
]

FEATURE_TRANSLATIONS = {
    'Side-job models': ('附带任务的模型', '付随タスクのモデル'),
    "The models of what Broccoli does on the side. Nothing chosen = Default chat's model, the one that answers.": (
        'Broccoli 顺手做的那些事各用哪个模型。没选 = 用默认聊天的模型，也就是回答问题的那个。',
        'Broccoli がついでに行う処理に使うモデル。未選択＝既定のチャットのモデル（回答するモデル）。'),
    'The model that reviews every command is chosen in Settings › Models › Side-job models › Review model.': (
        '审核每条命令的模型在 设置 › 模型 › 附带任务的模型 › 审核模型 里选。',
        'すべてのコマンドを審査するモデルは 設定 › モデル › 付随タスクのモデル › 審査モデル で選びます。'),
    'Model: {name} — chosen in Settings › Models › Side-job models › Screen vision.': (
        '模型：{name} —— 在 设置 › 模型 › 附带任务的模型 › 屏幕视觉 里选。',
        'モデル：{name} — 設定 › モデル › 付随タスクのモデル › 画面認識 で選びます。'),
    'Every day, do not look from': ('每天不看的时间：从', '毎日見ない時間：'),
    'to': ('到', '〜'),
    'Stop when not in use for': ('多久没用就停下：', '使っていない時間がこれを超えたら停止：'),
    'No mouse movement and no typing for that long. It looks again as soon as you are back.': (
        '鼠标没动、也没打字超过这么久。你一回来就接着看。',
        'マウスもキーボードもこの時間使われていない状態。戻るとすぐにまた見始めます。'),
    'Stop while the screen is locked or asleep': ('锁屏或屏幕睡眠时停下', '画面のロック中・スリープ中は停止'),
    'Do not send a picture that is almost the same as the last one': (
        '和上一张几乎一样的画面不再发送', '前回とほぼ同じ画面は送らない'),
    'Add what is on the screen to a question only if seen within': (
        '只把这段时间内看到的屏幕内容加进提问：', 'この時間内に見た画面の内容だけを質問に添える：'),
    'Never less than two looks. A screen that did not change counts as seen again.': (
        '至少是两次查看的间隔。画面没变也算刚看过。',
        '最短でも 2 回分の間隔です。変わっていない画面も見直したものとして扱います。'),
    'Hour': ('时', '時'),
    'Minute': ('分', '分'),
    'Voice': ('语音', '音声'),
    'Screen vision': ('屏幕视觉', '画面認識'),
    'Names and next question': ('起名和下一个问题', '名前と次の質問'),
    'Translation': ('翻译', '翻訳'),
    'Memory and summaries': ('记忆和摘要', '記憶と要約'),
    'Reports and formats': ('汇报和格式', 'レポートと形式'),
    'Editor and screenshots': ('编辑器和截图', 'エディタとスクリーンショット'),
    'Tidying up what was heard, and translating it while you speak.': (
        '整理听写出来的文字，以及说话时的同步翻译。', '聞き取った文字の整理と、話している間の翻訳。'),
    'The look at the screen in the background (Settings › General › Background vision).': (
        '在后台看屏幕（设置 › 通用 › 后台视觉）。',
        'バックグラウンドでの画面の確認（設定 › 一般 › バックグラウンドビジョン）。'),
    'Naming conversations, and the next question suggested after an answer.': (
        '给对话起名，以及回答后推荐的下一个问题。', '会話の名前付けと、回答後に提案する次の質問。'),
    'Translating selected text, a screenshot or a PDF page.': (
        '翻译选中的文字、截图或 PDF 页面。', '選択したテキスト、スクリーンショット、PDF ページの翻訳。'),
    'Conversation summaries, shortening long earlier messages, the daily memory, the Wiki, the weekly tidy, learning '
    'from your edits, online memory.': (
        '对话摘要、压缩较早的长消息、每日记忆、Wiki、每周整理、从你的修改中学习、在线记忆。',
        '会話の要約、以前の長いメッセージの短縮、毎日の記憶、Wiki、毎週の整理、あなたの編集からの学習、オンライン記憶。'),
    'Task reports, an answer written again in its task\'s format, Task Capsules.': (
        '任务汇报、按任务格式重写的回答、Task Capsule。', 'タスクのレポート、タスクの形式で書き直す回答、Task Capsule。'),
    'The AI in the editor (finding bugs, diagrams, explaining, revising), the screenshot deep dig, Apple Notes export.': (
        '编辑器里的 AI（找错、画图、解释、修改）、截图深挖、导出到备忘录。',
        'エディタの AI（バグ探し、図、説明、修正）、スクリーンショットの深掘り、メモへの書き出し。'),
    # 691: two more rows (Ryan 「外部回答的清理、电脑操作经验规则的整理 這個放進設置吧」)
    'External answers': ('外部回答', '外部の回答'),
    'Computer Use rules': ('Computer Use 规则', 'Computer Use のルール'),
    'Tidying up an answer taken from a web page (@ ChatGPT, Gemini and the like): page clutter out, the layout put right, '
    'the content unchanged.': (
        '整理从网页上取回的回答（@ ChatGPT、Gemini 等）：去掉网页上的杂字、理顺排版，内容不变。',
        'Web ページから取得した回答の整理（@ ChatGPT、Gemini など）：ページの余計な文字を除き、レイアウトを整え、内容は変えない。'),
    'Turning each experience rule of Computer Use (Settings › General › Computer Use experience rules) into the steps it '
    'follows.': (
        '把 Computer Use 的每条经验规则（设置 › 通用 › Computer Use 经验规则）变成它照着做的步骤。',
        'Computer Use の各経験ルール（設定 › 一般 › Computer Use 経験ルール）を、従う手順に変換する。'),
}
