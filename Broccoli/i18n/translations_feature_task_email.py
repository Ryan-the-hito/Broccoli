# -*- coding: utf-8 -*-
"""Translations for the 2026-12-04 change: the result of a scheduled task by email
(Settings › General › Completion alerts, the sender account window, the words inside a message).
Loaded by i18n/gen_ts.py (one table per feature)."""

FEATURE_TRANSLATIONS = {
    # Settings › General › Completion alerts
    'Email the result when a scheduled task finishes': ('定时任务跑完后把结果发到邮箱', '定時タスクが終わったら結果をメールで送る'),
    'The answer is the message, and the files the run made are attached. A run that failed or stopped to ask you '
    'something gets a short message. Broccoli’s own daily, weekly and monthly reports are sent the same way.': (
        '邮件正文就是这次的回答，这次产出的文件作为附件带上。没跑成、或者停下来等你回答时，发一封短邮件告诉你。'
        'Broccoli 自己的日报、周报、月报也这样发。',
        'メールの本文は今回の回答そのもので、今回作られたファイルは添付されます。失敗したとき、'
        'あなたへの質問で止まったときは短いメールで知らせます。Broccoli 自身の日報・週報・月報も同じように送ります。'),
    'Send to': ('收件邮箱', '送信先'),
    'Paste or type an address': ('粘贴或输入邮箱地址', 'メールアドレスを貼り付けるか入力'),
    # 2026-12-05: a new address goes on no task by itself
    'A new address goes on no task by itself: tick it for a task under "What is sent". Click an address to remove it.': (
        '新加的邮箱不会自己加到任何任务上：要在下面「发哪些」里给任务勾上它。点一下某个邮箱可以把它移除。',
        '追加したアドレスはどのタスクにも自動では入りません。下の「送信する対象」でタスクごとにチェックしてください。'
        'アドレスをクリックすると削除できます。'),
    'Send from': ('发件邮箱', '送信元'),
    'Address': ('邮箱地址', 'メールアドレス'),
    'Server': ('服务器', 'サーバー'),
    'Add…': ('添加…', '追加…'),
    'Move Up': ('上移', '上へ'),
    'Send Test': ('发测试邮件', 'テスト送信'),
    'The accounts are tried from the top: the first one that gets the message out sends it. Their passwords are kept '
    'in the keychain of this Mac.': (
        '从上往下试：第一个能把邮件发出去的就用它发。密码存在这台 Mac 的钥匙串里。',
        '上から順に試し、最初に送信できたアカウントで送ります。パスワードはこの Mac のキーチェーンに保存されます。'),
    'What is sent': ('发哪些', '送信する対象'),
    'Task': ('任务', 'タスク'),
    'Goes to': ('发给', '宛先'),
    'The selected tasks go to:': ('选中的任务发给：', '選択したタスクの宛先：'),
    'Select one task or several, then click an address: ticked means the result goes there. A task with no address '
    'ticked is not mailed. A new task starts with none ticked.': (
        '选中一个或几个任务，再点下面的邮箱：打了勾就是发给它。一个勾都没有的任务不发。新建的任务一个勾都没有。',
        'タスクを 1 つまたは複数選んでからアドレスをクリックします。チェックが付いたアドレスに結果が送られます。'
        'どのアドレスにもチェックがないタスクは送信されません。新しいタスクは最初はどれにもチェックがありません。'),
    'Not sent': ('不发', '送信しない'),
    'One-sentence timed items': ('一句话的定时事项', '一文の定時項目'),
    'Broccoli’s daily report': ('Broccoli 的日报', 'Broccoli の日報'),
    'Broccoli’s weekly report': ('Broccoli 的周报', 'Broccoli の週報'),
    'Broccoli’s monthly report': ('Broccoli 的月报', 'Broccoli の月報'),
    # a timing program's own reports in that list (2026-12-05: "Tomato’s daily report")
    '{app}’s daily report': ('{app} 的日报', '{app} の日報'),
    '{app}’s weekly report': ('{app} 的周报', '{app} の週報'),
    '{app}’s monthly report': ('{app} 的月报', '{app} の月報'),
    '{address} is in the list already.': ('{address} 已经在列表里了。', '{address} はすでにリストにあります。'),
    'Not an address: {text}': ('不是邮箱地址：{text}', 'メールアドレスではありません：{text}'),
    'Add an address under “Send to” first: the test message goes there.': (
        '请先在“收件邮箱”里加一个邮箱：测试邮件发到那里。', '先に「送信先」にアドレスを追加してください。テストメールはそこに送られます。'),
    'Sending a test message…': ('正在发测试邮件…', 'テストメールを送信中…'),
    'Broccoli test message': ('Broccoli 测试邮件', 'Broccoli テストメール'),
    'This is a test message from Broccoli. The results of your scheduled tasks will arrive like this.': (
        '这是 Broccoli 发来的测试邮件。以后定时任务的结果就是这样送到的。',
        'Broccoli からのテストメールです。定時タスクの結果はこのように届きます。'),
    '✓ {account}: the test message went out.': ('✓ {account}：测试邮件已发出。', '✓ {account}：テストメールを送信しました。'),
    '✗ {account}: {reason}': ('✗ {account}：{reason}', '✗ {account}：{reason}'),
    'no password is kept for it': ('没有存它的密码', 'パスワードが保存されていません'),
    'there is no sender account': ('还没有发件邮箱', '送信元のアカウントがありません'),
    'the mailbox did not accept the password': ('邮箱不接受这个密码', 'メールボックスがパスワードを受け付けませんでした'),
    'the server could not be reached': ('连不上服务器', 'サーバーに接続できませんでした'),
    'the server, the port or the security does not fit': ('服务器、端口或加密方式不对', 'サーバー・ポート・暗号化方式のいずれかが合っていません'),
    'the server did not take the message': ('服务器不收这封邮件', 'サーバーがメールを受け取りませんでした'),
    'it did not go out': ('没有发出去', '送信できませんでした'),
    'Last message: “{subject}” went out {when} through {account}.': (
        '最近一封：「{subject}」已于 {when} 通过 {account} 发出。', '最新のメール：「{subject}」を {when} に {account} から送信しました。'),
    'Last message: “{subject}” did not go out ({when}): {reason}. Broccoli tries again.': (
        '最近一封：「{subject}」没有发出去（{when}）：{reason}。Broccoli 会再试。',
        '最新のメール：「{subject}」は送信できませんでした（{when}）：{reason}。Broccoli が再試行します。'),
    'Last message: “{subject}” did not go out ({when}): {reason}. It was given up.': (
        '最近一封：「{subject}」没有发出去（{when}）：{reason}。已经不再重试。',
        '最新のメール：「{subject}」は送信できませんでした（{when}）：{reason}。再試行を打ち切りました。'),
    'The password could not be kept in the keychain of this Mac. It works until Broccoli quits; after that it has '
    'to be typed again.': (
        '密码没能存进这台 Mac 的钥匙串。Broccoli 退出前还能用；退出后要重新填一次。',
        'パスワードをこの Mac のキーチェーンに保存できませんでした。Broccoli を終了するまでは使えますが、その後は入力し直す必要があります。'),

    # the sender account window
    'New sender account': ('新的发件邮箱', '新しい送信元アカウント'),
    'Edit sender account': ('编辑发件邮箱', '送信元アカウントを編集'),
    'App password': ('授权码', 'アプリパスワード'),
    'Server and port': ('服务器和端口', 'サーバーとポート'),
    'Security': ('加密方式', '暗号化方式'),
    'Unchanged': ('不改', '変更なし'),
    'The app password is the one your mailbox makes for other programs (some call it an authorization code), in its '
    'security settings. It is not your sign-in password. Broccoli keeps it in the keychain of this Mac.': (
        '授权码是邮箱专门给别的软件用的密码（有的邮箱叫“应用专用密码”），在邮箱的安全设置里生成，不是你的登录密码。'
        'Broccoli 把它存在这台 Mac 的钥匙串里。',
        'アプリパスワードは、メールボックスがほかのアプリ用に発行するパスワードです（「認証コード」と呼ぶところもあります）。'
        'メールボックスのセキュリティ設定で作成します。ログイン用のパスワードではありません。Broccoli はこの Mac のキーチェーンに保存します。'),
    'Outlook.com, Hotmail and Live mailboxes no longer take such passwords from other programs, so they cannot send '
    'from here. They can still receive: put the address under “Send to” and send from another mailbox.': (
        'Outlook.com、Hotmail、Live 邮箱已经不接受别的软件用这种密码登录，所以不能当发件邮箱。它们仍然可以收：'
        '把地址填到“收件邮箱”，再用另一个邮箱来发。',
        'Outlook.com・Hotmail・Live のメールボックスは、ほかのアプリからのこの種のパスワードを受け付けなくなったため、'
        'ここからは送信できません。受信はできます：アドレスを「送信先」に入れ、別のメールボックスから送信してください。'),
    'Proton Mail gives a sending token only on paid plans, for an address of your own domain. Without one the address '
    'can still receive: put it under “Send to” and send from another mailbox.': (
        'Proton Mail 只给付费套餐、并且是自有域名的地址发放发信令牌。没有令牌的地址仍然可以收：'
        '把它填到“收件邮箱”，再用另一个邮箱来发。',
        'Proton Mail の送信用トークンは、有料プランかつ独自ドメインのアドレスにしか発行されません。'
        'トークンがなくても受信はできます：アドレスを「送信先」に入れ、別のメールボックスから送信してください。'),
    'Broccoli does not know this mailbox’s sending server and guessed it. Check the server, the port and the security '
    'with your mail provider.': (
        'Broccoli 不认识这个邮箱的发信服务器，上面是猜的。请向你的邮箱服务商确认服务器、端口和加密方式。',
        'Broccoli はこのメールボックスの送信サーバーを知らないため、推測で入力しました。'
        'サーバー・ポート・暗号化方式をメールの提供元に確認してください。'),

    # inside a message
    'Sent by Broccoli on the Mac “{mac}”.': ('由 Mac「{mac}」上的 Broccoli 发送。', 'Mac「{mac}」の Broccoli から送信。'),
    'Scheduled task': ('定时任务', '定時タスク'),
    'This task stopped to ask you something. Answer it in Broccoli on the Mac “{mac}” and it goes on.': (
        '这个任务停下来问了你一个问题。到 Mac「{mac}」上的 Broccoli 里回答，它就接着做。',
        'このタスクはあなたへの質問で止まっています。Mac「{mac}」の Broccoli で答えると続きを実行します。'),
    'This run stopped because the usage ran out.': ('这次因为用量用完而停下了。', '使用量が上限に達したため、今回は止まりました。'),
    'This run did not finish.': ('这次没有跑完。', '今回は最後まで実行できませんでした。'),
    'This run ended without an answer.': ('这次跑完了，但没有产出回答。', '今回は回答が出ないまま終わりました。'),
    'Not attached (the file is gone): {name}': ('未附上（文件已不在）：{name}', '添付していません（ファイルがありません）：{name}'),
    'Not attached (too large for a message): {name}, {size}': ('未附上（文件太大，邮件放不下）：{name}，{size}',
                                                                '添付していません（メールには大きすぎます）：{name}、{size}'),
}
