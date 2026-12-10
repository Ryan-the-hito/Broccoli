# -*- coding: utf-8 -*-
"""What is kept from one run to the next is tidied, so that it does not only grow (2026-12-07).

Ryan, of a daily task whose files grew every run: "你不能一直往里面只加东西不剪东西，这是不可以的。像我们的长期记忆，
它还有自动压缩记忆这样一个功能…像这种长时期的任务，特别是上一期会给下一期留下历史的这种类型…都应该有类似的这种功能";
then "B 吧，记忆和知识库也一样，一并做了". Asked whether to cut or to summarize like the main agent: summarize first,
cut second — what is recent stays word for word, what is older becomes a short summary, only what is certainly of
no use goes, and a full copy is kept first, so nothing is lost for good.

One rule for every place. Broccoli uses it for:
  · the files a scheduled task reads at the start of a run and writes back at its end (tidy_task_folder, after a
    run of the task): the files in the task folder that the task's instructions name — not task.md / format.md,
    not one run's own dated result ("runs/2026-12-05 报告.md" does not grow)
  · the person's permanent memory (nightly, once a week; the main file)
  · the dated memory notes: those about to expire are folded into a digest of their month (digest_messages)
  · the Wiki: entries that are one thing are merged, passing mentions long gone are removed (wiki_tidy_messages)

How a text is tidied (tidy_text):
  1. Only when it is long (over a size) and was not tidied in the last TIDY_EVERY_DAYS days (due).
  2. The model gets the text with its lines numbered, what the text is (`about`) and the rules (TIDY_SYSTEM). It
     does not write the text again: it names line ranges and what replaces each — every other line stays exactly
     as it was (and the answer is short: a long file is not written out again).
  3. The program applies the ranges and checks the result (check): not (nearly) empty, not longer; every heading
     without a date still there; every line dated within the last keep_days days (the setting; KEEP_DAYS) (a
     heading with such a date, a
     line or table row that starts with one) still there word for word; the lines that must stay still there. A
     result that fails is not used.
  4. The caller keeps a full copy before it writes (history_copy: the newest HISTORY_KEEP copies of a file).

A task's files: after EVERY run, in one of two ways (2026-12-09). Ryan, when his daily stock report's watchlist had
grown by half in one day and had never been tidied: "你每天当然都得运行一次了…只是把七天前的内容给压缩掉，不是说要你七天
以后才第一次运行"; "你也可以每天去裁剪一次…把需要的留在这个地方…肯定有很多东西是不需要重新再看的". So for a task's files
(task_due) there is no "once in TIDY_EVERY_DAYS days" any more: a file is looked at after each run when it has
changed since it was last looked at, and the setting "carry_tidy_mode" says how (mode_of):
  · MODE_NEXT_RUN (the default): only what the next run needs stays — each matter's current state, its latest
    change, what is still open, the dates and thresholds to watch; what the next run need not read again goes,
    also from the last days (NEXT_RUN_SYSTEM). Only the lines dated today (or later) must stay word for word.
  · MODE_BY_DAYS: the rule above (TIDY_SYSTEM), when something in it is older than the days kept word for word
    (has_older_dates — no model call otherwise). A line that gets a dated note added on each run (a table row
    "… 12-07 补：… 12-08 补：…") is that many entries: its older notes are condensed in place.
The permanent memory and the Wiki keep their weekly tidy.

This file knows nothing of Qt, of the settings or of a model's endpoint: the model call is a function passed in
(messages → reply text; it raises ModelUnavailable when there is no model).
"""
import datetime
import json
import logging
import os
import re
import tempfile
import threading

TIDY_EVERY_DAYS = 7              # a text is tidied at most once in this many days
HISTORY_DIR = 'history'          # a task folder's copies of its files before each tidy (and its tidy.json)
STATE_FILE = 'tidy.json'
HISTORY_KEEP = 20                # copies kept of each file (the newest)
# dated within this many days: word for word. The person sets it (Settings › Memory › Permanent memory, the
# setting "carry_keep_days", one value for everything tidied here); this is its default. 2026-12-08, Ryan: "所有东西
# 都是默认只保留七天…14天有点太长了", "在设置里面多加一个项，可以保留七天、14天，多少天".
KEEP_DAYS = 7
KEEP_DAYS_CHOICES = (3, 7, 14, 30, 60, 90)   # what the setting offers
KEEP_DAYS_RANGE = (1, 365)                   # what is used at all (anything else: KEEP_DAYS)
KEEP_RUNS = 5                    # … and the newest this many dated entries of each kind, however old
MONTHLY_AFTER_DAYS = 90          # older than this: one line per month
MIN_FRACTION = 0.05              # a tidied text shorter than this part of the original is not used (nearly emptied)
MAX_TEXT_CHARS = 200000          # longer than this: not given to a model at all (logged)
TASK_FILE_MIN_CHARS = 1000       # a task's file is tidied from this length on (2026-12-09: was 10,000)
# how a task's files are tidied after each run (the setting "carry_tidy_mode"; 2026-12-09)
MODE_NEXT_RUN = 'next_run'       # only what the next run needs stays
MODE_BY_DAYS = 'by_days'         # the last keep_days days word for word, the older condensed
MODES = (MODE_NEXT_RUN, MODE_BY_DAYS)
MODE_DEFAULT = MODE_NEXT_RUN
TASK_TEXT_FOR_MODEL_CHARS = 8000
MEMORY_MIN_CHARS = 8000          # permanent memory is tidied from this length on
NOTE_DIGEST_DAYS_EARLY = 3       # a dated note is folded into its month's digest this many days before it expires
DIGEST_MAX_LINES = 8
DIGEST_MAX_CHARS = 2000
DIGEST_MONTHS = 12               # month digests older than this are folded into their year's digest
WIKI_STALE_DAYS = 30             # a Wiki entry may be removed only when it has not come up for this long
WIKI_BATCH = 300                 # entries in one model call
TEXT_ENDINGS = ('.md', '.markdown', '.txt')
TASK_OWN_FILES = ('task.md', 'format.md')

_LOCKS = {}
_LOCKS_LOCK = threading.Lock()


class ModelUnavailable(Exception):
    """No model to ask: nothing is changed, and nothing is noted (the next chance tries again)."""


# ── the rule ─────────────────────────────────────────────────────────────────────────────────────────────
TIDY_SYSTEM = (
    'You tidy a text that is kept from one run of a recurring job to the next, so that it does not only grow. '
    'You do not write the text again: you name ranges of its lines and what replaces each. Every line you do not '
    'name stays exactly as it is.\n\n'
    'What this text is:\n{about}\n\n'
    'Today is {today}.\n\n'
    'The rules, in this order:\n'
    '1. Keep word for word: everything dated within the last {keep_days} days; of each kind of dated entry (rows '
    'of a log, the notes of a run, a column per date, an exported list) the newest {keep_runs}, however old; and '
    'everything without a date that is still in use.\n'
    '2. Condense what is older instead of deleting it: older dated entries of one kind become one short entry per '
    'week (a few lines at most); entries older than {month_days} days, one line per month. Keep what a later reader '
    'needs: decisions, conclusions, figures still referred to, how a matter ended, and the dates. Say in the text\'s '
    'language that it is a summary, with its dates (for example "Summary 11-02 to 11-08: …").\n'
    '   A line that gets a dated note added on each run (a table row such as "… 12-07 补：… 12-08 补：…") holds one '
    'entry per note: its notes of the last {keep_days} days stay word for word, its older notes become one short '
    'phrase in their place (with their dates), and it stays one line (a table row keeps its columns).\n'
    '3. Remove only what is certainly of no further use — and where the text keeps finished items, leave one short '
    'line for it: an item that ended more than {ended_days} days ago and has not come up since (what it was, how '
    'and when it ended); an exact or near duplicate (keep the newest wording); a statement a later one replaced '
    '(keep the later); an open question answered since (keep the answer).\n'
    '4. Never change: anything the text or its instructions call fixed, set by the person, or only to be changed '
    'by the person; rules, instructions, limits, thresholds, definitions; headings without a date and the order of '
    'the parts; the columns of a table, except one column per date.\n'
    '5. When unsure, keep it. Do not shorten anything only to make it shorter. If nothing qualifies, return no '
    'changes.\n'
    '6. Write in the language of the text and in the form of the lines around it (a table row stays a table '
    'row).\n\n'
    'Return JSON only:\n'
    '{{"changes": [{{"from": first line number, "to": last line number, "text": "the lines that replace them; '
    'empty to remove them"}}], "summary": "one sentence: what was condensed or removed"}}\n'
    'Use the line numbers shown. Ranges must not overlap; give them in order. Nothing to do: '
    '{{"changes": [], "summary": ""}}.'
)

# MODE_NEXT_RUN (2026-12-09): what the next run reads, and only that
NEXT_RUN_SYSTEM = (
    'You tidy a file that a recurring job reads at the start of its next run and writes again at its end, so that '
    'it holds what the next run needs and nothing it need not read again. You do not write the text again: you name '
    'ranges of its lines and what replaces each. Every line you do not name stays exactly as it is.\n\n'
    'What this text is:\n{about}\n\n'
    'Today is {today}.\n\n'
    'The rules, in this order:\n'
    '1. Keep, for each matter the text follows: its current state (the latest figures, status and conclusion, with '
    'their date and one source), its latest change, what is still open or unconfirmed, and the dates, deadlines '
    'and thresholds still to watch. Keep word for word what is dated today or later.\n'
    '2. Condense or remove what the next run need not read again — also from the last days: the steps of a check '
    'that is done (keep its result), statements a later one replaced (keep the later), the same fact or source told '
    'again (keep one source per fact), notes that only say nothing changed, finished matters (one short line: what '
    'it was, how and when it ended). A line that gets a dated note added on each run (a table row such as '
    '"… 12-07 补：… 12-08 补：…") keeps its newest note and the current state; its older notes become one short '
    'phrase in their place, or go when nothing in them still matters; it stays one line (a table row keeps its '
    'columns).\n'
    '3. Never change: anything the text or its instructions call fixed, set by the person, or only to be changed by '
    'the person; rules, instructions, limits, thresholds, definitions; headings without a date and the order of the '
    'parts; the columns of a table; numbering that other parts or later runs refer to.\n'
    '4. When unsure whether the next run needs it, keep it. A full copy of the file is kept before every tidy, so '
    'nothing condensed here is lost. If nothing qualifies, return no changes.\n'
    '5. Write in the language of the text and in the form of the lines around it (a table row stays a table row).\n\n'
    'Return JSON only:\n'
    '{{"changes": [{{"from": first line number, "to": last line number, "text": "the lines that replace them; '
    'empty to remove them"}}], "summary": "one sentence: what was condensed or removed"}}\n'
    'Use the line numbers shown. Ranges must not overlap; give them in order. Nothing to do: '
    '{{"changes": [], "summary": ""}}.'
)


def mode_of(value) -> str:
    """The setting's value as a mode: one of MODES, else MODE_DEFAULT."""
    value = str(value or '').strip()
    return value if value in MODES else MODE_DEFAULT


def task_file_about(task_name, relative_path, task_text) -> str:
    text = str(task_text or '').strip()
    if len(text) > TASK_TEXT_FOR_MODEL_CHARS:
        text = text[:TASK_TEXT_FOR_MODEL_CHARS].rstrip() + '\n…'
    return (
        'A file the scheduled task "%s" reads at the start of each run and writes back at its end: %s. Before every '
        'tidy a full copy of the file is kept in the task folder\'s "%s" folder, so anything condensed here can '
        'still be found there — a rule of the task such as "archived items are never deleted" is met by that copy. '
        'The task\'s own instructions follow; keep everything they rely on, and the parts they say only the person '
        'may change.\n----- the task\'s instructions -----\n%s\n----- end of the instructions -----'
        % (task_name, relative_path, HISTORY_DIR, text))


MEMORY_ABOUT = (
    'The person\'s permanent memory: what an assistant keeps knowing about them across all conversations. A full '
    'copy is kept before every tidy. Its parts:\n'
    '- "## Long-term memory" and any other part without a date: durable facts, preferences, standing instructions. '
    'Sections with the same heading become one (keep the first heading); each fact once.\n'
    '- "## Recent questions (exported: <date>)": what the person asked other assistants lately. The newest such '
    'section stays as it is. Older ones: condense them into a few lines of what is still open or what was decided, '
    'or remove them when nothing in them still matters.\n'
    '- "## ✎ …": writing preferences learned from the person\'s own edits. Never remove one because it is old; '
    'merge duplicates; when two contradict, keep the newer.\n'
    '- "## 📌 …": things the person asked to be remembered. Never change or remove these lines.\n'
    '- Text the person wrote themselves: keep it, except exact duplicates.'
)
MEMORY_PINNED_MARK = '## 📌'


def tidy_messages(text, about, today=None, keep_days=KEEP_DAYS, mode=MODE_BY_DAYS) -> list:
    lines = str(text or '').split('\n')
    numbered = '\n'.join('%d| %s' % (number, line) for number, line in enumerate(lines, start=1))
    if mode == MODE_NEXT_RUN:
        system = NEXT_RUN_SYSTEM.format(about=str(about or '').strip(), today=_day(today))
    else:
        # an item that ended longer ago than the days kept word for word (and has not come up since) may shrink to
        # one line: the same setting for both ("所有东西都是默认只保留七天")
        system = TIDY_SYSTEM.format(about=str(about or '').strip(), today=_day(today), keep_days=int(keep_days),
                                    keep_runs=KEEP_RUNS, month_days=MONTHLY_AFTER_DAYS, ended_days=int(keep_days))
    user = ('The text: %d lines, %d characters. Each line starts with its number and "| ".\n\n%s'
            % (len(lines), len(str(text or '')), numbered))
    return [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]


def _day(value=None) -> str:
    if isinstance(value, datetime.datetime):
        value = value.date()
    if isinstance(value, datetime.date):
        return value.isoformat()
    return str(value or datetime.date.today().isoformat())[:10]


def _json_object(reply):
    """The first JSON object in a reply (a code fence or words around it are allowed); None when there is none."""
    text = str(reply or '').strip()
    fence = re.search(r'```(?:json)?\s*(\{.*\})\s*```', text, re.S)
    if fence:
        text = fence.group(1)
    start, end = text.find('{'), text.rfind('}')
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def parse_changes(reply, line_count):
    """The model's answer → ([(from, to, text)], summary), the ranges in order; (None, '') when it cannot be used:
    no JSON, a range outside the text, or ranges that overlap."""
    data = _json_object(reply)
    if data is None or not isinstance(data.get('changes', []), list):
        return None, ''
    out = []
    for item in data.get('changes') or []:
        if not isinstance(item, dict):
            return None, ''
        try:
            first, last = int(item.get('from')), int(item.get('to'))
        except (TypeError, ValueError):
            return None, ''
        if not 1 <= first <= last <= int(line_count):
            return None, ''
        text = item.get('text', '')
        if isinstance(text, list):
            text = '\n'.join(str(line) for line in text)
        out.append((first, last, str(text or '')))
    out.sort(key=lambda change: change[0])
    for (first_a, last_a, _a), (first_b, _last_b, _b) in zip(out, out[1:]):
        if first_b <= last_a:
            return None, ''
    return out, ' '.join(str(data.get('summary', '') or '').split())[:500]


def apply_changes(text, changes) -> str:
    """The ranges applied (bottom first). Where removed lines leave an empty line on both sides, one goes; the
    empty lines anywhere else stay as they were."""
    lines = str(text or '').split('\n')
    for first, last, new in sorted(changes or (), key=lambda change: change[0], reverse=True):
        replacement = new.split('\n') if new != '' else []
        lines[first - 1:last] = replacement
        after = first - 1 + len(replacement)
        if not replacement and 0 < after < len(lines) and not lines[after - 1].strip() and not lines[after].strip():
            del lines[after]
    return '\n'.join(lines)


_FENCE = re.compile(r'^\s*(```|~~~)')
_HEADING = re.compile(r'^\s{0,3}(#{1,6})\s+(\S.*?)\s*#*\s*$')
# a date in a heading or a file name: 2026-12-05, 2026/12/5, 2026年12月, 12月5日, 12-05
_DATED = re.compile(r'(?<!\d)(?:\d{4}[-/.]\d{1,2}(?:[-/.]\d{1,2})?|\d{4}年\d{1,2}月(?:\d{1,2}日)?|\d{1,2}月\d{1,2}日'
                    r'|\d{1,2}-\d{1,2})(?!\d)')


def headings(text) -> list:
    out, fenced = [], False
    for line in str(text or '').split('\n'):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        found = None if fenced else _HEADING.match(line)
        if found:
            out.append(found.group(1) + ' ' + ' '.join(found.group(2).split()))
    return out


def dated(text) -> bool:
    return bool(_DATED.search(str(text or '')))


_LEADING_DATE = re.compile(r'^[\s|#*>\-\[(（【]*(?:(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})|(\d{1,2})[-/月](\d{1,2}))(?!\d)')


def _date_in(text, today, leading=False):
    """The date a line starts with (leading) or holds (a heading); for a date without a year, see below. None when
    there is none."""
    found = _LEADING_DATE.match(text) if leading else None
    if not leading:
        match = re.search(r'(?<!\d)(?:(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})|(\d{1,2})[-/月](\d{1,2}))(?!\d)', text)
        found = match
    if not found:
        return None
    try:
        if found.group(1):
            return datetime.date(int(found.group(1)), int(found.group(2)), int(found.group(3)))
        month, day = int(found.group(4)), int(found.group(5))
        # without a year: the latest such day not more than two months ahead ("01-05" in December = next January;
        # "06-01" in December = this June, not next)
        latest = today + datetime.timedelta(days=60)
        return max(candidate for candidate in (datetime.date(year, month, day)
                                               for year in (today.year - 1, today.year, today.year + 1))
                   if candidate <= latest)
    except ValueError:
        return None


def recent_lines(text, today=None, keep_days=KEEP_DAYS) -> list:
    """The lines that rule 1 keeps word for word, as far as a program can tell: a heading holding a date, or a line
    (a table row, a list item) starting with one, within the last keep_days days (or later)."""
    today = today if isinstance(today, datetime.date) and not isinstance(today, datetime.datetime) else \
        (today.date() if isinstance(today, datetime.datetime) else datetime.date.fromisoformat(_day(today)))
    since = today - datetime.timedelta(days=int(keep_days))
    out, fenced = [], False
    for line in str(text or '').split('\n'):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        if fenced or not line.strip():
            continue
        day = _date_in(line, today, leading=not _HEADING.match(line))
        if day is not None and day >= since:
            out.append(line.strip())
    return out


def check(before, after, keep_lines=(), today=None, keep_days=KEEP_DAYS, mode=MODE_BY_DAYS) -> str:
    """'' = the tidied text may be used; else why not (for the log). MODE_NEXT_RUN: only the lines dated today or
    later must stay word for word (what the next run need not read again may go, also from the last days)."""
    if mode == MODE_NEXT_RUN:
        keep_days = 0
    before, after = str(before or ''), str(after or '')
    if not after.strip():
        return 'the tidied text is empty'
    if len(after) < MIN_FRACTION * len(before):
        return 'the tidied text is %d characters of %d (less than %d%%)' % (len(after), len(before), MIN_FRACTION * 100)
    if len(after) > len(before) + 200:
        return 'the tidied text is longer than before (%d > %d characters)' % (len(after), len(before))
    kept = set(headings(after))
    lost = [heading for heading in dict.fromkeys(headings(before)) if not dated(heading) and heading not in kept]
    if lost:
        return 'headings without a date are gone: ' + ' | '.join(lost[:5])
    present = {line.strip() for line in after.split('\n')}
    missing = [line for line in dict.fromkeys(str(line).strip() for line in keep_lines or ()) if line and line not in present]
    if missing:
        return 'lines that must stay are gone: ' + ' | '.join(missing[:3])
    recent = [line for line in dict.fromkeys(recent_lines(before, today, keep_days)) if line not in present]
    if recent:
        return 'lines of the last %d days are not word for word: %s' % (int(keep_days), ' | '.join(line[:80] for line in recent[:3]))
    return ''


def tidy_text(text, about, complete, *, today=None, keep_lines=(), keep_days=KEEP_DAYS, mode=MODE_BY_DAYS) -> dict:
    """One model call. → {'status': 'changed', 'text', 'summary'} / {'status': 'unchanged' | 'bad_reply' |
    'refused' | 'too_long', 'reason'}. complete(messages) may raise ModelUnavailable (passed on)."""
    text = str(text or '')
    ends_with_newline = text.endswith('\n')
    body = text[:-1] if ends_with_newline else text
    if len(body) > MAX_TEXT_CHARS:
        return {'status': 'too_long', 'reason': '%d characters' % len(body)}
    reply = complete(tidy_messages(body, about, today, keep_days, mode))
    changes, summary = parse_changes(reply, body.count('\n') + 1)
    if changes is None:
        return {'status': 'bad_reply', 'reason': str(reply or '')[:300]}
    if not changes:
        return {'status': 'unchanged', 'summary': summary}
    new = apply_changes(body, changes)
    problem = check(body, new, keep_lines, today, keep_days, mode)
    if problem:
        return {'status': 'refused', 'reason': problem, 'summary': summary}
    if new == body:
        return {'status': 'unchanged', 'summary': summary}
    return {'status': 'changed', 'text': new + ('\n' if ends_with_newline else ''), 'summary': summary}


def pinned_lines(memory_text, mark=MEMORY_PINNED_MARK) -> list:
    """The lines of the permanent memory's "things you asked me to remember" part (they must stay)."""
    out, inside = [], False
    for line in str(memory_text or '').split('\n'):
        stripped = line.strip()
        if stripped.startswith('## '):
            inside = stripped.startswith(mark)
            continue
        if inside and stripped:
            out.append(stripped)
    return out


# ── files, copies, when ──────────────────────────────────────────────────────────────────────────────────
def write_text_atomic(path, text):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    handle, temp = tempfile.mkstemp(prefix='.tidy-', dir=folder)
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as out:
            out.write(text)
        os.replace(temp, path)
    except Exception:
        try:
            os.remove(temp)
        except OSError:
            pass
        raise


def _copy_base(relative_path) -> tuple:
    name = str(relative_path).replace('\\', '/').strip('/').replace('/', '__')
    stem, ending = os.path.splitext(name)
    return stem, ending or '.md'


def history_copy(history_dir, relative_path, text, now=None) -> str:
    """A full copy of a text before it is tidied: <history>/<name>.<YYYY-MM-DD-HHMMSS><ending>; of each name the
    newest HISTORY_KEEP copies stay. → the copy's path."""
    now = now or datetime.datetime.now()
    stem, ending = _copy_base(relative_path)
    path = os.path.join(history_dir, '%s.%s%s' % (stem, now.strftime('%Y-%m-%d-%H%M%S'), ending))
    write_text_atomic(path, str(text or ''))
    pattern = re.compile(re.escape(stem) + r'\.\d{4}-\d{2}-\d{2}-\d{6}' + re.escape(ending) + '$')
    try:
        copies = sorted(name for name in os.listdir(history_dir) if pattern.match(name))
    except OSError:
        copies = []
    for name in copies[:-HISTORY_KEEP]:
        try:
            os.remove(os.path.join(history_dir, name))
        except OSError:
            pass
    return path


def load_state(history_dir) -> dict:
    try:
        with open(os.path.join(history_dir, STATE_FILE), encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data['items'] = data.get('items') if isinstance(data.get('items'), dict) else {}
    return data


def save_state(history_dir, state):
    write_text_atomic(os.path.join(history_dir, STATE_FILE),
                      json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True))


def _as_date(today=None) -> datetime.date:
    if isinstance(today, datetime.datetime):
        return today.date()
    if isinstance(today, datetime.date):
        return today
    return datetime.date.fromisoformat(_day(today))


_ANY_DATE = re.compile(r'(?<!\d)(?:(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})|(\d{1,2})[-/月](\d{1,2}))(?!\d)')


def has_older_dates(text, today=None, keep_days=KEEP_DAYS) -> bool:
    """Something in the text is dated before the days kept word for word — anywhere in a line, also a note added
    inside a table row (MODE_BY_DAYS has something to condense; no model call otherwise)."""
    today = _as_date(today)
    since = today - datetime.timedelta(days=int(keep_days))
    for found in _ANY_DATE.finditer(str(text or '')):
        day = _date_in(found.group(0), today)
        if day is not None and day < since:
            return True
    return False


def text_digest(text) -> str:
    import hashlib
    return hashlib.sha256(str(text or '').encode('utf-8')).hexdigest()[:24]


def task_due(state, key, text, today=None, keep_days=KEEP_DAYS, mode=MODE_DEFAULT) -> bool:
    """A task's file after a run (2026-12-09: after every run, no longer once in TIDY_EVERY_DAYS days): long enough,
    changed since it was last looked at (the digest noted then), and — MODE_BY_DAYS — holding something older than
    the days kept word for word."""
    text = str(text or '')
    if len(text) < TASK_FILE_MIN_CHARS:
        return False
    entry = ((state or {}).get('items') or {}).get(key) or {}
    if isinstance(entry, dict) and entry.get('digest') == text_digest(text):
        return False
    if mode_of(mode) == MODE_BY_DAYS and not has_older_dates(text, today, keep_days):
        return False
    return True


def due(state, key, length, min_chars, now=None) -> bool:
    """Long enough, and not tidied (or tried) in the last TIDY_EVERY_DAYS days."""
    if int(length) < int(min_chars):
        return False
    now = now or datetime.datetime.now()
    last = str(((state or {}).get('items') or {}).get(key, {}).get('at', '') or '')
    try:
        return (now - datetime.datetime.fromisoformat(last)).total_seconds() >= TIDY_EVERY_DAYS * 86400 - 3600
    except ValueError:
        return True


def note(state, key, result, before, now=None, text=None):
    """text: the file as it stands after this look (task_due: not looked at again until it changes)."""
    now = now or datetime.datetime.now()
    entry = {'at': now.isoformat(timespec='seconds'), 'status': result.get('status', ''), 'before': int(before)}
    if text is not None:
        entry['digest'] = text_digest(text)
    if result.get('status') == 'changed':
        entry['after'] = len(result.get('text', ''))
    for name in ('summary', 'reason'):
        if result.get(name):
            entry[name] = str(result[name])[:500]
    state.setdefault('items', {})[key] = entry


def lock_for(key) -> threading.Lock:
    with _LOCKS_LOCK:
        return _LOCKS.setdefault(str(key), threading.Lock())


# ── a scheduled task's files ─────────────────────────────────────────────────────────────────────────────
def carried_files(folder, task_text) -> list:
    """The files a task keeps from run to run: text files in its folder (and one level down) whose name or path
    its instructions name. Not its own task.md / format.md, not a copy (".bak"), not one run's dated result, not
    the history folder."""
    task_text = str(task_text or '')
    out = []
    for root, dirs, files in os.walk(folder):
        relative_root = os.path.relpath(root, folder)
        top = relative_root == '.'
        dirs[:] = sorted(d for d in dirs if not d.startswith(('.', '_')) and d != HISTORY_DIR) if top else []
        for name in sorted(files):
            if name.startswith('.') or not name.lower().endswith(TEXT_ENDINGS) or '.bak' in name:
                continue
            if top and name in TASK_OWN_FILES:
                continue
            if dated(name):
                continue
            relative = name if top else relative_root.replace(os.sep, '/') + '/' + name
            if name in task_text or relative in task_text:
                out.append(relative)
    return out


def keep_days_of(value) -> int:
    """The setting's value as days: a whole number from KEEP_DAYS_RANGE, else KEEP_DAYS."""
    if isinstance(value, bool):
        return KEEP_DAYS
    try:
        days = int(value)
    except (TypeError, ValueError):
        return KEEP_DAYS
    return days if days == value and KEEP_DAYS_RANGE[0] <= days <= KEEP_DAYS_RANGE[1] else KEEP_DAYS


def _read_text(path, limit=MAX_TEXT_CHARS * 4):
    try:
        if os.path.getsize(path) > limit:
            return None
        with open(path, encoding='utf-8') as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return None


def tidy_task_folder(folder, complete, now=None, keep_days=KEEP_DAYS, mode=MODE_DEFAULT) -> list:
    """After every run of a task: each file it keeps between runs that is long enough and has changed since it was
    last looked at is tidied (a copy first) — mode: MODE_NEXT_RUN, only what the next run needs; MODE_BY_DAYS, the
    last keep_days days word for word (task_due). Worker thread. → [{'file', 'status', …}]. ModelUnavailable ends it
    quietly (tried again after the next run)."""
    keep_days = keep_days_of(keep_days)
    mode = mode_of(mode)
    folder = os.path.abspath(str(folder or ''))
    if not os.path.isdir(folder):
        return []
    guard = lock_for(folder)
    if not guard.acquire(blocking=False):
        return [{'file': '', 'status': 'busy'}]
    try:
        now = now or datetime.datetime.now()
        task_text = _read_text(os.path.join(folder, 'task.md'), 1500000) or ''
        if not task_text.strip():
            return []
        history = os.path.join(folder, HISTORY_DIR)
        state = load_state(history)
        results, noted = [], False
        for relative in carried_files(folder, task_text):
            path = os.path.join(folder, relative)
            text = _read_text(path)
            if text is None or not task_due(state, relative, text, now, keep_days, mode):
                continue
            about = task_file_about(os.path.basename(folder), relative, task_text)
            try:
                result = tidy_text(text, about, complete, today=now, keep_days=keep_days, mode=mode)
            except ModelUnavailable:
                results.append({'file': relative, 'status': 'no_model'})
                break
            except Exception as exc:
                logging.warning('Tidying %s failed: %s', path, exc)
                results.append({'file': relative, 'status': 'failed', 'reason': str(exc)[:300]})
                continue
            if result['status'] == 'changed':
                if _read_text(path) != text:
                    results.append({'file': relative, 'status': 'moved_on'})     # written meanwhile: next time
                    continue
                history_copy(history, relative, text, now)
                write_text_atomic(path, result['text'])
            note(state, relative, result, len(text), now,
                 text=result['text'] if result['status'] == 'changed' else text)
            noted = True
            logging.info('Tidied %s (%s): %s, %d → %d characters. %s', path, mode, result['status'], len(text),
                         len(result.get('text', text)), result.get('summary') or result.get('reason') or '')
            results.append(dict(result, file=relative))
        if noted:
            save_state(history, state)
        return results
    finally:
        guard.release()


# ── dated memory notes: a digest of each month ──────────────────────────────────────────────────────────
DIGEST_SYSTEM = (
    'You keep a short digest of the dated notes an assistant wrote about a person — one digest for {period}. Fold '
    'the new notes into the digest so far: keep durable facts, decisions, preferences, standing requests, matters '
    'still going on, and how finished matters ended; leave out small talk and anything a later note replaced. At '
    'most {max_lines} short lines, each starting with "- ". Write in the language of the notes. Return the digest '
    'only.'
)


def digest_messages(period, existing, notes) -> list:
    lines = '\n'.join('- %s' % ' '.join(str(item).split()) for item in notes or ())
    user = 'The digest so far:\n%s\n\nNew notes:\n%s' % (str(existing or '').strip() or '(none yet)', lines or '(none)')
    return [{'role': 'system', 'content': DIGEST_SYSTEM.format(period=period, max_lines=DIGEST_MAX_LINES)},
            {'role': 'user', 'content': user}]


def digest_text(reply) -> str:
    text = str(reply or '').strip()
    fence = re.match(r'^```[a-zA-Z]*\s*\n(.*)\n```$', text, re.S)
    if fence:
        text = fence.group(1).strip()
    lines = [line.rstrip() for line in text.split('\n') if line.strip()]
    return '\n'.join(lines[:DIGEST_MAX_LINES * 2])[:DIGEST_MAX_CHARS].strip()


# ── the Wiki ─────────────────────────────────────────────────────────────────────────────────────────────
WIKI_TIDY_SYSTEM = (
    'You tidy a small personal wiki an assistant keeps from the person\'s conversations. Each line is one entry: '
    'its handle, name, other names, kind, the last date it came up, in how many conversations, its summary, and a '
    'mark.\n'
    '1. Merge entries that are one thing: the same person, project, app, file, place or idea under another name, '
    'spelling, language or short form. Keep the entry marked "the person\'s" if there is one, else the one with '
    'more conversations; name the ones that go into it. An entry marked "the person\'s" never goes into another.\n'
    '2. Remove entries of no use: generic words rather than names ("app", "code", "problem", "file", "model" and '
    'the like) and passing mentions that came up once and not since. Only entries marked "may remove" may be '
    'removed.\n'
    '3. When unsure, leave it.\n'
    'Return JSON only: {"merge": [{"keep": "W1", "into_it": ["W7", "W9"]}], "remove": ["W3"]}. '
    'Nothing to do: {"merge": [], "remove": []}.'
)


def wiki_tidy_messages(lines, today=None) -> list:
    user = 'Today is %s. The entries:\n%s' % (_day(today), '\n'.join(lines))
    return [{'role': 'system', 'content': WIKI_TIDY_SYSTEM}, {'role': 'user', 'content': user}]


def parse_wiki_tidy(reply, handles) -> dict | None:
    """→ {'merge': [(keep, [others])], 'remove': [handle]} with known handles only; None = cannot be read."""
    data = _json_object(reply)
    if data is None:
        return None
    known = set(handles or ())
    merges, used = [], set()
    for item in data.get('merge') or []:
        if not isinstance(item, dict):
            continue
        keep = str(item.get('keep', '') or '').strip()
        others = [str(other).strip() for other in (item.get('into_it') or item.get('others') or [])
                  if isinstance(other, (str, int))]
        others = [other for other in dict.fromkeys(others) if other in known and other != keep and other not in used]
        if keep in known and keep not in used and others:
            merges.append((keep, others))
            used.update([keep] + others)
    removes = [str(handle).strip() for handle in data.get('remove') or [] if isinstance(handle, (str, int))]
    removes = [handle for handle in dict.fromkeys(removes) if handle in known and handle not in used]
    return {'merge': merges, 'remove': removes}
