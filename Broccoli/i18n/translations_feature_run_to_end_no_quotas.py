# Run to the end without counts (2026-12-13): no round / step / command limit, one "Longest run" setting that
# pauses; the effort levels come from the service's models list.
NOTE = ('No count of rounds, steps or commands stops it. The same action again with nothing changed since only '
        'gives back what it gave before, so it is told to try another way; when two rounds in a row bring nothing '
        'new, it stops and says what is still missing. The longest run below is only a safety net: there it '
        'pauses, and your next message carries on.')
FEATURE_TRANSLATIONS = {
    'Longest run': ('最长运行时间', '最長実行時間'),
    'No limit': ('不限', '制限なし'),
    '{n} minutes': ('{n} 分钟', '{n} 分'),
    '1 hour': ('1 小时', '1 時間'),
    '{n} hours': ('{n} 小时', '{n} 時間'),
    NOTE: (
        '不按轮数、步数、命令数停。同一个动作在什么都没变的情况下再做一次，只会拿回上次的结果，所以它会被告知换个办法；'
        '连续两轮都没有任何新东西时，它就停下，并说清还缺什么。下面的最长运行时间只是保险：到了是暂停，你下一句话就接着做。',
        'ラウンド数・ステップ数・コマンド数では止まりません。何も変わっていないのに同じ操作をもう一度しても前と同じ結果が返るだけなので、'
        '別の方法を試すよう伝えます。2 ラウンド続けて何も新しいものがなければ止まり、まだ足りないものを伝えます。下の最長実行時間は'
        '安全のためだけのもので、そこで一時停止し、次のメッセージで続きをします。'),
    '{level} (the service ignores it)': ('{level}（服务不理这个参数）', '{level}（サービスが無視します）'),
    'Checking whether the result can be handed over (round {n})': (
        '正在检查结果能不能交付（第 {n} 轮）', '結果を渡せるか確認しています（第 {n} ラウンド）'),
}

FEATURE_EXTRA_SOURCE_STRINGS = []
