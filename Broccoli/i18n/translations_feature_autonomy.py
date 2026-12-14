# Autonomous mode (2026-10-28): plan → run → judge rounds until done, blocked or a limit.
# 2026-12-12: renamed "Run to the end"; its texts are in translations_feature_approval_levels.py.
FEATURE_TRANSLATIONS = {
    'Round {n}': ('第 {n} 轮', '第 {n} ラウンド'),
    'Checking the result against the task contract (round {n})': (
        '正在按任务合同核对结果（第 {n} 轮）',
        'タスクの契約に照らして結果を確認しています（第 {n} ラウンド）'),
    'You are using the computer: Computer Use waits until you stop.': (
        '你正在使用电脑：电脑操作会等你停下来再开始。',
        'コンピュータを使用中です：操作が止まるまでコンピュータ操作は待機します。'),
    'Waiting for you — {title}': ('等你处理 — {title}', 'あなたの対応待ち — {title}'),
}

FEATURE_EXTRA_SOURCE_STRINGS = []
