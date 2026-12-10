# -*- coding: utf-8 -*-
"""Translations for the 2026-12-05 change: the downloadable local models are MLX models from Hugging
Face — the "Search models…" button of Settings › Models › Local models, its small window, and what
a download can say. Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    # the page
    'Search models…': ('搜索模型…', 'モデルを検索…'),
    'A downloaded speech model listens instead of the one built into macOS when its profile comes '
    'first in the “Speech to text” row of the Model roles page; a downloaded chat model is chosen on '
    'that page like any other. Downloads come from Hugging Face (MLX models) and can be stopped and '
    'gone on with later.': (
        '下载的语音模型，只要它的配置排在“模型分工”页“语音转文字”那一行的第一个，就由它代替 macOS 自带的来听；'
        '下载的对话模型和别的配置一样在那一页里选。模型从 Hugging Face 下载（MLX 格式），可以中途停下、以后接着下。',
        'ダウンロードした音声モデルは、そのプロファイルが「モデルの役割」ページの「音声文字起こし」行の先頭にあるとき、'
        'macOS 内蔵のものに代わって聞き取ります。ダウンロードしたチャットモデルは、ほかと同じようにそのページで選びます。'
        'モデルは Hugging Face（MLX 形式）からダウンロードされ、途中で止めて、あとで続きから再開できます。'),
    'Delete “{name}” from this Mac? Its profile is removed too. It can be found and downloaded again.': (
        '把“{name}”从这台 Mac 上删除？它的配置也会一起删掉。以后可以再搜索、重新下载。',
        '「{name}」をこの Mac から削除しますか？プロファイルも一緒に削除されます。あとでまた検索してダウンロードできます。'),
    # the window
    'Search models': ('搜索模型', 'モデルを検索'),
    'Models from Hugging Face that can run on this Mac: chat models and speech-to-text models in MLX form. '
    'Type words, or paste a model’s address.': (
        '能在这台 Mac 上运行的 Hugging Face 模型：MLX 格式的对话模型和语音转文字模型。输入关键词，或粘贴模型的地址。',
        'この Mac で動かせる Hugging Face のモデル：MLX 形式のチャットモデルと音声文字起こしモデル。'
        'キーワードを入力するか、モデルのアドレスを貼り付けてください。'),
    'Words, or a model’s address': ('关键词，或模型的地址', 'キーワード、またはモデルのアドレス'),
    'All kinds': ('所有类型', 'すべての種類'),
    'By': ('发布者', '公開者'),
    'Downloads': ('下载次数', 'ダウンロード数'),
    'Open page': ('打开网页', 'ページを開く'),
    'Searching Hugging Face…': ('正在搜索 Hugging Face…', 'Hugging Face を検索中…'),
    '{count} models, the most downloaded first.': ('{count} 个模型，下载次数多的排在前面。', '{count} 件のモデル（ダウンロード数の多い順）。'),
    'No model that can run here matches.': ('没有能在这台 Mac 上运行的模型符合。', 'この Mac で動かせるモデルは見つかりませんでした。'),
    'This Mac cannot run downloaded models (they need Apple silicon).': (
        '这台 Mac 不能运行下载的模型（需要 Apple 芯片）。', 'この Mac ではダウンロードしたモデルを動かせません（Apple シリコンが必要です）。'),
    '“{name}” is on this Mac already.': ('“{name}”已经在这台 Mac 上了。', '「{name}」はすでにこの Mac にあります。'),
    '“{name}” is being downloaded: its progress is on the Local models page.': (
        '正在下载“{name}”：进度在“本地模型”页上。', '「{name}」をダウンロード中です。進み具合は「ローカルモデル」ページにあります。'),
    '“{name}” needs about {need} of memory while it runs; this Mac has {have}.': (
        '“{name}”运行时大约要占 {need} 内存；这台 Mac 有 {have}。', '「{name}」は実行中に約 {need} のメモリを使います。この Mac のメモリは {have} です。'),
    'That is more than this Mac can spare: it would run very slowly or not at all.': (
        '这超出了这台 Mac 能腾出的内存：会跑得很慢，或者根本跑不起来。', 'この Mac が空けられるメモリを超えています。とても遅くなるか、動きません。'),
    '“{name}” by {owner}.': ('“{name}”，发布者：{owner}。', '「{name}」（公開者：{owner}）。'),
    # what a search or a download can say
    'Hugging Face could not be reached. Check the network and try again.': (
        '连不上 Hugging Face。请检查网络后再试。', 'Hugging Face に接続できません。ネットワークを確認して、もう一度お試しください。'),
    'This model needs a sign-in at Hugging Face, so it cannot be downloaded here.': (
        '这个模型要在 Hugging Face 登录后才能下载，所以不能在这里下载。',
        'このモデルは Hugging Face へのサインインが必要なため、ここではダウンロードできません。'),
    'This model’s files are not in the form the MLX runtime reads, so it cannot run here.': (
        '这个模型的文件不是 MLX 运行库能读的形式，所以不能在这里运行。',
        'このモデルのファイルは MLX ランタイムが読める形式ではないため、ここでは動かせません。'),
    # a model is run once when its files have arrived (2026-12-05)
    'Checking that it runs…': ('正在试运行…', '動作を確認中…'),
    'It was downloaded, but the MLX runtime in this Broccoli cannot run it.': (
        '已经下载好，但这个 Broccoli 里的 MLX 运行库跑不了它。', 'ダウンロードはできましたが、この Broccoli の MLX ランタイムでは動かせません。'),
    'No such model at Hugging Face.': ('Hugging Face 上没有这个模型。', 'Hugging Face にそのモデルはありません。'),
    'The download failed. Download again goes on from where it stopped.': (
        '下载失败。再点“下载”会从停下的地方继续。', 'ダウンロードに失敗しました。もう一度「ダウンロード」を押すと、止まったところから続きます。'),
    # the same reasons in a few words, for the Status cell of the Local models page (2026-12-05)
    'Needs a sign-in': ('需要登录', 'サインインが必要'),
    'Not in MLX form': ('不是 MLX 格式', 'MLX 形式ではありません'),
    'Cannot run here': ('这里跑不了', 'ここでは動かせません'),
    'Not found': ('找不到', '見つかりません'),
}
