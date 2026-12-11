# -*- coding: utf-8 -*-
"""Translations for the 2026-12-10 change: Settings › Prompts › Tools — every tool the models can use in one table, a
switch for each, and the tools in the "/" list of the prompt box.
Loaded by i18n/gen_ts.py (one table per feature). FEATURE_EXTRA_SOURCE_STRINGS: words the program shows through
_tr(variable) (the Kind column, where else a tool is off, when a model gets it)."""

FEATURE_TRANSLATIONS = {
    'Every tool the models can use: switch one off, or show them in the "/" list.': (
        '模型能用的所有工具：可以单独关掉某一个，也可以让它们出现在"/"列表里。',
        'モデルが使えるすべてのツール：個別にオフにしたり、「/」リストに表示したりできます。'),
    'Show tools in the "/" list': ('在"/"列表里显示工具', '「/」リストにツールを表示'),
    'Pick a tool there and the paragraph you write after it is done with that tool; the model fills in what the tool '
    'needs.': (
        '在那里选一个工具，你在它后面写的这一段就会用这个工具来做；工具需要的参数由模型填写。',
        'そこでツールを選ぶと、その後に書いた段落はそのツールで行われます。ツールに必要な内容はモデルが埋めます。'),
    'Search tools': ('搜索工具', 'ツールを検索'),
    'Provided by': ('来自', '提供元'),
    'What it does': ('做什么', 'できること'),
    'A tool switched off here is given to no model of Broccoli — not the answer, not a step, not a request from your '
    'iPhone or a scheduled task — and the tools of the apps and Broccoli\'s own are hidden from other AI apps that use '
    'them through MCP. A grey row is off somewhere else; picked, it says where. Each change is saved at once.': (
        '在这里关掉的工具，Broccoli 的任何模型都拿不到——回答、每个步骤、iPhone 发来的请求、定时任务都一样；各 App 的工具和 '
        'Broccoli 自己的工具，其他 AI App 通过 MCP 也看不到。灰色的行是在别处关掉的，选中它会写明是哪里。每次改动都会马上保存。',
        'ここでオフにしたツールは Broccoli のどのモデルにも渡されません（回答、各ステップ、iPhone からの依頼、スケジュールされた'
        'タスクも同じ）。各 App のツールと Broccoli 自身のツールは、MCP で使うほかの AI App からも見えなくなります。灰色の行は'
        '別の場所でオフになっています。選ぶとどこかが表示されます。変更はすぐに保存されます。'),
    'Listing the tools…': ('正在列出工具…', 'ツールを一覧にしています…'),
    '{count} tools · {off} switched off here': ('{count} 个工具 · 这里关掉了 {off} 个', 'ツール {count} 個 · ここでオフ {off} 個'),
    'Asking the outside services…': ('正在询问外部服务…', '外部サービスに問い合わせ中…'),
    'Switched off here': ('已在这里关掉', 'ここでオフにしています'),
    'What it takes:': ('需要的参数：', '受け取る内容：'),
    '* needed': ('* 必填', '* 必須'),
    # shown through _tr(variable): FEATURE_EXTRA_SOURCE_STRINGS
    'Reads': ('只读', '読むだけ'),
    'Changes': ('会改', '変更する'),
    'Deletes': ('会删', '削除できる'),
    'Off: the terminal cannot be used': ('已关闭：终端用不了', 'オフ：ターミナルが使えません'),
    'In Agent mode': ('在 Agent 模式下', 'Agent モードで'),
    'While a file is open in the Editor': ('编辑器里开着文件时', 'エディタでファイルを開いているとき'),
    'While an Office file is open in the Editor': ('编辑器里开着 Office 文件时', 'エディタで Office ファイルを開いているとき'),
    'In a conversation of a group that has folders': ('在绑定了文件夹的分组的对话里', 'フォルダのあるグループの会話で'),
    'In a conversation of a group that has other conversations': ('在还有别的对话的分组的对话里', 'ほかの会話もあるグループの会話で'),
    'Off in General › Code execution': ('已在 通用 › 代码执行 里关闭', '一般 › コード実行 でオフ'),
    'When a skill is on in Prompts › Skills': ('提示词 › 技能 里有开着的技能时', 'プロンプト › スキル でスキルがオンのとき'),
    'After steps have run in the conversation': ('对话里跑过步骤之后', '会話でステップが実行された後'),
    'When a task can ask you': ('任务可以问你的时候', 'タスクがあなたに質問できるとき'),
    'Off: no model is set for it in Models › Model roles': (
        '已关闭：模型 › 模型分工 里没给它设模型', 'オフ：モデル › モデルの役割 でモデルが設定されていません'),
    'Off in General › External context & MCP': ('已在 通用 › 外部上下文与 MCP 里关闭', '一般 › 外部コンテキストと MCP でオフ'),
    'This app is off in General › External context & MCP': (
        '这个 App 已在 通用 › 外部上下文与 MCP 里关闭', 'この App は 一般 › 外部コンテキストと MCP でオフ'),
}

FEATURE_EXTRA_SOURCE_STRINGS = [
    'Reads', 'Changes', 'Deletes',
    'Off: the terminal cannot be used', 'In Agent mode', 'While a file is open in the Editor',
    'While an Office file is open in the Editor', 'In a conversation of a group that has folders',
    'In a conversation of a group that has other conversations', 'Off in General › Code execution',
    'When a skill is on in Prompts › Skills', 'After steps have run in the conversation', 'When a task can ask you',
    'Off: no model is set for it in Models › Model roles', 'Off in General › External context & MCP',
    'This app is off in General › External context & MCP',
]
