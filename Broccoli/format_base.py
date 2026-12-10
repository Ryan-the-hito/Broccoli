#!/usr/bin/env python3
"""A task's fixed format: its "format base".

Ryan 2026-12-03: "每天的报告，它那个格式还是会有轻微的变化 … 我希望它可以严格按照某一个格式来，而不是说每次大体上
相同，但是细节上却有所变化。最好的就是严格按照第一次来，除非用户说OK这个地方需要改变，那用户说改变的话，那从这一次
开始又要以这一次的模板为基础"; "所有的任务 … 都需要固定格式"; "你得把那个成功的那一次报告直接给他塞进去".

A task that is done again and again (a scheduled task, a report) keeps ONE finished result as its format base, in
its own folder:

    <task folder>/format.md     the base: a finished result as it was handed in (the person may change it)
    <task folder>/format.json   {"task": digest of the task text the base was made under, "origin", "at"}

Every run is given the base with instruction(): the same headings, tables, columns and wording — only the content
is new. What comes back is compared with differences(); what differs goes back to the model with refusal().
The base changes only when the person changes something: a finished result changed by hand, the base itself, or
the task text (task_changed(): the next result is then the new base).

Tasks that are one task at several times (Ryan 2026-12-04: "如果是 duplicated 的任务，他们的任务模版应该是关联的，改一个
另外一个跟着改") share their base: link() gives their folders the same "group" in format.json, and from then on
write() and clear() on one of them do the same to every folder of that group beside it — whichever way the base of
one changes, all have the new one. Each folder still holds the base as its own file (a task that is renamed, or
whose twin is deleted, loses nothing). unlink() takes a folder out again.

What differences() can say for certain is little on purpose (a heading that is not the base's, a table with other
columns, a line of the task's template written another way): a wrong "this differs" would make the model bend a
result that was right. The rest (wording, how a block is built) is held by the base being in front of the model.

2026-12-09. Ryan, after a scheduled task's answer went back twice every day, each time a whole run again: "格式检查这个
东西好像有点做太过分了…你不要一天到晚就是跑个五六轮的那种格式修改". Its base's heading said "## 1 市场快照（美东 12-04 周五
收盘；今天是日本周六，美股休市）" — the words in brackets say what this run is about and cannot stay the same. Now:
  · a heading's words in brackets are not the heading (heading_key) — for every caller;
  · where sending a result back costs a whole run (the answer of a task, judged after its run ended), only what
    breaks the skeleton counts: differences(..., skeleton_only=True) — nothing at all, none of the base's sections,
    the sections in another order, a part the task always has left out (all_parts). The rest (a heading or a
    section that is not the base's, a table's columns, sub-headings, a label line built another way, a second
    title) is only logged there. Such a result is written again once at most (MAX_REWRITES), and only its text, in
    the format (rewrite_messages / rewritten) — the work behind it is not done again;
  · where sending back is one call inside the run that makes the result (a gate a tool hands the result to, a
    report asked again at once), everything differences() finds still counts, MAX_REFUSALS times at most: those
    gates hold rules the person set (no times in a report's meal tables: the label lines and a table's columns).

2026-12-10. A stock report reached Ryan as its title, its first section and "the whole report is saved to a file":
one of eleven sections, which the skeleton check let through. Now fewer than half of the sections of a base that has
MOST_MISSING_MIN_SECTIONS or more breaks the skeleton too (most_sections_missing): that is missing content, not a
layout, and the app that judges it brings the content back another way (writing again in the format cannot).

No app is named here: every app of the family carries this same file (shared/check_copies.py).
"""
import datetime
import hashlib
import json
import logging
import os
import re
import unicodedata
import uuid

BASE_FILE = 'format.md'
STATE_FILE = 'format.json'
TASK_FILE = 'task.md'           # a task folder's own text (only read for a folder that takes a base from its group)
MAX_BASE_CHARS = 40000          # a longer result is kept up to here (it is a sample of the format, not the result)
MAX_REFUSALS = 2                # a gate inside the run: how often a result is sent back; the one after that is taken
MAX_REWRITES = 1                # a task's answer after its run: how often it is written again in its format
REWRITE_MIN_FRACTION = 0.6      # a result written again in the format that is shorter than this part lost content
MOST_MISSING_MIN_SECTIONS = 4   # a base with at least this many sections: a text with fewer than half of them is no
                                # result — its content is missing, not its layout (most_sections_missing, 2026-12-10)
BEGIN_MARK = '===== format base: begin ====='
END_MARK = '===== format base: end ====='


# ---- the files ------------------------------------------------------------------------------------------------

def digest(task_text):
    """The task text a base was made under (spaces at line ends and empty lines around it do not count)."""
    lines = [line.rstrip() for line in str(task_text or '').replace('\r\n', '\n').strip().split('\n')]
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()[:20]


def _write(path, text):
    with open(path + '.tmp', 'w', encoding='utf-8') as handle:
        handle.write(text)
    os.replace(path + '.tmp', path)


def _state(folder):
    try:
        with open(os.path.join(folder, STATE_FILE), encoding='utf-8') as handle:
            state = json.load(handle)
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def _put_state(folder, state):
    _write(os.path.join(folder, STATE_FILE), json.dumps(state, ensure_ascii=False, indent=1) + '\n')


def _now():
    return datetime.datetime.now().isoformat(timespec='seconds')


def read(folder):
    """The folder's base → {'text', 'task', 'origin', 'at'}, or None when it has none (or an empty one)."""
    try:
        with open(os.path.join(folder, BASE_FILE), encoding='utf-8') as handle:
            text = handle.read().strip()
    except (OSError, ValueError):
        return None
    if not text:
        return None
    state = _state(folder)
    return {'text': text, 'task': str(state.get('task') or ''), 'origin': str(state.get('origin') or ''),
            'at': str(state.get('at') or '')}


def write(folder, text, task_text=None, origin='first'):
    """Keeps this result as the folder's base — and as the base of every folder it shares its base with (link).
    task_text: the task text it was made under (None = not known: the base then never counts as "made under
    another text"). → True when it was written."""
    text = clipped(text)
    if not text:
        return False
    os.makedirs(folder, exist_ok=True)
    group, others = group_of(folder), together(folder)
    state = {'version': 1, 'task': digest(task_text) if task_text is not None else '', 'origin': str(origin or ''),
             'at': _now()}
    if group:
        state['group'] = group
    _write(os.path.join(folder, BASE_FILE), text + '\n')
    _put_state(folder, state)
    for other in others:
        _follow(other, text, state['origin'], state['at'], group)
    return True


def clear(folder):
    """No base any more: the next finished result becomes it (for every folder that shares this base). That the
    base was taken away on purpose is kept (cleared()), so that a task which starts from an earlier result does
    not bring the old format back."""
    group = group_of(folder)
    for each in [folder] + together(folder):
        try:
            os.remove(os.path.join(each, BASE_FILE))
        except OSError:
            pass
        if os.path.isdir(each):
            state = {'version': 1, 'cleared': True, 'at': _now()}
            if group:
                state['group'] = group
            _put_state(each, state)


def cleared(folder):
    """The folder has no base because it was taken away (clear), not because there never was one."""
    if read(folder) is not None:
        return False
    return _state(folder).get('cleared') is True


# ---- tasks that share one base ---------------------------------------------------------------------------------

def group_of(folder):
    """The mark of the folders this one shares its base with ('' = it keeps its base alone)."""
    return str(_state(folder).get('group') or '')


def together(folder):
    """The other folders that share this folder's base: the ones beside it (same parent folder) with its mark."""
    group = group_of(folder)
    if not group:
        return []
    parent = os.path.dirname(os.path.abspath(folder))
    try:
        names = sorted(os.listdir(parent))
    except OSError:
        return []
    found = []
    for name in names:
        other = os.path.join(parent, name)
        if name.startswith(('.', '_')) or not os.path.isdir(other) or group_of(other) != group:
            continue
        try:
            if os.path.samefile(other, folder):
                continue
        except OSError:
            continue
        found.append(other)
    return found


def _own_task(folder, fallback=''):
    """The digest of the task text in the folder as it is now (fallback when the folder keeps none)."""
    try:
        with open(os.path.join(folder, TASK_FILE), encoding='utf-8') as handle:
            return digest(handle.read())
    except (OSError, ValueError):
        return fallback


def _follow(folder, text, origin, at, group, restart=False):
    """A folder of the group takes the group's new base. The task text its base counts as made under stays the one
    it had: a change of this folder's own text still shows at its next run. A folder that had no base (or
    restart: one that joins the group now) starts under its text as it is."""
    old = _state(folder)
    kept = str(old.get('task') or '')
    task = kept if (read(folder) is not None and not restart) else _own_task(folder, kept)
    try:
        _write(os.path.join(folder, BASE_FILE), text + '\n')
        _put_state(folder, {'version': 1, 'task': task, 'origin': str(origin or ''), 'at': at, 'group': group})
    except OSError:
        logging.exception('A task that shares its format base could not take the new one: %s', folder)


def link(folder, other):
    """From now on `folder` has ONE format base with `other` (and with whatever `other` shares its base with
    already): what changes the base of one of them changes it for all. `folder` takes the base `other` has; when
    only `folder` has one, the others take that. Both must be task folders beside each other.
    → True when they share their base now."""
    if not os.path.isdir(folder) or not os.path.isdir(other):
        return False
    try:
        if os.path.samefile(folder, other) or not os.path.samefile(
                os.path.dirname(os.path.abspath(folder)), os.path.dirname(os.path.abspath(other))):
            return False
    except OSError:
        return False
    group = group_of(other) or uuid.uuid4().hex[:16]
    theirs, mine = read(other), read(folder)
    there = _state(other)
    if there.get('group') != group:
        _put_state(other, dict(there or {'version': 1}, group=group))
    if theirs is not None:
        _follow(folder, theirs['text'], theirs['origin'], theirs['at'], group, restart=True)
        return True
    here = dict(_state(folder) or {'version': 1}, group=group)
    if mine is None and there.get('cleared') is True:
        here = {'version': 1, 'cleared': True, 'at': str(there.get('at') or _now()), 'group': group}
    _put_state(folder, here)
    if mine is not None:
        for each in together(folder):
            _follow(each, mine['text'], mine['origin'], mine['at'], group)
    return True


def unlink(folder):
    """The folder keeps its base alone again (the base stays as it is; the others stay together).
    → True when it was sharing."""
    state = _state(folder)
    if not state.get('group'):
        return False
    state.pop('group')
    _put_state(folder, state)
    return True


def clipped(text):
    text = str(text or '').strip()
    if len(text) <= MAX_BASE_CHARS:
        return text
    cut = text.rfind('\n', 0, MAX_BASE_CHARS)
    return text[:cut if cut > MAX_BASE_CHARS // 2 else MAX_BASE_CHARS].rstrip()


def task_changed(base, task_text):
    """The task text is no longer the one this base was made under (the person changed what is asked): the next
    result follows the base only where the text does not say otherwise, and becomes the new base."""
    return bool(base) and bool(base.get('task')) and base['task'] != digest(task_text)


# ---- what the model is given ----------------------------------------------------------------------------------

def instruction(base_text, changed=False):
    """The fixed part every run of a task with a base gets, with the base in it."""
    parts = [
        'FIXED FORMAT (this task\'s format base)',
        '',
        'This task is done again and again, and its result always has the same format. Between the two marker '
        'lines below is this task\'s format base: one finished result of an earlier run. Build the result of this '
        'run exactly like it:',
        '- the same headings, written the same way (level, wording, numbering, symbols), in the same order;',
        '- under each heading the same kinds of blocks in the same order (paragraph, list, table, bold line …);',
        '- every table with the same columns: the same number, the same names, the same order;',
        '- the same labels, terms and units for the same things, marked the same way (bold, brackets, where a '
        'subtotal or a time is written and where it is not);',
        '- where the base repeats one block per item (a meal, a product, a day, an offer), one such block per item '
        'of this run, each built like the base\'s.',
        '',
        'Only the content is new, and it comes from this run alone: the base\'s facts, names and numbers are an '
        'example of the format and are never carried over.',
        'Add nothing the base does not have (no extra heading, column, section, note or remark) and do not regroup '
        'or rename anything to improve it. A part this run has nothing for is handled the way the task text says '
        '(left out, or one short line). A part the task text asks for that the base does not show is written in '
        'the same manner as the rest.',
        'This holds for the result wherever it goes: your answer, a file the task saves, what you hand to a tool.',
        'The format changes only when the person asks for a change.',
    ]
    if changed:
        parts += ['',
                  'The task text has been changed since this base was made. Where the task text now asks for '
                  'something the base does not show, or no longer asks for something it shows, the task text wins; '
                  'everything else stays exactly as in the base. The result of this run becomes the new base.']
    return '\n'.join(parts) + '\n\n%s\n%s\n%s' % (BEGIN_MARK, str(base_text or '').strip(), END_MARK)


def refusal(found, base_text=None):
    """What goes back to the model with a result whose format is not the base's. base_text: put the base in too
    (for a gate whose model may never have seen it)."""
    lines = ['Not accepted: the format is not the one of this task\'s format base.', 'What differs:']
    lines += ['- ' + line for line in found]
    lines.append('Write it again with the same content in the format of the base and hand it in again the same '
                 'way. Do not redo the work behind it: only the format changes.')
    text = '\n'.join(lines)
    if base_text:
        text += '\n\nThe format base (an earlier finished result; its facts are an example, not content):\n%s\n%s\n%s' % (
            BEGIN_MARK, str(base_text).strip(), END_MARK)
    return text


ANSWER_BEGIN_MARK = '===== the result to write again: begin ====='
ANSWER_END_MARK = '===== the result to write again: end ====='


def rewrite_messages(text, base_text, found):
    """One request that writes a finished result again in the base's format (2026-12-09): the result itself, what
    differs and the base — nothing of the work behind it is done again. The reply is the result only."""
    return [
        {'role': 'system', 'content': instruction(base_text)},
        {'role': 'user', 'content': '\n'.join([
            refusal(found),
            '',
            'The result is between the two marker lines below. Write it again in the format of the base: the same '
            'facts, numbers, links and conclusions, nothing added and nothing left out — only the build changes. '
            'Reply with the result only: no remark before or after it, no code fence around it.',
            '',
            ANSWER_BEGIN_MARK, str(text or '').strip(), ANSWER_END_MARK])},
    ]


def rewritten(text, reply, base_text, task_text='', all_parts=False):
    """The model's reply to rewrite_messages() → the result written again, or '' when it cannot be used (empty, much
    shorter than the result — content lost —, or its skeleton still not the base's): the result then stands as it
    was."""
    reply = str(reply or '').strip()
    for mark in (ANSWER_BEGIN_MARK, ANSWER_END_MARK):
        reply = reply.replace(mark, '').strip()
    fenced = re.match(r'^```[\w-]*\n(.*)\n```$', reply, flags=re.DOTALL)
    if fenced:
        reply = fenced.group(1).strip()
    if not reply or len(reply) < REWRITE_MIN_FRACTION * len(str(text or '').strip()):
        return ''
    if differences(base_text, reply, task_text, all_parts=all_parts, skeleton_only=True):
        return ''
    return reply


# ---- reading a result's build ---------------------------------------------------------------------------------

_FENCE = re.compile(r'^\s*(```|~~~)')
_HEADING = re.compile(r'^(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$')
_ROW = re.compile(r'^\s*\|.*\|\s*$')
_RULE = re.compile(r'^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$')
_DIGITS = re.compile(r'\d+(?:[.,:/\-–~]\d+)*')
_WORDY = re.compile(r'\w', re.UNICODE)
_LABEL = re.compile(r'^\s*\*\*(.+?)\*\*(.*)$')
_BRACKETS = '()[]{}<>（）［］｛｝〈〉《》「」『』【】〔〕'
FULL_SECTION_LINES = 4           # a section with at least this many lines of text is not "nearly empty"


# A day of the week is "a day of the week" whichever day it is — it belongs to the date, like the numbers beside
# it. 2026-12-07 (Ryan: the 09:00 stock report done at 10:38): the base's heading said "今天是日本周六"; on every
# other day the heading "…今天是日本周一…" was "not in the base", the answer went back twice and was then taken as
# it stood — two rewrites of a 16,000-character report every day, for a word that has to change. The names of the
# thirteen languages the apps speak; names only where a word boundary can be told (a wrong "the same" lets a small
# difference through, a wrong "differs" bends a result that was right — see the top of this file).
_LATIN = 'A-Za-zÀ-ɏ'
_WEEKDAY = re.compile(
    r'(?:星期|礼拜|禮拜|周|週)[一二三四五六日天]'                                      # 周一 星期天 禮拜三 週五
    r'|[月火水木金土日]曜日?'                                                        # 月曜日 月曜
    r'|[월화수목금토일]요일'                                                           # 월요일
    r'|(?<=[0-9日])[ \t]*\((?:[月火水木金土日一二三四五六]|[월화수목금토일])\)'            # 12月7日(月)  12/7 (一)
    r'|วัน(?:จันทร์|อังคาร|พุธ|พฤหัสบดี|พฤหัส|ศุกร์|เสาร์|อาทิตย์)'
    r'|(?<![а-яё])(?i:понедельник\w*|вторник\w*|сред[ауы]|четверг\w*|пятниц[ауы]|суббот[ауы]|воскресень[еюя])(?![а-яё])'
    r'|(?<![' + _LATIN + r'])(?:'
    r'(?i:monday|tuesday|wednesday|thursday|friday|saturday|sunday'
    r'|montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonnabend|sonntag'
    r'|lunes|martes|mi[ée]rcoles|jueves|viernes|s[áa]bado|domingo'
    r'|lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche'
    r'|luned[ìi]|marted[ìi]|mercoled[ìi]|gioved[ìi]|venerd[ìi]|sabato|domenica'
    r'|(?:segunda|ter[çc]a|quarta|quinta|sexta)-feira'
    r'|pazartesi|sal[ıi]|[çc]ar[şs]amba|per[şs]embe|cumartesi|cuma|pazar)'
    r'|(?:Mon|Tues?|Wed|Thu(?:rs?)?|Fri|Sat|Sun)\.?'                               # in English also the short names
    r')(?![' + _LATIN + r'])')
_DAY = ''                  # what stands for a day of the week in a key (a character no text holds)


def same_key(text):
    """Two headings (column names, lines) are "the same" when this is equal: the look-alike forms of a character
    count as one, marks of bold / code and spaces do not count, a number is a number whatever it is (a date,
    a count, a time), and a day of the week is a day of the week whichever it is."""
    text = unicodedata.normalize('NFKC', str(text or ''))
    text = text.replace('*', '').replace('`', '')
    text = _DIGITS.sub('0', text)
    text = _WEEKDAY.sub(_DAY, text)
    return re.sub(r'\s+', '', text)


# a heading's note in brackets: what this run is about (a date, "美股休市" / "美股已收盘", "12-07 尚未开盘") — it changes
# from run to run and is not the heading (2026-12-09). After NFKC the full-width brackets are the plain ones.
_HEADING_NOTE = re.compile(r'[(\[【〔〈《][^()\[\]【】〔〕〈〉《》]*[)\]】〕〉》]')


def heading_key(text):
    """A heading's key: same_key() of its words without what stands in brackets (a heading that is only a bracket
    keeps it)."""
    words = _HEADING_NOTE.sub('', unicodedata.normalize('NFKC', str(text or '')))
    return same_key(words) or same_key(text)


def label_shape(line):
    """A line that starts with a bold label ("**Breakfast**: subtotal 360 kcal, protein 25 g") → how it is built: is
    there a number or a bracket inside the label, and what follows it with every number counted as "a number".
    None = not such a line."""
    found = _LABEL.match(str(line or ''))
    if not found:
        return None
    label = unicodedata.normalize('NFKC', found.group(1))
    inside = ('n' if re.search(r'\d', label) else '') + ('b' if any(c in label for c in _BRACKETS) else '')
    return inside + '|' + same_key(found.group(2))


def _cells(line):
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|') and not line.endswith('\\|'):
        line = line[:-1]
    return [cell.strip() for cell in re.split(r'(?<!\\)\|', line)]


class _Build:
    """What of a text's build can be read for certain: its heading lines and the first row of each table."""

    def __init__(self, text):
        self.lines = str(text or '').replace('\r\n', '\n').split('\n')
        self.headings = []            # (line number, level, text)
        self.tables = []              # (line number, [column names])
        fenced = False
        for at, line in enumerate(self.lines):
            if _FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            found = _HEADING.match(line)
            if found and found.group(2).strip():
                self.headings.append((at, len(found.group(1)), found.group(2).strip()))
            elif _ROW.match(line) and at + 1 < len(self.lines) and _RULE.match(self.lines[at + 1]) \
                    and not (at > 0 and _ROW.match(self.lines[at - 1])):
                self.tables.append((at, _cells(line)))
        levels = sorted(set(level for _at, level, _text in self.headings))
        top = [h for h in self.headings if h[1] == levels[0]] if levels else []
        # one heading alone above everything = the title (it says which day / which run: its words are free);
        # the headings that divide the text = the sections (their words are the format)
        if len(top) == 1 and (len(levels) > 1 or len(self.headings) == 1) and top[0] == self.headings[0]:
            self.title_level = levels[0]
            self.section_level = levels[1] if len(levels) > 1 else 0
        else:
            self.title_level = 0
            self.section_level = levels[0] if levels else 0

    def sections(self, level=None):
        """[(key, heading line number or -1, first line, line after its last)] — '' is what stands before the
        first section. level: read the text by another text's section level."""
        level = self.section_level if level is None else level
        marks = [(at, text) for at, lvl, text in self.headings if lvl == level] if level else []
        out, start, key, head = [], 0, '', -1
        for at, text in marks:
            out.append((key, head, start, at))
            start, key, head = at, heading_key(text), at
        out.append((key, head, start, len(self.lines)))
        return out

    def heading_text(self, at):
        return self.lines[at].strip()

    def inside(self, start, end, level):
        subs = [(at, lvl, text) for at, lvl, text in self.headings if start <= at < end and lvl > level]
        tables = [(at, cells) for at, cells in self.tables if start <= at < end]
        return subs, tables

    def labels(self, start, end):
        """[(line, its shape)] of the lines of this stretch that start with a bold label (not inside a table)."""
        out = []
        for at in range(start, end):
            line = self.lines[at]
            if _ROW.match(line):
                continue
            shape = label_shape(line)
            if shape is not None:
                out.append((line.strip(), shape))
        return out

    def text_lines(self, start, end):
        """How many lines of text this stretch holds (its own heading and empty lines not counted)."""
        return sum(1 for at in range(start, end) if self.lines[at].strip() and not _RULE.match(self.lines[at])
                   and not (at == start and _HEADING.match(self.lines[at])))


def _task_headings(task_text):
    """The headings the task text itself names (a section the base has not met yet may still be asked for)."""
    return set(heading_key(text) for _at, _level, text in _Build(task_text).headings)


def sections_kept(base_text, text):
    """How many of the base's sections a text has, its headings read at any level → (have, total, [the base's
    headings it lacks]). total 0 = the base has no sections to count."""
    base, new = _Build(base_text), _Build(text)
    if not base.headings or not base.section_level:
        return 0, 0, []
    named = []
    for key, head, _start, _end in base.sections():
        if head >= 0 and key not in dict(named):
            named.append((key, base.heading_text(head)))
    keys = set(heading_key(words) for _at, _level, words in new.headings)
    missing = [name for key, name in named if key not in keys]
    return len(named) - len(missing), len(named), missing


def most_sections_missing(base_text, text):
    """2026-12-10 (Ryan's 09:00 stock report reached him as 673 characters — a title, its first section and "the
    report is saved to a file" — and a skeleton check let it through, since one of its eleven sections was there):
    a text that has fewer than half of the sections of a base with MOST_MISSING_MIN_SECTIONS or more is no result.
    Its content is missing, which writing it again in the format cannot bring back."""
    have, total, _missing = sections_kept(base_text, text)
    return total >= MOST_MISSING_MIN_SECTIONS and have * 2 < total


def task_sections_kept(task_text, text):
    """The headings the task text itself names, and how many of them `text` has → (have, total). After the task
    text was changed, an answer built the way it names is a change of format on purpose (2026-12-10: "from now on
    only two sections" — not a result that lost most of itself)."""
    named = _task_headings(task_text)
    keys = set(heading_key(words) for _at, _level, words in _Build(text).headings)
    return len(named & keys), len(named)


def _show(cells):
    return ' | '.join(cells)


def differences(base_text, text, task_text='', all_parts=False, limit=8, skeleton_only=False):
    """What in `text` is certainly not the base's format → a list of sentences for the model ([] = nothing found).
    skeleton_only=True (2026-12-09, where sending back costs a whole run): only what breaks the skeleton — it is
    empty, it has no headings or none of the base's sections, the sections stand in another order, or (all_parts: a
    task whose parts are never left out) a part of the base is missing. Otherwise also the rest — a heading or a
    section that is not the base's, a second title, a table's columns, sub-headings, a label line or a template line
    built another way.
    task_text: the task's own text (its headings may appear although the base has not met them; the lines of its
    template that the base repeats word for word are compared)."""
    base, new = _Build(base_text), _Build(text)
    found, minor = [], []
    if not str(text or '').strip():
        return ['It is empty.']

    # a line of the task's template that the base repeats as it is (a heading written without "#")
    task_lines = set(line.strip() for line in str(task_text or '').split('\n'))
    kept = [line.strip() for line in base.lines
            if line.strip() in task_lines and len(line.strip()) >= 2 and _WORDY.search(line)
            and not _HEADING.match(line) and not _ROW.match(line)]
    new_lines = [line.strip() for line in new.lines]
    for line in dict.fromkeys(kept):
        if line in new_lines:
            continue
        other = next((candidate for candidate in new_lines if line in candidate), None)
        if other is not None:
            minor.append('The base writes the line "%s" by itself, exactly so; here it is written "%s".' % (line, other[:80]))
        elif all_parts:
            found.append('The base\'s line "%s" is missing.' % line)

    if not base.headings:
        if new.headings:
            minor.append('The base has no Markdown headings (no lines starting with "#"); here there are %d (the first: "%s"). '
                         'Write the lines that head each part exactly as the base writes them.'
                         % (len(new.headings), new.heading_text(new.headings[0][0])))
    elif not new.headings:
        found.append('The base is divided by Markdown headings (such as "%s"); here there are none.'
                     % base.heading_text(base.headings[0][0]))
    else:
        level = base.section_level
        if base.title_level:
            titles = [h for h in new.headings if h[1] == base.title_level]
            if len(titles) != 1:
                minor.append('The base has one level-%d heading, its title ("%s"); here there are %d.'
                             % (base.title_level, base.heading_text(base.headings[0][0]), len(titles)))
        elif level:
            above = [h for h in new.headings if h[1] < level]
            if above:
                minor.append('The base has no heading above its "%s" headings; here "%s" was added.'
                             % ('#' * level, new.heading_text(above[0][0])))
        if level:
            base_sections = base.sections()
            order = [key for key, head, _s, _e in base_sections if head >= 0]
            names = [base.heading_text(head) for _key, head, _s, _e in base_sections if head >= 0]
            allowed = set(order) | _task_headings(task_text)
            new_sections = new.sections(level)
            seen = [(key, head) for key, head, _s, _e in new_sections if head >= 0]
            if order and not any(key in allowed for key, _head in seen):
                found.append('None of the base\'s headings is here as a level-%d heading (the base: %s).'
                             % (level, ', '.join('"%s"' % name for name in names[:8])))
            elif most_sections_missing(base_text, text):
                have, total, missing = sections_kept(base_text, text)
                found.append('Most of the base\'s sections are missing: %d of its %d are here (missing: %s). The '
                             'whole result is written out, every section.'
                             % (have, total, ', '.join('"%s"' % name for name in missing[:10])))
            unknown = [new.heading_text(head) for key, head in seen if key not in allowed]
            if unknown:
                minor.append('%s not in the base: %s. The base\'s headings: %s.'
                             % ('This heading is' if len(unknown) == 1 else 'These headings are',
                                ', '.join('"%s"' % name for name in unknown[:10]),
                                ', '.join('"%s"' % name for name in names[:12])))
            places = [order.index(key) for key, _head in seen if key in order]
            if places != sorted(places):
                found.append('The headings are in another order than in the base (the base: %s).'
                             % ', '.join('"%s"' % name for name in names[:10]))
            if all_parts:
                have = set(key for key, _head in seen)
                for key, name in zip(order, names):
                    if key not in have:
                        found.append('The base\'s heading "%s" is missing.' % name)
            base_at = {key: (start, end) for key, _head, start, end in base_sections}
            for key, head, start, end in new_sections:
                if key not in base_at:
                    continue
                where = ('under "%s"' % new.heading_text(head)) if head >= 0 else 'before the first heading'
                base_subs, base_tables = base.inside(base_at[key][0], base_at[key][1], level)
                subs, tables = new.inside(start, end, level)
                full = new.text_lines(start, end) >= FULL_SECTION_LINES
                if base_subs and not subs and full:
                    minor.append('%s the base divides the text with sub-headings (such as "%s"); here there are none.'
                                 % (where.capitalize(), base.heading_text(base_subs[0][0])))
                if base_tables and not tables and full:
                    minor.append('%s the base has %s (columns: %s); here there is none.'
                                 % (where.capitalize(), 'a table' if len(base_tables) == 1 else 'tables',
                                    _show(base_tables[0][1])))
                # the lines that start with a bold label and come again and again in the base (one per meal, per
                # item …) are built one way: a line of that kind built another way is told
                base_labels = base.labels(base_at[key][0], base_at[key][1])
                shapes = {}
                for line, shape in base_labels:
                    shapes.setdefault(shape, []).append(line)
                if shapes and all(len(lines) >= 2 for lines in shapes.values()):
                    for line, shape in new.labels(start, end):
                        if shape not in shapes:
                            minor.append('%s the line "%s" is not built like the base\'s lines of that kind (such as "%s"): '
                                         'the same parts in the same order, nothing added inside or after the bold label.'
                                         % (where.capitalize(), line[:90], list(shapes.values())[0][0][:90]))
                            break
                if subs and not base_subs:
                    minor.append('%s the base has no sub-headings; here there %s (the first: "%s").'
                                 % (where.capitalize(), 'is one' if len(subs) == 1 else 'are %d' % len(subs),
                                    new.heading_text(subs[0][0])))
                elif subs and base_subs:
                    extra = sorted(set(lvl for _at, lvl, _t in subs) - set(lvl for _at, lvl, _t in base_subs))
                    if extra:
                        minor.append('%s the base\'s sub-headings are written with "%s"; here "%s" is used.'
                                     % (where.capitalize(), '#' * base_subs[0][1], '#' * extra[0]))
                known = {}
                for _at, cells in base_tables:
                    known.setdefault(tuple(same_key(cell) for cell in cells), cells)
                told = set()
                for _at, cells in tables:
                    mark = tuple(same_key(cell) for cell in cells)
                    if mark in known or mark in told:
                        continue
                    told.add(mark)
                    if not known:
                        minor.append('%s the base has no table; here there is one (columns: %s).'
                                     % (where.capitalize(), _show(cells)))
                    else:
                        minor.append('%s a table has the columns [%s]; in the base the %s there: %s.'
                                     % (where.capitalize(), _show(cells),
                                        'table has' if len(known) == 1 else 'tables have',
                                        ' / '.join('[%s]' % _show(c) for c in list(known.values())[:4])))
    if not base.headings or not base.section_level:
        # a base without sections: its tables are compared as one piece
        known = {}
        for _at, cells in base.tables:
            known.setdefault(tuple(same_key(cell) for cell in cells), cells)
        for _at, cells in new.tables:
            mark = tuple(same_key(cell) for cell in cells)
            if mark in known:
                continue
            known[mark] = cells
            minor.append(('The base has no table; here there is one (columns: %s).' % _show(cells)) if not base.tables
                         else 'A table has the columns [%s], which no table of the base has.' % _show(cells))
    out = list(dict.fromkeys(found + ([] if skeleton_only else minor)))
    return out[:limit] + (['(and %d more of the same kind)' % (len(out) - limit)] if len(out) > limit else [])


def merged(base_text, other_text, only=None):
    """The base, with the sections of `other_text` that it does not have put in at their place (after the section
    that stands before them there). A result of a day with more in it teaches the base that section; a base made
    from a thin result keeps the sections the old base had. only: text (the task's) — a section is taken only
    when this names its heading. A base without sections stays as it is."""
    base, other = _Build(base_text), _Build(other_text)
    level = base.section_level
    if not level or not other.headings:
        return str(base_text or '').strip()
    wanted = _task_headings(only) if only is not None else None
    lines = list(base.lines)
    while lines and not lines[-1].strip():
        lines.pop()
    have = [key for key, head, _s, _e in base.sections() if head >= 0]
    before = ''
    for key, head, start, end in other.sections(level):
        if head < 0:
            continue
        if key in have or (wanted is not None and key not in wanted):
            before = key if key in have else before
            continue
        block = list(other.lines[start:end])
        while block and not block[-1].strip():
            block.pop()
        now = _Build('\n'.join(lines))
        spots = {k: (s, e) for k, h, s, e in now.sections(level) if h >= 0}
        if before in spots:
            at = spots[before][1]
        else:
            firsts = [s for k, h, s, e in now.sections(level) if h >= 0]
            at = firsts[0] if firsts else len(lines)
        while at > 0 and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = ([''] if at > 0 else []) + block + ['']
        have.append(key)
        before = key
    text = '\n'.join(lines)
    return re.sub(r'\n{3,}', '\n\n', text).strip()
