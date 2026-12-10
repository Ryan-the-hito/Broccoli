# -*- coding: utf-8 -*-
"""Translations for the update window laid out like Sparkle's, with the release notes in it (2026-12-07,
style book 5.7.17). Loaded by i18n/gen_ts.py (one table per feature). The other ten languages are in
i18n/languages/<code>.json.

The buttons share one row 400 points wide, so their words are short (Japanese: スキップ / あとで / インストール)."""

FEATURE_TRANSLATIONS = {
    'Skip This Version': ('跳过这个版本', 'スキップ'),
    'Later': ('以后再说', 'あとで'),
    'Install Update': ('安装更新', 'インストール'),
    'Download Page': ('打开下载页', 'ダウンロードページへ'),
    'A new version of Broccoli is available!': ('Broccoli 有新版本了！', 'Broccoli の新しいバージョンがあります！'),
    'Broccoli {new} is now available—you have {current}. Would you like to install it now?': (
        'Broccoli {new} 已经发布，你现在用的是 {current}。现在安装吗？',
        'Broccoli {new} が公開されています（現在のバージョンは {current}）。今すぐインストールしますか？'),
    'Broccoli has been updated!': ('Broccoli 已经更新了！', 'Broccoli をアップデートしました！'),
    'You now have Broccoli {v}.': ('现在是 Broccoli {v} 了。', 'Broccoli {v} になりました。'),
    'Broccoli is up to date': ('Broccoli 已是最新版本', 'Broccoli は最新です'),
    'Broccoli {v} is the newest version.': ('Broccoli {v} 是最新版本。', 'Broccoli {v} は最新バージョンです。'),
    'What’s new in {v}:': ('{v} 的更新日志：', '{v} のリリースノート：'),
    'Can’t check for updates right now': ('暂时查不到更新', '現在アップデートを確認できません'),
    'You have Broccoli {v}.': ('你现在用的是 Broccoli {v}。', '現在のバージョンは Broccoli {v} です。'),
    'Try Again': ('再试一次', '再試行'),
    'Checking for updates…': ('正在检查更新…', 'アップデートを確認しています…'),
    'Release Notes:': ('更新日志：', 'リリースノート：'),
    'View this release on GitHub': ('在 GitHub 上查看这个版本', 'GitHub でこのバージョンを見る'),
    'This release has no release notes.': ('这个版本没有写更新日志。', 'このバージョンにはリリースノートがありません。'),
    'Broccoli could not reach GitHub. Check the internet connection and try again.': (
        'Broccoli 连不上 GitHub。请检查网络后再试一次。',
        'Broccoli から GitHub に接続できませんでした。インターネット接続を確認して、もう一度お試しください。'),
    'Broccoli can’t install this release by itself. Download it from the release page.': (
        'Broccoli 没法自己安装这个版本，请到发布页下载。',
        'このバージョンは Broccoli から直接インストールできません。リリースページからダウンロードしてください。'),
    'The last update could not be installed ({reason}). Click Install Update to try again.': (
        '上次更新没有装上（{reason}）。点「安装更新」再试一次。',
        '前回のアップデートをインストールできませんでした（{reason}）。「インストール」をクリックしてもう一度お試しください。'),
}
