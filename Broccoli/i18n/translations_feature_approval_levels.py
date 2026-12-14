# -*- coding: utf-8 -*-
"""Translations for 2026-12-12: the approval levels as one table (Ask me / Auto / All auto, style book 5.7.22)
and Settings › General › Run to the end with its example (5.7.23; "Autonomous mode" renamed).
Loaded by i18n/gen_ts.py (one table per feature); the other ten languages are in i18n/languages/<code>.json."""

FEATURE_TRANSLATIONS = {
    'Ask me': (
        '每次问我',
        '毎回確認'),
    'All auto': (
        '全部自动',
        'すべて自動'),
    'Action': (
        '动作',
        '操作'),
    'Does it': (
        '自己做',
        '実行する'),
    'Asks you': (
        '问你',
        '確認する'),
    'Ordinary changes': (
        '普通的改动',
        '通常の変更'),
    'Clicks and typing': (
        '点击和打字',
        'クリックと入力'),
    'Admin rights (sudo)': (
        '管理员权限（sudo）',
        '管理者権限（sudo）'),
    'Disks, system files': (
        '抹盘、系统文件',
        'ディスク・システム'),
    'Sending out, paying': (
        '往外发、付款',
        '外部送信・支払い'),
    'Too big to copy': (
        '太大、备份不下',
        'バックアップ不可'),
    'Review unsure, failed': (
        '审核没通过或没答出来',
        '審査が不確か・失敗'),
    'Word / PPT scripts': (
        '改 Word / PPT 的脚本',
        'Word / PPT スクリプト'),
    'Every action that changes something waits for your click.': (
        '每个会改东西的动作都等你点。',
        '何かを変える操作はすべて、あなたのクリックを待ちます。'),
    'What the review finds fine is copied first and then done without asking; the rows marked "Asks you" still wait for your click.': (
        '审核觉得没问题的，先备份再自己做，不再问你；写着"问你"的那几行仍然等你点。',
        '審査で問題なしとされたものは、先にコピーしてから確認なしで実行します。「確認する」の行は引き続きクリックを待ちます。'),
    'Nothing waits for you: every action is done at once, sudo, sending and payments too. What can be copied is copied first, and the review still sends a clearly wrong approach back to the model.': (
        '什么都不等你：每个动作都直接做，sudo、往外发、付款也一样。能备份的先备份，审核仍会把明显不对的做法退回给模型。',
        '何もあなたを待ちません：sudo、外部への送信、支払いも含めて、すべての操作をすぐに実行します。コピーできるものは先にコピーし、明らかに間違ったやり方は審査がモデルに差し戻します。'),
    'Normal conversation': (
        '普通对话',
        '通常の会話'),
    'Run to the end': (
        '一直做到完成',
        '完了まで続ける'),
    'Get the virtual machine back online': (
        '修好虚拟机断网',
        '仮想マシンのネット接続を直して'),
    'Run this command in Terminal and send me what it prints.': (
        '请在终端里跑这条命令，把结果发给我。',
        'ターミナルでこのコマンドを実行して、出力を送ってください。'),
    'Stops and waits for you': (
        '停下，等你回话',
        '止まって、あなたの返事を待つ'),
    'Round 1: checked the network settings and the proxy.': (
        '第 1 轮：查了网络设置和代理。',
        '第 1 ラウンド：ネットワーク設定とプロキシを確認。'),
    'Check: not fixed yet → another round': (
        '检查：还没好 → 再来一轮',
        '確認：まだ直っていない → もう 1 ラウンド'),
    'Round 2: turned the proxy off and connected again.': (
        '第 2 轮：关掉代理，重新连上了。',
        '第 2 ラウンド：プロキシを切って、つなぎ直した。'),
    'Check: fixed ✓': (
        '检查：已修好 ✓',
        '確認：直った ✓'),
    'Done. The commands that checked it and what they printed are attached.': (
        '做完了，附上检查用的命令和输出。',
        '完了。確認に使ったコマンドと出力を添付します。'),
    'Which actions wait for your click, and which Broccoli does by itself after a backup.': (
        '哪些动作要等你点，哪些由 Broccoli 先备份再自己做。',
        'どの操作があなたのクリックを待ち、どれを Broccoli がバックアップ後に自分で行うか。'),
    'Let a conversation keep going, round after round, until what you asked for is done.': (
        '让对话一轮接一轮地做下去，直到你要的做完为止。',
        '依頼したことが終わるまで、会話がラウンドを重ねて続けます。'),
    'Run every conversation to the end': (
        '所有对话都一直做到完成',
        'すべての会話を完了まで続ける'),
    'Run to the end carries a request through by itself: it plans, does the steps, checks the result against what you asked for, and goes another round until it is done. Its actions are approved as in the Auto column, after a backup, even when the approval table is on Ask me.': (
        '一直做到完成会自己把请求做到底：自己规划、执行步骤、按你的要求核对结果，没做完就再来一轮。它的动作按"自动"那一列批准（先备份），即使批准表选的是"每次问我"。',
        '完了まで続けると、依頼を自分でやり遂げます：計画し、手順を実行し、依頼内容と照らして結果を確認し、終わるまで次のラウンドに進みます。承認表が「毎回確認」でも、操作は「自動」の列のとおり（バックアップ後に）承認されます。'),
    'It stops and lets you know only when it needs you: a password, a payment, something done by hand, or an action the approval table marks "Asks you" (on All auto, not even then). Your next message carries on with the same task.': (
        '只有需要你的时候才停下并通知你：要密码、要付款、要你亲手做的事，或者批准表里写着"问你"的动作（选了"全部自动"时这个也不停）。你回复后接着做同一个任务。',
        'あなたが必要なときだけ止まって知らせます：パスワード、支払い、手作業が要ること、または承認表で「確認する」となっている操作（「すべて自動」ならそれでも止まりません）。返信すると同じタスクを続けます。'),
    'At most {rounds} rounds, {minutes} minutes and {steps} steps for one request; then it stops and reports what is done and what is not.': (
        '一个请求最多 {rounds} 轮、{minutes} 分钟、{steps} 步；到了就停下，报告做完了什么、还差什么。',
        '1 つの依頼につき最大 {rounds} ラウンド・{minutes} 分・{steps} ステップ。上限に達すると止まり、できたこととまだのことを報告します。'),
    "A group's setting or a conversation's own switch (right-click its tag) wins over this one. Requests from your iPhone or another Mac run to the end only when their conversation or group is switched on here.": (
        '分组的设置或对话自己的开关（右键点它的标签）优先于这里。从 iPhone 或别的 Mac 发来的请求，只有在这台 Mac 上为它的对话或分组打开时才会一直做到完成。',
        'グループの設定や会話ごとのスイッチ（タグを右クリック）がこちらより優先されます。iPhone や別の Mac からの依頼は、この Mac でその会話かグループをオンにしたときだけ完了まで続けます。'),
    'Run to the end, round {n}: planning the next steps': (
        '一直做到完成 · 第 {n} 轮：正在规划下一步',
        '完了まで続ける・第 {n} ラウンド：次の手順を計画中'),
    "Run this group's conversations to the end": (
        '本组对话都一直做到完成',
        'このグループの会話を完了まで続ける'),
    "Each request is carried through by itself, round after round, until it is done (Settings › General › Run to the end shows how). Actions are approved after a backup; it stops only for what needs you, such as a password. A conversation's own switch (right-click its tag) wins over this.": (
        '每个请求都会自己一轮接一轮地做，直到做完（设置 › 通用 › 一直做到完成 里有示例）。动作先备份再批准；只有需要你的时候（比如输入密码）才停下。对话自己的开关（右键点它的标签）优先于这里。',
        '各依頼はラウンドを重ねて、終わるまで自分で進めます（設定 › 一般 › 完了まで続ける に例があります）。操作はバックアップ後に承認され、パスワードなどあなたが必要なときだけ止まります。会話ごとのスイッチ（タグを右クリック）がこちらより優先されます。'),
    "The files the review names are copied into the backup folder first, one folder per conversation (manifest.json says where each came from); on Ask me, after you click Allow. Clicks, typing and what is sent elsewhere cannot be copied: every review is a line in the conversation's log.jsonl. Tasks from your iPhone or another Mac are handled the same way.": (
        '审核列出的文件会先复制到备份文件夹，每段对话一个文件夹（manifest.json 写着每个文件原来在哪）；选"每次问我"时，在你点"允许"之后才复制。点击、输入和发到别处的东西无法复制：每次审核都会记进这段对话的 log.jsonl。从 iPhone 或别的 Mac 发来的任务也一样处理。',
        '審査が挙げたファイルは、まずバックアップフォルダにコピーします（会話ごとに 1 フォルダ。manifest.json に元の場所が書かれています）。「毎回確認」のときは「許可」を押した後にコピーします。クリック、入力、外部に送るものはコピーできません。審査はすべて会話の log.jsonl に 1 行ずつ記録されます。iPhone や別の Mac から届いたタスクも同じように扱います。'),
}

# passed to _tr() through a variable (APPROVAL_LEVEL_TITLES / _ROWS / _CAPTIONS, RUN_TO_END_EXAMPLE)
FEATURE_EXTRA_SOURCE_STRINGS = [
    'Ask me',
    'Auto',
    'All auto',
    'Ordinary changes',
    'Clicks and typing',
    'Admin rights (sudo)',
    'Disks, system files',
    'Sending out, paying',
    'Too big to copy',
    'Review unsure, failed',
    'Word / PPT scripts',
    'Every action that changes something waits for your click.',
    'What the review finds fine is copied first and then done without asking; the rows marked "Asks you" still wait for your click.',
    'Nothing waits for you: every action is done at once, sudo, sending and payments too. What can be copied is copied first, and the review still sends a clearly wrong approach back to the model.',
    'Normal conversation',
    'Run to the end',
    'Get the virtual machine back online',
    'Run this command in Terminal and send me what it prints.',
    'Stops and waits for you',
    'Round 1: checked the network settings and the proxy.',
    'Check: not fixed yet → another round',
    'Round 2: turned the proxy off and connected again.',
    'Check: fixed ✓',
    'Done. The commands that checked it and what they printed are attached.',
]
