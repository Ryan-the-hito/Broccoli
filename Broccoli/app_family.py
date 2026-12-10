# -*- coding: utf-8 -*-
"""The family of apps — Broccoli, Tomato, Watermelon, Strawberry, Raspberry — and the ONE prompt every one of them
shows when a feature needs another of them that is not on this Mac (2026-11-28).

Ryan 2026-11-28: "只要是需要到了 tomato，或者我们写的这几个软件有互相需要的时候，他就用同样的方式，然后跳出提示，比如说
我们需要什么什么东西，我们可以在哪里哪里下载，我们可以干嘛干嘛干嘛，这个提示必须是一样的，然后你要提供，供给这个用户几个
选择". His choices (all the recommended ones): three paragraphs and three buttons; shown every time, with the system's
"Don't show this again" checkbox; an app that is there but not running is opened in the background first and only
when that fails is he asked; work that runs by itself never pops this up — it writes one grey line instead, and a
click on that line shows the same prompt.

Master copy: shared/app_family.py — every app that uses it carries an identical copy (shared/check_copies.py). Each
.app stays complete by itself: this only looks at what is on this Mac (Launch Services, the apps' data folders) and
writes one small file of its own: ~/Library/Application Support/com.ryanthehito.apps/app_prompts.json ("don't show
this again", per app × feature).

  set_language('en' | 'zh_CN' | 'ja_JP' | 'de' …), set_caller('Tomato')     once, at start (the texts here are in
      all thirteen interface languages of the apps — 2026-12-07; a language that is not one of them: English)
  installed(name) / running(name) / open_in_background(name) / open_download_page(name) / download_url(name)
  ask_for_app(parent, name, feature, alternative=None, reason='missing', key='', force=False) → what was chosen:
      'download' (the page was opened), 'alternative', 'later', 'retry', 'open' (the app was opened), 'quiet'
      (not shown: "don't show this again" was ticked for this feature — show needs_line() instead)
  needs_line(name, reason='missing')   the grey line for work that runs by itself ("Needs Broccoli · Download")
No Qt widgets of its own: the prompt is the system alert of glass_kit (style book 5.7: notices = system alerts).
"""
import json
import logging
import os
import subprocess
import threading
import time

FAMILY_DIR = os.path.join(os.path.expanduser('~'), 'Library', 'Application Support', 'com.ryanthehito.apps')
PROMPTS_FILE = os.path.join(FAMILY_DIR, 'app_prompts.json')
RELEASES = 'https://github.com/Ryan-the-hito/%s/releases/latest'
APP_FOLDERS = ['/Applications', os.path.join(os.path.expanduser('~'), 'Applications')]

# name → bundle id, what only that app itself writes in Application Support (any one of them = it ran on this Mac; a
# folder another app also writes into does not count — Tomato writes task folders into Broccoli's ScheduledTasks),
# what it is (en, zh, ja)
APPS = {
    'Broccoli': ('com.ryanthehito.broccoli', ('com.ryanthehito.broccoli/BroccoliAppPath/agent_automation_server.json',
                                              'com.ryanthehito.broccoli/BroccoliAppPath/Users'), (
        'an AI workstation that floats on the Mac desktop', '一个浮在 Mac 桌面上的 AI 工作台',
        'Mac のデスクトップに浮かぶ AI ワークステーション')),
    'Tomato': ('com.ryanthehito.tomato', ('com.ryanthehito.tomato/TomatoAppPath/All.csv',), (
        'a schedule manager that puts Reminders and Calendar together', '一个把提醒事项和日历放在一起的日程管理 App',
        'リマインダーとカレンダーをひとつにまとめるスケジュール管理アプリ')),
    'Watermelon': ('com.ryanthehito.watermelon', ('com.ryanthehito.watermelon/WatermelonAppPath/DoNotDelete.txt',), (
        'a Markdown typewriter that floats on the Mac desktop', '一个浮在 Mac 桌面上的 Markdown 打字机',
        'Mac のデスクトップに浮かぶ Markdown タイプライター')),
    'Strawberry': ('com.ryanthehito.strawberry', ('com.ryanthehito.strawberry/StrawberryAppPath',), (
        'an app for reading literature, keeping notes and writing papers', '一个读文献、记笔记、写论文的 App',
        '文献を読み、ノートを取り、論文を書くためのアプリ')),
    'Raspberry': ('com.ryanthehito.raspberry', ('com.ryanthehito.raspberry/RaspberryAppPath',), (
        'a full-screen app launcher', '一个全屏的 App 启动器', 'フルスクリーンのアプリランチャー')),
}

# the texts, in the three languages of the apps: key → (en, zh, ja)
TEXTS = {
    'title_missing': ('Needs {app}', '需要 {app}', '{app} が必要です'),
    'title_unreachable': ('{app} is not answering', '{app} 没有回应', '{app} が応答しません'),
    'uses': ('To use {feature}, you need {app}, {what}.', '{feature}要用 {app}。{app} 是{what}。',
             '{feature}には {app} を使います。{app} は{what}です。'),
    'not_here': ('{app} is not on this Mac yet.', '这台 Mac 上还没有 {app}。', 'この Mac にはまだ {app} がありません。'),
    'not_answering': ('{app} is on this Mac, but it could not be opened or did not answer.',
                      '这台 Mac 上有 {app}，但它没能打开，或者没有回应。',
                      'この Mac には {app} がありますが、開けなかったか、応答がありませんでした。'),
    'download': ('Download: {url}\nOpen it once after downloading.', '下载：{url}\n下载后打开一次就行。',
                 'ダウンロード：{url}\nダウンロードしたら一度開いてください。'),
    'meanwhile': ('For now you can: {alternative}', '现在也可以：{alternative}', '今は次のこともできます：{alternative}'),
    'button_download': ('Download {app}…', '下载 {app}…', '{app} をダウンロード…'),
    'button_later': ('Not Now', '以后再说', 'あとで'),
    'button_retry': ('Try Again', '再试一次', 'もう一度'),
    'button_open': ('Open {app}', '打开 {app}', '{app} を開く'),
    'check': ("Don't show this again", '不再提示', '今後表示しない'),
    'line_missing': ('Needs {app} · Download', '需要 {app} · 下载', '{app} が必要 · ダウンロード'),
    'line_unreachable': ('{app} is not answering · Try again', '{app} 没有回应 · 再试一次', '{app} が応答しません · もう一度'),
}
# the ten languages added on 2026-12-07 (Ryan: thirteen languages in every app's Language menu): language →
# {key of TEXTS, or 'app:<name>' for what the app is: text}. A text that is not here falls back to English.
MORE_TEXTS = {
    'de': {
        'title_missing': '{app} wird benötigt',
        'title_unreachable': '{app} antwortet nicht',
        'uses': 'Für {feature} brauchst du {app}. {app} ist {what}.',
        'not_here': '{app} ist noch nicht auf diesem Mac.',
        'not_answering': '{app} ist auf diesem Mac, konnte aber nicht geöffnet werden oder hat nicht geantwortet.',
        'download': 'Download: {url}\nNach dem Laden einmal öffnen.',
        'meanwhile': 'Vorerst möglich: {alternative}',
        'button_download': '{app} laden …',
        'button_later': 'Nicht jetzt',
        'button_retry': 'Erneut versuchen',
        'button_open': '{app} öffnen',
        'check': 'Nicht mehr anzeigen',
        'line_missing': '{app} wird benötigt · Laden',
        'line_unreachable': '{app} antwortet nicht · Erneut versuchen',
        'app:Broccoli': 'eine KI-Workstation, die auf dem Mac-Schreibtisch schwebt',
        'app:Tomato': 'ein Terminplaner, der Erinnerungen und Kalender zusammenbringt',
        'app:Watermelon': 'eine Markdown-Schreibmaschine, die auf dem Mac-Schreibtisch schwebt',
        'app:Strawberry': 'eine App zum Lesen von Literatur, für Notizen und zum Schreiben wissenschaftlicher Arbeiten',
        'app:Raspberry': 'ein App-Launcher im Vollbild',
    },
    'es': {
        'title_missing': 'Se necesita {app}',
        'title_unreachable': '{app} no responde',
        'uses': 'Para usar {feature}, necesitas {app}, {what}.',
        'not_here': '{app} aún no está en este Mac.',
        'not_answering': '{app} está en este Mac, pero no se ha podido abrir o no ha respondido.',
        'download': 'Descarga: {url}\nÁbrelo una vez después de descargarlo.',
        'meanwhile': 'Por ahora puedes: {alternative}',
        'button_download': 'Descargar {app}…',
        'button_later': 'Ahora no',
        'button_retry': 'Reintentar',
        'button_open': 'Abrir {app}',
        'check': 'No volver a mostrar',
        'line_missing': 'Se necesita {app} · Descargar',
        'line_unreachable': '{app} no responde · Reintentar',
        'app:Broccoli': 'una estación de trabajo de IA que flota sobre el escritorio del Mac',
        'app:Tomato': 'un gestor de agenda que reúne Recordatorios y Calendario',
        'app:Watermelon': 'una máquina de escribir Markdown que flota sobre el escritorio del Mac',
        'app:Strawberry': 'una app para leer bibliografía, tomar notas y escribir artículos',
        'app:Raspberry': 'un lanzador de apps a pantalla completa',
    },
    'fr': {
        'title_missing': 'Nécessite {app}',
        'title_unreachable': '{app} ne répond pas',
        'uses': 'Pour la fonction «\xa0{feature}\xa0», il vous faut {app}, {what}.',
        'not_here': '{app} n’est pas encore sur ce Mac.',
        'not_answering': '{app} est sur ce Mac, mais n’a pas pu être ouvert ou n’a pas répondu.',
        'download': 'Téléchargement\xa0: {url}\nOuvrez l’app une fois après le téléchargement.',
        'meanwhile': 'Pour l’instant, vous pouvez\xa0: {alternative}',
        'button_download': 'Télécharger {app}…',
        'button_later': 'Plus tard',
        'button_retry': 'Réessayer',
        'button_open': 'Ouvrir {app}',
        'check': 'Ne plus afficher ce message',
        'line_missing': 'Nécessite {app} · Télécharger',
        'line_unreachable': '{app} ne répond pas · Réessayer',
        'app:Broccoli': 'un poste de travail IA qui flotte sur le bureau du Mac',
        'app:Tomato': 'un gestionnaire d’agenda qui réunit Rappels et Calendrier',
        'app:Watermelon': 'une machine à écrire Markdown qui flotte sur le bureau du Mac',
        'app:Strawberry': 'une app pour lire la littérature scientifique, prendre des notes et rédiger des articles',
        'app:Raspberry': 'un lanceur d’apps en plein écran',
    },
    'it': {
        'title_missing': 'Richiede {app}',
        'title_unreachable': '{app} non risponde',
        'uses': 'Per usare {feature} ti serve {app}, {what}.',
        'not_here': '{app} non è ancora su questo Mac.',
        'not_answering': '{app} è su questo Mac, ma non è stato possibile aprirlo oppure non ha risposto.',
        'download': 'Download: {url}\nAprilo una volta dopo averlo scaricato.',
        'meanwhile': 'Per ora puoi: {alternative}',
        'button_download': 'Scarica {app}…',
        'button_later': 'Non ora',
        'button_retry': 'Riprova',
        'button_open': 'Apri {app}',
        'check': 'Non mostrare più',
        'line_missing': 'Richiede {app} · Scarica',
        'line_unreachable': '{app} non risponde · Riprova',
        'app:Broccoli': 'una postazione di lavoro IA che fluttua sulla scrivania del Mac',
        'app:Tomato': 'un gestore di impegni che riunisce Promemoria e Calendario',
        'app:Watermelon': 'una macchina da scrivere Markdown che fluttua sulla scrivania del Mac',
        'app:Strawberry': 'un’app per leggere la letteratura scientifica, prendere appunti e scrivere articoli',
        'app:Raspberry': 'un launcher di app a tutto schermo',
    },
    'pt_BR': {
        'title_missing': 'Requer {app}',
        'title_unreachable': 'O {app} não responde',
        'uses': 'Para usar {feature}, você precisa do {app}, {what}.',
        'not_here': 'O {app} ainda não está neste Mac.',
        'not_answering': 'O {app} está neste Mac, mas não pôde ser aberto ou não respondeu.',
        'download': 'Download: {url}\nAbra-o uma vez depois de baixar.',
        'meanwhile': 'Por enquanto, você pode: {alternative}',
        'button_download': 'Baixar {app}…',
        'button_later': 'Agora não',
        'button_retry': 'Tentar novamente',
        'button_open': 'Abrir {app}',
        'check': 'Não mostrar novamente',
        'line_missing': 'Requer {app} · Baixar',
        'line_unreachable': 'O {app} não responde · Tentar novamente',
        'app:Broccoli': 'uma estação de trabalho de IA que flutua na mesa do Mac',
        'app:Tomato': 'um gerenciador de agenda que reúne Lembretes e Calendário',
        'app:Watermelon': 'uma máquina de escrever Markdown que flutua na mesa do Mac',
        'app:Strawberry': 'um app para ler literatura acadêmica, fazer anotações e escrever artigos',
        'app:Raspberry': 'um lançador de apps em tela cheia',
    },
    'tr': {
        'title_missing': '{app} gerekli',
        'title_unreachable': '{app} yanıt vermiyor',
        'uses': 'Bu özellik ({feature}) için {app} gerekir. {app}, {what}.',
        'not_here': '{app} henüz bu Mac’te yok.',
        'not_answering': '{app} bu Mac’te var, ancak açılamadı veya yanıt vermedi.',
        'download': 'İndirin: {url}\nİndirdikten sonra bir kez açın.',
        'meanwhile': 'Şimdilik şunu yapabilirsiniz: {alternative}',
        'button_download': '{app} uygulamasını indir…',
        'button_later': 'Şimdi değil',
        'button_retry': 'Yeniden dene',
        'button_open': '{app} uygulamasını aç',
        'check': 'Bunu bir daha gösterme',
        'line_missing': '{app} gerekli · İndir',
        'line_unreachable': '{app} yanıt vermiyor · Yeniden dene',
        'app:Broccoli': 'Mac masaüstünde yüzen bir yapay zekâ iş istasyonu',
        'app:Tomato': 'Anımsatıcılar ile Takvim’i bir araya getiren bir zamanlama yöneticisi',
        'app:Watermelon': 'Mac masaüstünde yüzen bir Markdown daktilosu',
        'app:Strawberry': 'literatür okumak, not tutmak ve makale yazmak için bir uygulama',
        'app:Raspberry': 'tam ekran bir uygulama başlatıcı',
    },
    'ru': {
        'title_missing': 'Требуется {app}',
        'title_unreachable': '{app} не отвечает',
        'uses': 'Для функции «{feature}» нужно приложение {app} — {what}.',
        'not_here': 'Приложения {app} пока нет на этом Mac.',
        'not_answering': 'Приложение {app} есть на этом Mac, но его не удалось открыть или оно не ответило.',
        'download': 'Загрузить: {url}\nПосле загрузки откройте приложение один раз.',
        'meanwhile': 'Пока можно: {alternative}',
        'button_download': 'Загрузить {app}…',
        'button_later': 'Не сейчас',
        'button_retry': 'Повторить',
        'button_open': 'Открыть {app}',
        'check': 'Больше не показывать',
        'line_missing': 'Требуется {app} · Загрузить',
        'line_unreachable': '{app} не отвечает · Повторить',
        'app:Broccoli': 'рабочая станция с ИИ, плавающая поверх рабочего стола Mac',
        'app:Tomato': 'менеджер расписания, объединяющий Напоминания и Календарь',
        'app:Watermelon': 'пишущая машинка Markdown, плавающая поверх рабочего стола Mac',
        'app:Strawberry': 'приложение для чтения литературы, ведения заметок и написания статей',
        'app:Raspberry': 'полноэкранная панель запуска приложений',
    },
    'th': {
        'title_missing': 'ต้องใช้ {app}',
        'title_unreachable': '{app} ไม่ตอบสนอง',
        'uses': 'หากต้องการใช้ {feature} คุณต้องมี {app} ซึ่งเป็น{what}',
        'not_here': 'ยังไม่มี {app} บน Mac เครื่องนี้',
        'not_answering': 'มี {app} บน Mac เครื่องนี้ แต่เปิดไม่ได้หรือไม่ตอบสนอง',
        'download': 'ดาวน์โหลด: {url}\nเปิดหนึ่งครั้งหลังดาวน์โหลด',
        'meanwhile': 'ตอนนี้คุณยังสามารถ: {alternative}',
        'button_download': 'ดาวน์โหลด {app}…',
        'button_later': 'ไม่ใช่ตอนนี้',
        'button_retry': 'ลองอีกครั้ง',
        'button_open': 'เปิด {app}',
        'check': 'ไม่ต้องแสดงอีก',
        'line_missing': 'ต้องใช้ {app} · ดาวน์โหลด',
        'line_unreachable': '{app} ไม่ตอบสนอง · ลองอีกครั้ง',
        'app:Broccoli': 'เวิร์กสเตชัน AI ที่ลอยอยู่บนเดสก์ท็อปของ Mac',
        'app:Tomato': 'แอปจัดการกำหนดการที่รวมเตือนความจำและปฏิทินไว้ด้วยกัน',
        'app:Watermelon': 'เครื่องพิมพ์ดีด Markdown ที่ลอยอยู่บนเดสก์ท็อปของ Mac',
        'app:Strawberry': 'แอปสำหรับอ่านงานวิจัย จดโน้ต และเขียนบทความวิชาการ',
        'app:Raspberry': 'ตัวเปิดแอปแบบเต็มหน้าจอ',
    },
    'ko': {
        'title_missing': '{app} 필요',
        'title_unreachable': '{app} 응답 없음',
        'uses': '{feature}에는 {app} 앱이 필요합니다. {app} 앱은 {what}입니다.',
        'not_here': '이 Mac에 아직 {app} 앱이 없습니다.',
        'not_answering': '이 Mac에 {app} 앱이 있지만 열 수 없거나 응답하지 않았습니다.',
        'download': '다운로드: {url}\n다운로드한 후 한 번 여세요.',
        'meanwhile': '지금은 다음을 할 수 있습니다: {alternative}',
        'button_download': '{app} 다운로드…',
        'button_later': '나중에',
        'button_retry': '다시 시도',
        'button_open': '{app} 열기',
        'check': '다시 표시 안 함',
        'line_missing': '{app} 필요 · 다운로드',
        'line_unreachable': '{app} 응답 없음 · 다시 시도',
        'app:Broccoli': 'Mac 데스크탑에 떠 있는 AI 워크스테이션',
        'app:Tomato': '미리 알림과 캘린더를 한데 모은 일정 관리 앱',
        'app:Watermelon': 'Mac 데스크탑에 떠 있는 Markdown 타자기',
        'app:Strawberry': '문헌을 읽고, 노트를 쓰고, 논문을 작성하는 앱',
        'app:Raspberry': '전체 화면 앱 런처',
    },
    'zh_TW': {
        'title_missing': '需要 {app}',
        'title_unreachable': '{app} 沒有回應',
        'uses': '{feature}需要 {app}。{app} 是{what}。',
        'not_here': '這台 Mac 上還沒有 {app}。',
        'not_answering': '這台 Mac 上有 {app}，但它無法打開，或沒有回應。',
        'download': '下載：{url}\n下載後打開一次即可。',
        'meanwhile': '目前也可以：{alternative}',
        'button_download': '下載 {app}…',
        'button_later': '稍後再說',
        'button_retry': '再試一次',
        'button_open': '打開 {app}',
        'check': '不再顯示',
        'line_missing': '需要 {app} · 下載',
        'line_unreachable': '{app} 沒有回應 · 再試一次',
        'app:Broccoli': '一個浮在 Mac 桌面上的 AI 工作站',
        'app:Tomato': '一個把提醒事項和行事曆放在一起的行程管理 App',
        'app:Watermelon': '一個浮在 Mac 桌面上的 Markdown 打字機',
        'app:Strawberry': '一個讀文獻、記筆記、寫論文的 App',
        'app:Raspberry': '一個全螢幕的 App 啟動器',
    },
}
LANGUAGES = ('en', 'zh', 'ja') + tuple(MORE_TEXTS)
_NO_SPACE_BETWEEN_SENTENCES = ('zh', 'ja', 'zh_TW')
_STATE = {'language': '', 'caller': ''}
_LOCK = threading.Lock()


# ── language and the caller ──────────────────────────────────────────────────────────────────────────────────
def _language_of(code):
    """One of LANGUAGES for an interface language code or a system locale name ('zh_CN', 'ja_JP', 'pt_BR', 'de_AT',
    'zh_Hant_HK' …): 'zh' is Simplified Chinese, 'zh_TW' Traditional."""
    parts = str(code or '').strip().replace('-', '_').split('_')
    language = parts[0].lower()
    if language == 'zh':
        rest = {part.lower() for part in parts[1:]}
        return 'zh_TW' if rest & {'tw', 'hk', 'mo', 'hant'} and 'zh_TW' in MORE_TEXTS else 'zh'
    if language == 'pt':
        language = 'pt_BR'
    return language if language in LANGUAGES else 'en'


def set_language(code):
    """The app's interface language: 'en', 'zh_CN', 'ja_JP', 'de', 'pt_BR', 'zh_TW' … (also 'zh', 'ja')."""
    _STATE['language'] = _language_of(code)


def set_caller(name):
    _STATE['caller'] = str(name or '').strip()


def language():
    if _STATE['language']:
        return _STATE['language']
    try:
        from PyQt6.QtCore import QLocale
        name = QLocale.system().name()
    except Exception:
        name = ''
    return _language_of(name)


def _pick(en, zh, ja, key):
    chosen = language()
    return {'en': en, 'zh': zh, 'ja': ja}.get(chosen) or (MORE_TEXTS.get(chosen) or {}).get(key) or en


def text(key, **fmt):
    chosen = _pick(*TEXTS[key], key)
    return chosen.format(**fmt) if fmt else chosen


def _space():
    # (Chinese and Japanese sentences follow each other without a space)
    return '' if language() in _NO_SPACE_BETWEEN_SENTENCES else ' '


def what_it_is(name):
    chosen = _pick(*APPS[name][2], 'app:' + name)
    if language() == 'ja' and chosen[:1].isascii():
        chosen = ' ' + chosen       # 「Broccoli は Mac の…」: a space before a Latin word, as in the rest of the Japanese
    return chosen


# ── what is on this Mac ──────────────────────────────────────────────────────────────────────────────────────
def download_url(name):
    return RELEASES % name


def _bundle(name):
    return APPS[name][0]


def _app_url(name):
    try:
        import AppKit
        return AppKit.NSWorkspace.sharedWorkspace().URLForApplicationWithBundleIdentifier_(_bundle(name))
    except Exception:
        return None


def installed(name):
    """The app is on this Mac: Launch Services knows its bundle id, it is in Applications, or something only it writes
    is in Application Support (an app run from its source has no bundle). Not merely its data folder: another app may
    write into that (Tomato's hand-made tasks go into Broccoli's ScheduledTasks) — found by Tomato's check, 2026-11-28."""
    if _app_url(name) is not None:
        return True
    for folder in APP_FOLDERS:
        if os.path.isdir(os.path.join(folder, name + '.app')):
            return True
    support = os.path.join(os.path.expanduser('~'), 'Library', 'Application Support')
    return any(os.path.exists(os.path.join(support, mark)) for mark in APPS[name][1])


def running(name):
    try:
        import AppKit
        return bool(AppKit.NSRunningApplication.runningApplicationsWithBundleIdentifier_(_bundle(name)))
    except Exception:
        return False


def open_in_background(name, wait=0.0):
    """Opens the app without bringing it to the front. wait > 0: then waits up to that many seconds for it to be
    running. False = it could not be opened (not on this Mac, or it did not start in time)."""
    opened = False
    for arguments in (['-g', '-b', _bundle(name)], ['-g', '-a', name]):
        try:
            if subprocess.run(['/usr/bin/open'] + arguments, capture_output=True, timeout=20).returncode == 0:
                opened = True
                break
        except Exception:
            logging.exception('opening %s failed', name)
    if not opened:
        return False
    end = time.time() + max(0.0, float(wait))
    while wait > 0 and time.time() < end:
        if running(name):
            return True
        time.sleep(0.25)
    return wait <= 0 or running(name)


def open_in_front(name):
    for arguments in (['-b', _bundle(name)], ['-a', name]):
        try:
            if subprocess.run(['/usr/bin/open'] + arguments, capture_output=True, timeout=20).returncode == 0:
                return True
        except Exception:
            logging.exception('opening %s failed', name)
    return False


def open_download_page(name):
    """In the person's default browser (off the UI thread: `open` may take a moment)."""
    url = download_url(name)

    def go():
        try:
            subprocess.run(['/usr/bin/open', url], capture_output=True, timeout=20)
        except Exception:
            logging.exception('opening the download page of %s failed', name)
    threading.Thread(target=go, daemon=True, name='app-family-download').start()
    return True


# ── "Don't show this again" (one small file of the family) ──────────────────────────────────────────────────
def _read_prompts():
    try:
        with open(PROMPTS_FILE, encoding='utf-8') as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_prompts(data):
    try:
        os.makedirs(FAMILY_DIR, exist_ok=True)
        temporary = PROMPTS_FILE + '.tmp-%d' % os.getpid()
        with open(temporary, 'w', encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1)
        os.replace(temporary, PROMPTS_FILE)
    except Exception:
        logging.exception('app_prompts.json could not be written')


def _quiet_key(name, key):
    return '%s → %s: %s' % (_STATE['caller'] or '?', name, key or 'any')


def is_quiet(name, key=''):
    with _LOCK:
        return _quiet_key(name, key) in (_read_prompts().get('quiet') or {})


def set_quiet(name, key='', quiet=True):
    with _LOCK:
        data = _read_prompts()
        quiet_map = dict(data.get('quiet') or {})
        if quiet:
            quiet_map[_quiet_key(name, key)] = time.strftime('%Y-%m-%d %H:%M')
        else:
            quiet_map.pop(_quiet_key(name, key), None)
        data['quiet'] = quiet_map
        _write_prompts(data)


def forget_quiet_for(name):
    """The app is on this Mac now: its "don't show this again" marks go (if it goes again, he is told again)."""
    with _LOCK:
        data = _read_prompts()
        quiet_map = {k: v for k, v in (data.get('quiet') or {}).items() if (' → %s: ' % name) not in k}
        if quiet_map != (data.get('quiet') or {}):
            data['quiet'] = quiet_map
            _write_prompts(data)


# ── the prompt and the grey line ─────────────────────────────────────────────────────────────────────────────
ALERT = {'run': None}       # tests: a stand-in for the system alert — (parent, title, message, labels, default, check, escape)


def _show_alert(parent, title, message, labels, default, check_label, escape_label):
    """(chosen label or None, the checkbox ticked)."""
    if ALERT['run'] is not None:
        return ALERT['run'](parent, title, message, labels, default, check_label, escape_label)
    import glass_kit
    checked = []
    if glass_kit.native_alerts_available():
        try:
            chosen = glass_kit.run_native_alert(parent, title, message, labels, default, check_label=check_label,
                                                check_result=checked, escape_label=escape_label)
            return chosen, bool(checked and checked[0])
        except TypeError:           # an older glass_kit without the checkbox
            chosen = glass_kit.run_native_alert(parent, title, message, labels, default)
            return chosen, False
        except Exception:
            logging.exception('the system alert failed; using the app dialog')
    chosen = glass_kit.ask_broccoli_message(parent, title, message, labels, default, escape_button_text=escape_label)
    return chosen, False


def ask_for_app(parent, name, feature, alternative=None, reason='missing', key='', force=False):
    """The one prompt (see the top of this file). feature: what needs the app, in the caller's interface language
    ("Scheduled tasks"); alternative: (button text, one sentence) the person can do instead, or None; reason:
    'missing' (not on this Mac) or 'unreachable' (on this Mac, but it could not be opened or did not answer);
    key: the feature's own name for "don't show this again" (several places of one feature share it); force: shown
    even after "don't show this again" (a click on the grey line)."""
    if name not in APPS:
        raise ValueError('not one of the family: %r' % name)
    if reason == 'missing' and installed(name):
        forget_quiet_for(name)
    if not force and is_quiet(name, key):
        return 'quiet'
    app = name
    if reason == 'unreachable':
        title = text('title_unreachable', app=app)
        paragraphs = [text('uses', feature=feature, app=app, what=what_it_is(name)) + _space() + text('not_answering', app=app)]
        labels = [text('button_retry'), text('button_open', app=app)]
    else:
        title = text('title_missing', app=app)
        paragraphs = [text('uses', feature=feature, app=app, what=what_it_is(name)) + _space() + text('not_here', app=app),
                      text('download', url=download_url(name))]
        labels = [text('button_download', app=app)]
    if alternative:
        alt_label, alt_sentence = alternative
        paragraphs.append(text('meanwhile', alternative=alt_sentence))
        labels.append(str(alt_label))
    later = text('button_later')
    labels.append(later)
    chosen, ticked = _show_alert(parent, title, '\n\n'.join(paragraphs), labels, labels[0], text('check'), later)
    if ticked:
        set_quiet(name, key)
    if chosen == text('button_download', app=app):
        open_download_page(name)
        return 'download'
    if chosen == text('button_retry'):
        return 'retry'
    if chosen == text('button_open', app=app):
        open_in_front(name)
        return 'open'
    if alternative and chosen == str(alternative[0]):
        return 'alternative'
    return 'later'


def needs_line(name, reason='missing'):
    """The grey line for work that ran by itself and could not use the app (a click on it: ask_for_app(force=True))."""
    return text('line_unreachable' if reason == 'unreachable' else 'line_missing', app=name)
