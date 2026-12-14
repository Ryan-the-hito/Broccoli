# -*- coding: utf-8 -*-
"""Translations for the 2026-12-10 change: Settings › Models › Profiles — every model profile in one
table, edited in place, with Test / Test all (results kept per Mac) and the create_profile_test tool.
Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    'Every model profile in one place: test whether each still works from this Mac, change, copy, delete them or choose the one in use. The settings under the table decide how the conversation runs, for all profiles alike.': (
        '所有模型配置都在这里：测试每个配置在这台 Mac 上还能不能用，也可以修改、复制、删除，或选一个作为正在使用的配置。表格下面的设置决定这段对话怎么运行，对所有配置都一样。',
        'すべてのモデルプロファイルがここに：この Mac からまだ使えるかテストし、変更・複製・削除、または使用中のプロファイルに設定できます。表の下の設定は、どのプロファイルにも共通で、会話の進め方を決めます。'),
    # 2026-12-13: the page moved to General 1, and its Use button
    'Use': ('使用', '使う'),
    'Use this profile for conversations': ('用这个配置进行对话', 'このプロファイルで会話する'),
    'In use for conversations': ('对话正在用这个配置', '会話で使用中'),
    # The page
    'Profiles': ('配置', 'プロファイル'),
    'Every model profile in one place: test whether each still works from this Mac, and change, copy or delete them.': (
        '所有模型配置都在这里：测试每个配置在这台 Mac 上还能不能用，也可以修改、复制或删除。',
        'すべてのモデルプロファイルをここで管理：この Mac からまだ使えるかテストし、変更・複製・削除できます。'),
    'Profile': ('配置', 'プロファイル'),
    'Test all': ('全部测试', 'すべてテスト'),
    'Test sends a chat model one short question (a few tokens) and an embedding model one word; a picture or sound model is only looked up on its server. Each Mac keeps its own results. A change here is saved at once, and a new name follows the profile wherever it is picked.': (
        '测试时给聊天模型发一个很短的问题（几个 token），给向量模型发一个词；图片或声音模型只在它的服务器上查一下有没有。'
        '每台 Mac 各自保存测试结果。这里的修改会马上保存；改了名称，所有选了这个配置的地方都会跟着改。',
        'テストでは、チャットモデルには短い質問を 1 つ（数トークン）、埋め込みモデルには 1 語だけ送ります。'
        '画像や音声のモデルはサーバーにあるかを確認するだけです。結果は Mac ごとに保存されます。'
        'ここでの変更はすぐに保存され、名前を変えると、このプロファイルを選んでいる場所もすべて新しい名前になります。'),
    # Status cell (keep short: the column is narrow)
    'Not tested': ('未测试', '未テスト'),
    '✓ Answers': ('✓ 能回答', '✓ 応答あり'),
    '✓ Gives vectors': ('✓ 能出向量', '✓ ベクトルあり'),
    '✓ Ready': ('✓ 就绪', '✓ 準備完了'),
    '✓ Model found': ('✓ 找到模型', '✓ モデルあり'),
    'Not used at this location': ('此位置不使用', 'この場所では使わない'),
    'Cannot check without using it': ('不真用就查不了', '使わずには確認不可'),
    '{n} d ago': ('{n} 天前', '{n} 日前'),
    # Reasons
    'No answer in {n} s': ('{n} 秒内没回答', '{n} 秒以内に応答なし'),
    'Key not accepted': ('密钥不被接受', 'キーが通らない'),
    'Out of credit or usage': ('余额或用量用完', '残高・利用枠切れ'),
    'Too many requests': ('请求太频繁', 'リクエスト過多'),
    'Model not found': ('找不到模型', 'モデルなし'),
    'Cannot connect': ('连不上', '接続できない'),
    'Server error': ('服务器出错', 'サーバーエラー'),
    'Not ready on this Mac': ('这台 Mac 上没准备好', 'この Mac で未準備'),
    'Failed': ('失败', '失敗'),
    # Hover text
    'Test sends one short request to see whether this profile still works here.': (
        '测试会发一个很短的请求，看这个配置在这里还能不能用。',
        'テストでは短いリクエストを 1 つ送り、このプロファイルがここでまだ使えるかを確認します。'),
    'Tested {when}.': ('测试时间：{when}。', 'テスト日時：{when}。'),
    'Models by location keeps it from being used here, so nothing was sent.': (
        '设置 → 模型 → 按位置屏蔽模型 不让它在这里用，所以什么都没发。',
        '設定 → モデル → 場所別のモデル制限 でここでは使わないことになっているため、何も送っていません。'),
    'This server does not list its models, and a real test would make a picture or a sound.': (
        '这个服务器不列出自己的模型，真测一次又会生成一张图或一段声音。',
        'このサーバーはモデル一覧を出さず、実際にテストすると画像や音声が作られてしまいます。'),
    # Editing
    'A profile needs a name.': ('配置要有名称。', 'プロファイルには名前が必要です。'),
    'Another profile already has this name.': ('已经有别的配置叫这个名称。', 'この名前はほかのプロファイルで使われています。'),
    'At least one profile has to stay.': ('至少要留一个配置。', 'プロファイルは少なくとも 1 つ残す必要があります。'),
    'Delete profiles': ('删除配置', 'プロファイルを削除'),
    'Delete {names}? Where a setting picks them, its next choice is used instead.': (
        '删除 {names}？选了它们的设置会改用下一个选项。',
        '{names} を削除しますか？これを選んでいる設定では、次の候補が代わりに使われます。'),
}
