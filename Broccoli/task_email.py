# -*- coding: utf-8 -*-
"""The result of a scheduled task, sent to the person's mailbox (2026-12-04).

Ryan: "broccoli 新增一个功能，就是定时任务推送到邮箱". What he chose that day:
  · Broccoli sends the message itself, through a sender account the person enters (its address and its app
    password; the passwords are kept in the login keychain, never in the settings file) — no other program is
    needed, and it works with nobody at the Mac. "不应该只能填一个邮箱地址": several addresses to send to, several
    accounts to send from (in order: the first that gets the message out), and a task may have addresses of its own.
  · what is sent: the runs of the task folders, the one-sentence timed items, Broccoli's own daily / weekly /
    monthly reports, and a short message when a run failed or stopped to ask the person something.
  · the message: the answer in full; the files the run made are attached (too large: only named).
  · the settings: Settings › General › Completion alerts, under the reminder.

This file knows nothing of Qt or of Broccoli's windows. It holds:
  addresses and accounts     normalize_recipients / normalize_accounts / server_for
  a task's own rule          <task folder>/email.json  {"send": true, "to": [...]}  (read_task_rule / write_task_rule);
                             the kinds without a folder (OTHER_KINDS) keep theirs in the settings. In Settings
                             a task is ticked for each of the usual addresses (rule_addresses / rule_from_addresses)
  the passwords              KeychainSecrets (one keychain item for all accounts) / MemorySecrets (tests)
  the message                build_message (text + HTML + pictures of the answer + attachments)
  the sending                send_message (one account), send_through (the accounts in order)
  the outbox                 Outbox: a message stays in a file until it is out; tried again for about a day
  all of it together         Mailer

Nothing here runs on the GUI thread except enqueue() (a small file write): rendering, reading the attachments
and the network are the outbox's own thread.
"""
import hashlib
import html as html_lib
import json
import logging
import mimetypes
import os
import re
import smtplib
import socket
import ssl
import threading
import time
import uuid
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

RULE_FILE = 'email.json'
OTHER_KINDS = ('plain', 'report_day', 'report_week', 'report_month')   # 'plain' = the one-sentence timed items
MAX_RECIPIENTS = 20
MAX_ACCOUNTS = 8
MAX_BODY_CHARS = 2_000_000
# most servers take 25 MB a message, and a file is a third larger inside one
MAX_ATTACH_TOTAL = 18 * 1024 * 1024
MAX_INLINE_IMAGE = 4 * 1024 * 1024
MAX_INLINE_IMAGES = 12
CONNECT_TIMEOUT = 30
RETRY_AFTER = (60, 300, 900, 3600, 3 * 3600, 6 * 3600, 12 * 3600)    # then it is given up (about a day)
KEEP_RESULTS = 30
KEEP_SENT_KEYS = 400
SECURITIES = ('ssl', 'starttls')
KEYCHAIN_SERVICE = 'Broccoli Task Email'
KEYCHAIN_ACCOUNT = 'sender-passwords'

# The sending servers of the common mailboxes (the person can always write another one).
SERVERS = {
    'gmail.com': ('smtp.gmail.com', 465, 'ssl'), 'googlemail.com': ('smtp.gmail.com', 465, 'ssl'),
    'icloud.com': ('smtp.mail.me.com', 587, 'starttls'), 'me.com': ('smtp.mail.me.com', 587, 'starttls'),
    'mac.com': ('smtp.mail.me.com', 587, 'starttls'),
    'qq.com': ('smtp.qq.com', 465, 'ssl'), 'vip.qq.com': ('smtp.qq.com', 465, 'ssl'),
    'foxmail.com': ('smtp.qq.com', 465, 'ssl'),
    '163.com': ('smtp.163.com', 465, 'ssl'), '126.com': ('smtp.126.com', 465, 'ssl'),
    'yeah.net': ('smtp.yeah.net', 465, 'ssl'), 'sina.com': ('smtp.sina.com', 465, 'ssl'),
    'sina.cn': ('smtp.sina.cn', 465, 'ssl'), 'sohu.com': ('smtp.sohu.com', 465, 'ssl'),
    '139.com': ('smtp.139.com', 465, 'ssl'), 'aliyun.com': ('smtp.aliyun.com', 465, 'ssl'),
    'yahoo.com': ('smtp.mail.yahoo.com', 465, 'ssl'), 'yahoo.co.jp': ('smtp.mail.yahoo.co.jp', 465, 'ssl'),
    'ymail.com': ('smtp.mail.yahoo.com', 465, 'ssl'), 'aol.com': ('smtp.aol.com', 465, 'ssl'),
    'fastmail.com': ('smtp.fastmail.com', 465, 'ssl'), 'fastmail.fm': ('smtp.fastmail.com', 465, 'ssl'),
    'zoho.com': ('smtp.zoho.com', 465, 'ssl'), 'yandex.com': ('smtp.yandex.com', 465, 'ssl'),
    'naver.com': ('smtp.naver.com', 465, 'ssl'), 'gmx.com': ('mail.gmx.com', 587, 'starttls'),
    'gmx.net': ('mail.gmx.net', 587, 'starttls'), 'mail.com': ('smtp.mail.com', 587, 'starttls'),
    'outlook.com': ('smtp-mail.outlook.com', 587, 'starttls'), 'hotmail.com': ('smtp-mail.outlook.com', 587, 'starttls'),
    'live.com': ('smtp-mail.outlook.com', 587, 'starttls'), 'msn.com': ('smtp-mail.outlook.com', 587, 'starttls'),
    'proton.me': ('smtp.protonmail.ch', 587, 'starttls'), 'protonmail.com': ('smtp.protonmail.ch', 587, 'starttls'),
    'pm.me': ('smtp.protonmail.ch', 587, 'starttls'),
}
# Mailboxes that do not hand out a password for other programs the usual way (looked up 2026-12-04): the
# settings page says so before the person tries. 'outlook' = personal Outlook.com / Hotmail: passwords for
# other programs were switched off on 2024-09-16; 'proton' = a sending token only on a paid plan with an
# address of one's own domain.
NO_APP_PASSWORD = {'outlook.com': 'outlook', 'hotmail.com': 'outlook', 'live.com': 'outlook', 'msn.com': 'outlook',
                   'proton.me': 'proton', 'protonmail.com': 'proton', 'pm.me': 'proton'}

_ADDRESS_RE = re.compile(r'^[^@\s<>(),;:"\'\\]+@[^@\s<>(),;:"\'\\]+\.[^@\s<>(),;:"\'\\.]{2,}$')
_ADDRESS_SPLIT_RE = re.compile(r'[,;，；、\s]+')
_HOST_RE = re.compile(r'^[A-Za-z0-9]([A-Za-z0-9.\-]{0,251}[A-Za-z0-9])?$')


# ── addresses and accounts ──────────────────────────────────────────────────────────────────────────────
def split_addresses(value) -> tuple:
    """What the person typed (addresses separated by commas, semicolons, spaces or lines; or a list) →
    (the addresses, what is not an address). No address twice (letters' case does not count)."""
    if isinstance(value, (list, tuple)):
        parts = [piece for item in value for piece in _ADDRESS_SPLIT_RE.split(str(item or ''))]
    else:
        parts = _ADDRESS_SPLIT_RE.split(str(value or ''))
    good, bad, seen = [], [], set()
    for part in parts:
        part = part.strip().strip('<>')
        if not part:
            continue
        if _ADDRESS_RE.match(part) and len(part) <= 254:
            if part.lower() not in seen:
                seen.add(part.lower())
                good.append(part)
        elif part not in bad:
            bad.append(part)
    return good, bad


def normalize_recipients(raw) -> list:
    return split_addresses(raw)[0][:MAX_RECIPIENTS]


def address_domain(address) -> str:
    return str(address or '').rsplit('@', 1)[-1].strip().lower() if '@' in str(address or '') else ''


def server_for(address) -> dict:
    """The sending server of an address: {'host', 'port', 'security', 'known'}. An address of a domain not in the
    list gets a guess (smtp.<domain>, 465) the person can change; known says which it is."""
    domain = address_domain(address)
    if domain in SERVERS:
        host, port, security = SERVERS[domain]
        return {'host': host, 'port': port, 'security': security, 'known': True}
    return {'host': 'smtp.' + domain if domain else '', 'port': 465, 'security': 'ssl', 'known': False}


def no_app_password_kind(address) -> str:
    """'' / 'outlook' / 'proton': a mailbox that does not give a password for other programs the usual way."""
    return NO_APP_PASSWORD.get(address_domain(address), '')


def normalize_accounts(raw) -> list:
    """The sender accounts, in the order they are tried: {'id', 'address', 'host', 'port', 'security',
    'username'}. An account without a usable address or server is dropped; an address is there once."""
    out, seen_ids, seen_addresses = [], set(), set()
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        addresses, _bad = split_addresses(str(item.get('address', '') or ''))
        if not addresses or addresses[0].lower() in seen_addresses:
            continue
        address = addresses[0]
        guess = server_for(address)
        host = str(item.get('host', '') or '').strip().lower() or guess['host']
        if not _HOST_RE.match(host):
            continue
        try:
            port = int(item.get('port') or guess['port'])
        except (TypeError, ValueError):
            port = guess['port']
        if not 1 <= port <= 65535:
            port = guess['port']
        security = str(item.get('security', '') or '').strip().lower()
        if security not in SECURITIES:
            security = 'starttls' if port == 587 else 'ssl'
        identifier = re.sub(r'[^A-Za-z0-9_-]+', '', str(item.get('id', '') or ''))[:32]
        if not identifier or identifier in seen_ids:
            identifier = uuid.uuid4().hex[:12]
        seen_ids.add(identifier)
        seen_addresses.add(address.lower())
        username = ' '.join(str(item.get('username', '') or '').split())[:254] or address
        out.append({'id': identifier, 'address': address, 'host': host, 'port': port, 'security': security,
                    'username': username})
        if len(out) >= MAX_ACCOUNTS:
            break
    return out


# ── which runs are sent, and to whom ────────────────────────────────────────────────────────────────────
def normalize_rule(raw) -> dict:
    """One task's (or one kind's) own rule: {'send': bool, 'to': [...]} — mailed to exactly the addresses in 'to'.
    Nothing said, or no address = NOT mailed (Ryan 2026-12-05: "默认肯定是全部都没有嘛" — before, nothing said
    meant every usual address, and a new task's report went to his friends and family)."""
    raw = raw if isinstance(raw, dict) else {}
    to = normalize_recipients(raw.get('to'))
    send = raw.get('send') is not False and bool(to)
    return {'send': send, 'to': to if send else []}


def rule_is_default(rule) -> bool:
    """A rule that mails nothing: the same as no rule at all (no file is kept for it)."""
    return not normalize_rule(rule)['send']


def normalize_rules(raw) -> dict:
    """The rules of the kinds without a folder: {kind: rule}; only the ones that say something."""
    out = {}
    for kind in OTHER_KINDS:
        if isinstance(raw, dict) and isinstance(raw.get(kind), dict):
            rule = normalize_rule(raw[kind])
            if not rule_is_default(rule):
                out[kind] = rule
    return out


def read_task_rule(folder) -> dict:
    try:
        with open(os.path.join(str(folder or ''), RULE_FILE), encoding='utf-8') as handle:
            return normalize_rule(json.load(handle))
    except (OSError, ValueError):
        return normalize_rule(None)


def write_task_rule(folder, send=None, to=None) -> dict:
    """Changes a task's own rule (None = that part stays). Addresses given = it goes to those; send=False = it is
    not mailed. A rule that mails nothing has no file."""
    rule = read_task_rule(folder)
    if to is not None:
        rule['to'] = normalize_recipients(to)
        rule['send'] = bool(rule['to'])
    if send is not None:
        rule['send'] = bool(send) and bool(rule['to'])
    path = os.path.join(str(folder), RULE_FILE)
    if rule_is_default(rule):
        try:
            os.remove(path)
        except OSError:
            pass
        return rule
    with open(path + '.tmp', 'w', encoding='utf-8') as handle:
        json.dump(rule, handle, ensure_ascii=False, indent=1)
        handle.write('\n')
    os.replace(path + '.tmp', path)
    return rule


def rule_addresses(rule, usual) -> list:
    """The addresses of the usual ones a task with this rule goes to, in the usual order ([] = it is not mailed).
    This is what the settings page ticks: one button per usual address. An address added to the usual ones
    later is in no task's list until the person ticks it there."""
    rule, usual = normalize_rule(rule), normalize_recipients(usual)
    own = {address.lower() for address in rule['to']}
    return [address for address in usual if address.lower() in own]


def rule_from_addresses(addresses, usual) -> dict:
    """The rule of a task that goes to exactly these of the usual addresses (none = not mailed). Ticking all of
    them is exactly those: an address added later is not in it."""
    usual = normalize_recipients(usual)
    wanted = {address.lower() for address in normalize_recipients(addresses)}
    chosen = [address for address in usual if address.lower() in wanted]
    return {'send': bool(chosen), 'to': chosen}


def rule_without(rule, address) -> dict:
    """The rule after one of the usual addresses was taken away for good: a task that went only there is not
    mailed any more."""
    rule = normalize_rule(rule)
    left = [item for item in rule['to'] if item.lower() != str(address or '').lower()]
    if left == rule['to']:
        return rule
    return {'send': bool(left), 'to': left}


def recipients_for(rule, usual) -> list:
    """Who gets the message of a run with this rule ([] = it is not sent): the rule's own addresses that are
    still among the usual ones — never an address the person did not tick for it."""
    return rule_addresses(rule, usual)


# ── the passwords ───────────────────────────────────────────────────────────────────────────────────────
class MemorySecrets:
    """The passwords in memory only (tests; also what a keychain that cannot be used falls back to for
    this run of the program, so that a test message can still be sent)."""

    def __init__(self, initial=None):
        self._values = dict(initial or {})

    def available(self) -> bool:
        return True

    def get(self, account_id) -> str:
        return str(self._values.get(str(account_id), '') or '')

    def set_many(self, changes: dict, keep=None) -> bool:
        for key, value in (changes or {}).items():
            if value:
                self._values[str(key)] = str(value)
            else:
                self._values.pop(str(key), None)
        if keep is not None:
            for key in [key for key in self._values if key not in set(keep)]:
                self._values.pop(key, None)
        return True


class KeychainSecrets:
    """The sender accounts' passwords: ONE item in the login keychain ({account id: password} as JSON), read
    once per run of the program. One item, so that macOS asks at most once when another copy of Broccoli
    (the packaged app / the one run from source) made it."""

    def __init__(self, service=KEYCHAIN_SERVICE, account=KEYCHAIN_ACCOUNT):
        self.service, self.account = service, account
        self._lock = threading.Lock()
        self._cache = None

    @staticmethod
    def available() -> bool:
        """The home folder holds a keychain. Without one (a home that is not the person's own, as in a test
        run) a keychain call brings up the system's "Keychain Not Found" window — so none is made then."""
        folder = os.path.join(os.path.expanduser('~'), 'Library', 'Keychains')
        try:
            return any(name.endswith(('.keychain-db', '.keychain')) for name in os.listdir(folder))
        except OSError:
            return False

    def _query(self, with_data=False) -> dict:
        import Security
        query = {Security.kSecClass: Security.kSecClassGenericPassword,
                 Security.kSecAttrService: self.service, Security.kSecAttrAccount: self.account}
        if with_data:
            query[Security.kSecReturnData] = True
            query[Security.kSecMatchLimit] = Security.kSecMatchLimitOne
        return query

    def _read(self):
        """{id: password}, or None when the keychain could not be read."""
        if not self.available():
            return None
        try:
            import Security
            status, data = Security.SecItemCopyMatching(self._query(with_data=True), None)
        except Exception:
            logging.exception('Reading the sender passwords from the keychain failed.')
            return None
        if int(status) == -25300:       # errSecItemNotFound
            return {}
        if int(status) != 0 or data is None:
            logging.warning('The keychain did not give the sender passwords (status %s).', status)
            return None
        try:
            with memoryview(data) as view:      # (never bytes(data): PyObjC then keeps the data alive for ever)
                raw = view.tobytes()
            values = json.loads(raw.decode('utf-8'))
            return {str(k): str(v) for k, v in values.items() if v} if isinstance(values, dict) else {}
        except Exception:
            logging.exception('The sender passwords in the keychain could not be understood.')
            return None

    def _write(self, values: dict) -> bool:
        if not self.available():
            return False
        try:
            import Foundation
            import Security
            raw = json.dumps(values).encode('utf-8')
            data = Foundation.NSData.dataWithBytes_length_(raw, len(raw))
            status = Security.SecItemUpdate(self._query(), {Security.kSecValueData: data})
            if isinstance(status, tuple):
                status = status[0]
            if int(status) == -25300:
                item = self._query()
                item[Security.kSecValueData] = data
                item[Security.kSecAttrLabel] = self.service
                status = Security.SecItemAdd(item, None)
                if isinstance(status, tuple):
                    status = status[0]
            return int(status) == 0
        except Exception:
            logging.exception('Saving the sender passwords in the keychain failed.')
            return False

    def _values(self):
        if self._cache is None:
            self._cache = self._read()
        return self._cache

    def get(self, account_id) -> str:
        with self._lock:
            values = self._values()
            return str((values or {}).get(str(account_id), '') or '')

    def set_many(self, changes: dict, keep=None) -> bool:
        """Puts in / takes out passwords ('' = take out); keep = the ids of the accounts there are now: the
        passwords of accounts that are gone go too. False = the keychain could not be written (the new
        passwords then stay for this run of the program only)."""
        with self._lock:
            values = self._values()
            readable = values is not None
            new = dict(values or {})
            for key, value in (changes or {}).items():
                if value:
                    new[str(key)] = str(value)
                else:
                    new.pop(str(key), None)
            if keep is not None:
                for key in [key for key in new if key not in set(keep)]:
                    new.pop(key, None)
            if new == (values or {}) and readable:
                return True
            ok = readable and self._write(new)
            self._cache = new        # also when it could not be written: usable until the program ends
            return ok


# ── the message ─────────────────────────────────────────────────────────────────────────────────────────
_BODY_STYLE = ("max-width:760px;margin:0 auto;padding:20px 18px;font-family:-apple-system,BlinkMacSystemFont,"
               "'Helvetica Neue',Helvetica,Arial,'PingFang SC','Hiragino Sans','Microsoft YaHei',sans-serif;"
               "font-size:15px;line-height:1.6;color:#1d1d1f;")
_TAG_STYLES = {
    'table': 'border-collapse:collapse;margin:12px 0;font-size:14px;',
    'th': 'border:1px solid #d2d2d7;padding:6px 10px;background:#f5f5f7;text-align:left;',
    'td': 'border:1px solid #d2d2d7;padding:6px 10px;vertical-align:top;',
    'pre': 'background:#f5f5f7;border-radius:8px;padding:12px 14px;overflow-x:auto;font-size:13px;line-height:1.45;',
    'code': "font-family:Menlo,Monaco,Consolas,monospace;font-size:13px;",
    'blockquote': 'margin:12px 0;padding:2px 14px;border-left:3px solid #d2d2d7;color:#515154;',
    'h1': 'font-size:22px;line-height:1.3;margin:22px 0 10px;',
    'h2': 'font-size:19px;line-height:1.3;margin:20px 0 8px;',
    'h3': 'font-size:16px;line-height:1.3;margin:18px 0 6px;',
    'h4': 'font-size:15px;line-height:1.3;margin:16px 0 6px;',
    'img': 'max-width:100%;height:auto;',
    'hr': 'border:none;border-top:1px solid #d2d2d7;margin:18px 0;',
    'a': 'color:#0066cc;',
}
_TAG_RE = re.compile(r'<(' + '|'.join(_TAG_STYLES) + r')(\s[^<>]*?)?(/?)>', re.I)
_STYLE_ATTR_RE = re.compile(r'\sstyle\s*=\s*"([^"]*)"', re.I)
_IMG_SRC_RE = re.compile(r'(<img\b[^<>]*?\ssrc\s*=\s*")([^"]+)(")', re.I)
# what has no place in a message (a mail program would drop it anyway; an answer may carry it as raw HTML)
_ACTIVE_HTML_RE = re.compile(r'<(script|style|iframe|object|embed)\b.*?</\1\s*>|<(script|style|iframe|object|embed|link|meta|base)\b[^<>]*>',
                             re.I | re.S)
_IMAGE_TYPES = {'.png': 'png', '.jpg': 'jpeg', '.jpeg': 'jpeg', '.gif': 'gif', '.webp': 'webp'}


def default_markdown_to_html(text) -> str:
    """Markdown → HTML for a mail program: tables and code blocks, no colouring that needs a style sheet.
    Bold is read the way Broccoli's answers show it (markdown_preview.markdown2_html: "**结论：**先不买" is bold)."""
    extras = ['fenced-code-blocks', 'highlightjs-lang', 'tables', 'strike', 'task_list', 'cuddled-lists',
              'code-friendly', 'footnotes']
    try:
        from markdown_preview import markdown2_html
        return markdown2_html(str(text or ''), extras=extras)
    except ImportError:
        pass
    try:
        import markdown2
        return markdown2.markdown(str(text or ''), extras=extras)
    except Exception:
        return '<pre>' + html_lib.escape(str(text or '')) + '</pre>'


def _with_inline_styles(fragment: str) -> str:
    """Mail programs drop style sheets: every table, cell, code block … carries its own style."""
    def styled(match):
        tag, attributes, closing = match.group(1), match.group(2) or '', match.group(3)
        style = _TAG_STYLES[tag.lower()]
        own = _STYLE_ATTR_RE.search(attributes)
        if own:
            attributes = _STYLE_ATTR_RE.sub(lambda m: ' style="%s%s"' % (style, m.group(1)), attributes, count=1)
        else:
            attributes += ' style="%s"' % style
        return '<%s%s%s>' % (tag, attributes, closing)
    return _TAG_RE.sub(styled, fragment)


def _local_image_path(source: str) -> str:
    source = html_lib.unescape(str(source or '').strip())
    if source.startswith('file://'):
        from urllib.parse import unquote, urlparse
        source = unquote(urlparse(source).path)
    if not source.startswith('/'):
        return ''
    return source if os.path.splitext(source)[1].lower() in _IMAGE_TYPES else ''


def _inline_local_pictures(fragment: str) -> tuple:
    """A picture of the answer that is a file on this Mac goes into the message (shown in its place).
    → (the HTML, [(content id, path)])"""
    found, by_path = [], {}

    def swap(match):
        path = _local_image_path(match.group(2))
        try:
            usable = bool(path) and os.path.isfile(path) and 0 < os.path.getsize(path) <= MAX_INLINE_IMAGE
        except OSError:
            usable = False
        if not usable or (path not in by_path and len(found) >= MAX_INLINE_IMAGES):
            return match.group(0)
        if path not in by_path:
            by_path[path] = 'pic%d.%s@broccoli' % (len(found) + 1, uuid.uuid4().hex[:10])
            found.append((by_path[path], path))
        return match.group(1) + 'cid:' + by_path[path] + match.group(3)
    return _IMG_SRC_RE.sub(swap, fragment), found


def render_html(markdown_text, notice='', footer='', left_out=None, markdown_to_html=None) -> tuple:
    """The message as HTML → (html, [(content id, path)] of the pictures put into it)."""
    convert = markdown_to_html or default_markdown_to_html
    try:
        body = convert(str(markdown_text or ''))
    except Exception:
        logging.exception('The answer could not be laid out for the message; it is sent as plain text.')
        body = '<pre>' + html_lib.escape(str(markdown_text or '')) + '</pre>'
    body, pictures = _inline_local_pictures(_with_inline_styles(_ACTIVE_HTML_RE.sub('', body)))
    parts = []
    if notice:
        parts.append('<p style="margin:0 0 16px;padding:10px 14px;background:#fff4e5;border-radius:8px;'
                     'color:#7a4b00;">%s</p>' % html_lib.escape(str(notice)).replace('\n', '<br>'))
    parts.append(body)
    for line in left_out or []:
        parts.append('<p style="color:#8e8e93;font-size:13px;margin:10px 0 0;">%s</p>' % html_lib.escape(str(line)))
    if footer:
        parts.append('<hr style="%s"><p style="color:#8e8e93;font-size:12px;margin:0;">%s</p>'
                     % (_TAG_STYLES['hr'], html_lib.escape(str(footer)).replace('\n', '<br>')))
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1"></head>'
            '<body style="margin:0;padding:0;background:#ffffff;"><div style="%s">%s</div></body></html>'
            % (_BODY_STYLE, '\n'.join(parts)))
    return page, pictures


def render_text(markdown_text, notice='', footer='', left_out=None) -> str:
    parts = [str(notice).strip()] if notice else []
    parts.append(str(markdown_text or '').strip())
    parts += [str(line) for line in left_out or []]
    if footer:
        parts.append('-- \n' + str(footer).strip())
    return '\n\n'.join(part for part in parts if part) + '\n'


def size_words(size) -> str:
    size = max(0, int(size or 0))
    if size >= 1024 * 1024:
        return '%.1f MB' % (size / (1024 * 1024))
    return '%d KB' % max(1, round(size / 1024))


def pick_attachments(files, limit=MAX_ATTACH_TOTAL) -> tuple:
    """The files that go with the message, in their order, as long as they fit.
    files: [{'path', 'name'}] → ([{'path', 'name', 'size'}], [{'name', 'size', 'why': 'large' | 'missing'}])"""
    chosen, left, used, names, paths = [], [], 0, set(), set()
    for item in files or []:
        path = str((item or {}).get('path', '') or '').strip()
        name = str((item or {}).get('name', '') or '').strip() or os.path.basename(path)
        real = os.path.normpath(path) if path else ''
        if not real or real in paths:
            continue
        paths.add(real)
        try:
            if not os.path.isfile(path):
                raise OSError
            size = os.path.getsize(path)
        except OSError:
            left.append({'name': name, 'size': 0, 'why': 'missing'})
            continue
        if used + size > limit:
            left.append({'name': name, 'size': size, 'why': 'large'})
            continue
        base, extension = os.path.splitext(name)
        number = 2
        while name.lower() in names:       # two files of one name: the second is "name (2).ext"
            name = '%s (%d)%s' % (base, number, extension)
            number += 1
        names.add(name.lower())
        used += size
        chosen.append({'path': path, 'name': name, 'size': size})
    return chosen, left


def build_message(sender, recipients, subject, text, html='', pictures=None, attachments=None,
                  sender_name='Broccoli') -> EmailMessage:
    """One message: plain text, the same as HTML with its pictures, then the attached files."""
    message = EmailMessage()
    message['From'] = formataddr((sender_name, sender))
    message['To'] = ', '.join(recipients)
    message['Subject'] = ' '.join(str(subject or '').split())[:250] or 'Broccoli'
    message['Date'] = formatdate(localtime=True)
    message['Message-ID'] = make_msgid(domain=address_domain(sender) or 'localhost')
    message['Auto-Submitted'] = 'auto-generated'       # (so that no vacation notice answers it)
    message.set_content(str(text or ''))
    if html:
        message.add_alternative(html, subtype='html')
        page = message.get_payload()[-1]
        for content_id, path in pictures or []:
            try:
                with open(path, 'rb') as handle:
                    data = handle.read()
            except OSError:
                continue
            page.add_related(data, maintype='image', subtype=_IMAGE_TYPES.get(os.path.splitext(path)[1].lower(), 'png'),
                             cid='<%s>' % content_id, filename=os.path.basename(path), disposition='inline')
    for item in attachments or []:
        try:
            with open(item['path'], 'rb') as handle:
                data = handle.read()
        except OSError:
            continue
        kind = mimetypes.guess_type(item['name'])[0] or 'application/octet-stream'
        maintype, _slash, subtype = kind.partition('/')
        message.add_attachment(data, maintype=maintype, subtype=subtype or 'octet-stream', filename=item['name'])
    return message


# ── the sending ─────────────────────────────────────────────────────────────────────────────────────────
class SendError(Exception):
    """kind: 'sign_in' (the server refused the name or password) | 'network' (no connection, no answer) |
    'refused' (the server would not take the message or an address) | 'setup' (server, port or security do
    not fit; no password) | 'other'. detail: the server's or the system's own words."""

    def __init__(self, kind, detail=''):
        super().__init__('%s: %s' % (kind, detail))
        self.kind, self.detail = kind, str(detail or '')


def _server_words(error) -> str:
    text = getattr(error, 'smtp_error', None)
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'replace')
    code = getattr(error, 'smtp_code', None)
    words = ' '.join(str(text if text else error).split())
    return ('%s %s' % (code, words)).strip() if code else words


_GROUPED_APP_PASSWORD_RE = re.compile(r'^[a-z]{4}( [a-z]{4}){3}$')


def plain_app_password(password) -> str:
    """Google shows its app passwords as four groups of four letters with spaces between ("abcd efgh ijkl
    mnop"); the password is the sixteen letters. Pasted with the spaces, they are taken out here."""
    password = str(password or '').strip()
    return password.replace(' ', '') if _GROUPED_APP_PASSWORD_RE.match(password) else password


def send_message(account, password, message, recipients, timeout=CONNECT_TIMEOUT, context=None) -> dict:
    """Sends through one account. → {address the server refused: its words} (usually empty). Raises SendError."""
    host, port = account['host'], int(account['port'])
    password = plain_app_password(password)
    if not password:
        raise SendError('setup', 'no password')
    context = context or ssl.create_default_context()
    server = None
    try:
        # "[127.0.0.1]" as this computer's name: asking the system for it can take many seconds on a Mac, and
        # the Mac's name stays out of the message's path
        if account.get('security') == 'starttls':
            server = smtplib.SMTP(host, port, timeout=timeout, local_hostname='[127.0.0.1]')
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
        else:
            server = smtplib.SMTP_SSL(host, port, timeout=timeout, context=context, local_hostname='[127.0.0.1]')
            server.ehlo()
        server.login(account.get('username') or account['address'], password)
        refused = server.send_message(message, from_addr=account['address'], to_addrs=list(recipients))
        return {address: _server_words(type('E', (), {'smtp_code': code, 'smtp_error': words})())
                for address, (code, words) in (refused or {}).items()}
    except SendError:
        raise
    except smtplib.SMTPAuthenticationError as error:
        raise SendError('sign_in', _server_words(error))
    except (smtplib.SMTPRecipientsRefused,) as error:
        words = '; '.join('%s: %s %s' % (address, code, text.decode('utf-8', 'replace') if isinstance(text, bytes) else text)
                          for address, (code, text) in (error.recipients or {}).items())
        raise SendError('refused', ' '.join(words.split()))
    except (smtplib.SMTPSenderRefused, smtplib.SMTPDataError) as error:
        raise SendError('refused', _server_words(error))
    except smtplib.SMTPNotSupportedError as error:
        raise SendError('setup', _server_words(error))
    except ssl.SSLCertVerificationError as error:
        raise SendError('setup', 'certificate: ' + ' '.join(str(error).split()))
    except ssl.SSLError as error:
        raise SendError('setup', ' '.join(str(error).split()))
    except (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError, socket.timeout, TimeoutError, OSError) as error:
        raise SendError('network', _server_words(error))
    except smtplib.SMTPException as error:
        raise SendError('other', _server_words(error))
    finally:
        if server is not None:
            try:
                server.quit()
            except Exception:
                try:
                    server.close()
                except Exception:
                    pass


def send_through(accounts, password_of, make_message, recipients, timeout=CONNECT_TIMEOUT, context=None) -> dict:
    """The accounts in order: the first that gets the message out. make_message(account) → the message with
    that account as its sender. → {'ok': True, 'account', 'refused': {...}} or
    {'ok': False, 'errors': [{'account', 'kind', 'detail'}]}"""
    errors = []
    for account in accounts or []:
        try:
            refused = send_message(account, password_of(account['id']), make_message(account), recipients,
                                   timeout=timeout, context=context)
            return {'ok': True, 'account': account['address'], 'refused': refused, 'errors': errors}
        except SendError as error:
            logging.warning('Mail through %s (%s:%s) did not go out: %s', account['address'], account['host'],
                            account['port'], error)
            errors.append({'account': account['address'], 'kind': error.kind, 'detail': error.detail})
        except Exception as error:
            logging.exception('Mail through %s failed.', account.get('address'))
            errors.append({'account': account.get('address', ''), 'kind': 'other', 'detail': ' '.join(str(error).split())})
    if not accounts:
        errors.append({'account': '', 'kind': 'setup', 'detail': 'no sender account'})
    return {'ok': False, 'errors': errors}


# ── the outbox ──────────────────────────────────────────────────────────────────────────────────────────
class Outbox:
    """Messages still to send, kept in a file so that a message survives no network, a wrong password and a
    restart. deliver(entry) → {'ok': bool, 'account': str, 'errors': [...]} is called on the outbox's own
    thread. A message that does not go out is tried again after RETRY_AFTER; after the last of those it is
    given up and told (results). One key is sent once."""

    def __init__(self, path, deliver, clock=time.time, listener=None, retry_after=RETRY_AFTER, threaded=True):
        self.path, self.deliver, self.clock = path, deliver, clock
        self.listener = listener             # called with the newest result (any thread)
        self.retry_after = tuple(retry_after)
        self.threaded = threaded
        self._lock = threading.RLock()
        self._wake = threading.Event()
        self._thread = None
        self._stop = False
        self._state = self._load()

    # the file
    def _load(self) -> dict:
        try:
            with open(self.path, encoding='utf-8') as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            data = {}
        data = data if isinstance(data, dict) else {}
        return {'entries': [e for e in data.get('entries') or [] if isinstance(e, dict) and e.get('id')],
                'results': [r for r in data.get('results') or [] if isinstance(r, dict)][:KEEP_RESULTS],
                'sent_keys': [str(k) for k in data.get('sent_keys') or []][-KEEP_SENT_KEYS:]}

    def _save(self):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as handle:
            json.dump(self._state, handle, ensure_ascii=False)
        os.replace(self.path + '.tmp', self.path)

    # what the rest of the program calls
    def enqueue(self, entry: dict) -> bool:
        """False = a message with this key is waiting or was sent already."""
        entry = dict(entry)
        key = str(entry.get('key', '') or '') or uuid.uuid4().hex
        with self._lock:
            if key in self._state['sent_keys'] or any(e.get('key') == key for e in self._state['entries']):
                return False
            entry.update(id=uuid.uuid4().hex, key=key, created=self.clock(), tries=0, next_at=0.0, last_error='')
            entry['body'] = str(entry.get('body', '') or '')[:MAX_BODY_CHARS]
            self._state['entries'].append(entry)
            self._save()
        self.start()
        self._wake.set()
        return True

    def kick(self):
        """Try the waiting ones now (the accounts were changed, a test message went through)."""
        with self._lock:
            for entry in self._state['entries']:
                entry['next_at'] = 0.0
            waiting = bool(self._state['entries'])
        if waiting:
            self.start()
            self._wake.set()

    def pending(self) -> list:
        with self._lock:
            return [dict(entry) for entry in self._state['entries']]

    def results(self) -> list:
        with self._lock:
            return [dict(result) for result in self._state['results']]

    def has_entries(self) -> bool:
        with self._lock:
            return bool(self._state['entries'])

    def start(self):
        if not self.threaded:
            return
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return
            self._stop = False
            self._thread = threading.Thread(target=self._work, name='broccoli-task-email', daemon=True)
            self._thread.start()

    def stop(self):
        self._stop = True
        self._wake.set()

    # the work
    def _work(self):
        while not self._stop:
            try:
                wait = self.run_due()
            except Exception:
                logging.exception('The mail outbox failed; it goes on in a minute.')
                wait = 60.0
            if wait is None:
                return                     # nothing waits: the thread ends, enqueue() starts a new one
            self._wake.wait(timeout=max(1.0, min(wait, 3600.0)))
            self._wake.clear()

    def run_due(self):
        """Sends what is due. → seconds until the next one is due (None = nothing waits)."""
        while True:
            now = self.clock()
            with self._lock:
                due = next((dict(e) for e in self._state['entries'] if float(e.get('next_at', 0) or 0) <= now), None)
                if due is None:
                    times = [float(e.get('next_at', 0) or 0) for e in self._state['entries']]
                    return (min(times) - now) if times else None
            try:
                outcome = self.deliver(due) or {}
            except Exception as error:
                logging.exception('Sending a message from the outbox failed.')
                outcome = {'ok': False, 'errors': [{'account': '', 'kind': 'other', 'detail': str(error)}]}
            self._settle(due, outcome)

    def _settle(self, due: dict, outcome: dict):
        errors = [e for e in outcome.get('errors') or [] if isinstance(e, dict)]
        result = {'at': self.clock(), 'subject': str(due.get('subject', '') or ''), 'to': list(due.get('to') or []),
                  'account': str(outcome.get('account', '') or ''), 'errors': errors,
                  'refused': dict(outcome.get('refused') or {}), 'left_out': list(outcome.get('left_out') or [])}
        with self._lock:
            entry = next((e for e in self._state['entries'] if e.get('id') == due.get('id')), None)
            if entry is None:
                return
            if outcome.get('ok'):
                self._state['entries'].remove(entry)
                self._state['sent_keys'] = (self._state['sent_keys'] + [entry['key']])[-KEEP_SENT_KEYS:]
                result['state'] = 'sent'
            else:
                entry['tries'] = int(entry.get('tries', 0) or 0) + 1
                entry['last_error'] = '; '.join('%s %s' % (e.get('kind', ''), e.get('detail', '')) for e in errors)[:500]
                if entry['tries'] > len(self.retry_after):
                    self._state['entries'].remove(entry)
                    result['state'] = 'given_up'
                else:
                    entry['next_at'] = self.clock() + self.retry_after[entry['tries'] - 1]
                    result['state'] = 'waiting'
                    result['next_at'] = entry['next_at']
            self._state['results'] = ([result] + self._state['results'])[:KEEP_RESULTS]
            self._save()
        if result['state'] == 'sent':
            logging.info('Mail "%s" went out through %s to %s.', result['subject'], result['account'], ', '.join(result['to']))
        else:
            logging.warning('Mail "%s" did not go out (%s): %s', result['subject'], result['state'], due.get('last_error') or errors)
        if self.listener is not None:
            try:
                self.listener(dict(result))
            except Exception:
                logging.exception('Telling the result of a message failed.')


# ── all of it together ──────────────────────────────────────────────────────────────────────────────────
class Mailer:
    """accounts() → the sender accounts as they are now; secrets: where their passwords are."""

    def __init__(self, outbox_path, accounts, secrets, markdown_to_html=None, context=None, clock=time.time,
                 listener=None, retry_after=RETRY_AFTER, threaded=True, timeout=CONNECT_TIMEOUT):
        self.accounts, self.secrets = accounts, secrets
        self.markdown_to_html, self.context, self.timeout = markdown_to_html, context, timeout
        self.session_passwords = {}        # typed in Settings and not saved yet (a test message uses them)
        self.outbox = Outbox(outbox_path, self._deliver, clock=clock, listener=listener, retry_after=retry_after,
                             threaded=threaded)

    def password_of(self, account_id) -> str:
        return str(self.session_passwords.get(str(account_id), '') or '') or self.secrets.get(account_id)

    def ready(self) -> bool:
        """There is a sender account with a password."""
        return any(self.password_of(account['id']) for account in normalize_accounts(self.accounts()))

    def queue(self, key, subject, body, to, notice='', footer='', files=None) -> bool:
        """Puts a message into the outbox (any thread; a small file write). files: [{'path', 'name'}]."""
        to = normalize_recipients(to)
        if not to:
            return False
        return self.outbox.enqueue({'key': key, 'subject': str(subject or ''), 'body': str(body or ''), 'to': to,
                                    'notice': str(notice or ''), 'footer': str(footer or ''),
                                    'files': [dict(item) for item in files or [] if isinstance(item, dict)]})

    def compose(self, entry, left_out_words=None):
        """An outbox entry → make_message(account), and what was left out of the attachments."""
        attachments, left = pick_attachments(entry.get('files'))
        words = left_out_words or default_left_out_words
        left_lines = [words(item) for item in left]
        page, pictures = render_html(entry.get('body'), entry.get('notice'), entry.get('footer'), left_lines,
                                     self.markdown_to_html)
        text = render_text(entry.get('body'), entry.get('notice'), entry.get('footer'), left_lines)

        def make_message(account):
            return build_message(account['address'], entry.get('to') or [], entry.get('subject'), text, page,
                                 pictures, attachments)
        return make_message, left

    left_out_words = None      # the program sets its own (translated) wording

    def _deliver(self, entry) -> dict:
        make_message, left = self.compose(entry, self.left_out_words)
        outcome = send_through(normalize_accounts(self.accounts()), self.password_of, make_message,
                               entry.get('to') or [], timeout=self.timeout, context=self.context)
        outcome['left_out'] = [item['name'] for item in left]
        return outcome

    def send_test(self, accounts, to, subject, body, footer='') -> list:
        """A test message through EACH of the accounts (not only the first that works), now, on the calling
        thread. → [{'account', 'ok', 'kind', 'detail'}]"""
        out = []
        to = normalize_recipients(to)
        for account in normalize_accounts(accounts):
            page, pictures = render_html(body, '', footer, None, self.markdown_to_html)
            message = build_message(account['address'], to, subject, render_text(body, '', footer), page, pictures)
            try:
                refused = send_message(account, self.password_of(account['id']), message, to, timeout=self.timeout,
                                       context=self.context)
                if refused:
                    out.append({'account': account['address'], 'ok': False, 'kind': 'refused',
                                'detail': '; '.join('%s: %s' % pair for pair in refused.items())})
                else:
                    out.append({'account': account['address'], 'ok': True, 'kind': '', 'detail': ''})
            except SendError as error:
                out.append({'account': account['address'], 'ok': False, 'kind': error.kind, 'detail': error.detail})
            except Exception as error:
                logging.exception('The test message through %s failed.', account['address'])
                out.append({'account': account['address'], 'ok': False, 'kind': 'other', 'detail': str(error)})
        return out


def default_left_out_words(item) -> str:
    if item.get('why') == 'missing':
        return 'Not attached (the file is gone): %s' % item.get('name', '')
    return 'Not attached (too large for a message): %s, %s' % (item.get('name', ''), size_words(item.get('size')))


def run_key(*parts) -> str:
    """A short key for "this message of this run" (one key is sent once)."""
    return hashlib.sha1('\n'.join(str(part) for part in parts).encode('utf-8')).hexdigest()[:24]
