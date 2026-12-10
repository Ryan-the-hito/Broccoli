# -*- coding: utf-8 -*-
"""The Markdown rendering shared by Broccoli, Watermelon, Tomato and Strawberry (2026-11-20; Broccoli 2026-11-28).

Ryan 2026-11-28: "这四个软件应该要用同样的渲染方式…渲染和内核应该是一样的，而且更新一个的话就同时也要更新
其他几个". The master copy is shared/markdown_preview.py; every app carries an identical copy (shared/check_copies.py).

Ryan 2026-11-20: Broccoli's rendering update (formulas vs. the dollar sign, snapshot 379) had not reached
the other apps; "该更新的就更新"; and the new Markdown forms of the Notes table (==highlight==, task
lists, "+ " lists, quotes, alignment …) "在渲染里面应该要做一些新的对应"; the look: "在我们现在现有的这个
样式的基础上…符合风格的一个样式，这个风格比较重要，我们自己的风格" — not an imitation of Notes.

Three parts:
  1. formulas  — Broccoli's code, copied unchanged (Broccoli_26new.py, "protect_markdown_math"): a formula is
     decided ONCE, before Markdown runs ($…$ by Pandoc's rule, $$…$$, \(…\), \[…\], \begin{align}…); a price
     ($5, US$10, $9.99 and $19.99) stays text; code is never touched. Each formula becomes
     <script type="math/tex"> and the page's MathJax is told NOT to look for $ itself (MATHJAX_CONFIG).
     The old way removed every blank and line break between any two $: prices glued table rows together.
  2. the extra forms — ==highlight== → <mark>, "- [ ]" tasks, "+ item" = a dashed list.
  3. the page — one style sheet (light / dark) in the apps' own look: the existing table colours, and
     quote / code / task / highlight / rule drawn to match them.
No Qt in this file. Keep the copies in the four apps identical (shared/check_copies.py checks it).
"""
import html
import json
import re
import uuid

import markdown2

MATH_DISPLAY_ENVIRONMENTS = frozenset({
    'equation', 'equation*', 'align', 'align*', 'alignat', 'alignat*', 'gather', 'gather*',
    'multline', 'multline*', 'flalign', 'flalign*', 'eqnarray', 'eqnarray*', 'displaymath',
})
MATH_HTML_MARK = 'type="math/tex'
# MathJax 只排 <script type="math/tex">：不在页面文字里找 $ \( \[ \begin、也不把反引号当 AsciiMath
MATHJAX_CONFIG = {
    'skipStartupTypeset': True,
    'tex2jax': {'inlineMath': [], 'displayMath': [], 'processEscapes': False,
                'processEnvironments': False, 'processRefs': False},
    'asciimath2jax': {'delimiters': []},
}
_MATH_BLANK_LINE_RE = re.compile(r'\n[ \t]*\n')
_MATH_TEX_HINT_RE = re.compile(r'[A-Za-z0-9\\^_{}=+\-*/<>|]')
_MATH_TEXT_GROUP_RE = re.compile(r'\\(?:text|textrm|textbf|textit|mathrm|mathbf|mbox|operatorname)\s*\{[^{}]*\}')
_MATH_CJK_PUNCT_RE = re.compile(r'[，。；：！？、（）【】「」『』《》“”]')
_MATH_ENV_BEGIN_RE = re.compile(r'\\begin\{([A-Za-z]+\*?)\}')
_MATH_FENCE_RE = re.compile(r'[ \t]*(`{3,}|~{3,})')


def _markdown_code_regions(text: str) -> list[tuple[int, int]]:
    """(start, end) of fenced code blocks (an unclosed fence runs to the end) and inline code
    spans (a backtick run closed by a run of the same length within the paragraph), in order."""
    regions = []
    fence = None   # (fence char, run length, start offset)
    pos = 0
    for line in text.splitlines(keepends=True):
        match = _MATH_FENCE_RE.match(line)
        if fence is None:
            if match:
                fence = (match.group(1)[0], len(match.group(1)), pos)
        else:
            stripped = line.strip()
            if stripped and set(stripped) == {fence[0]} and len(stripped) >= fence[1]:
                regions.append((fence[2], pos + len(line)))
                fence = None
        pos += len(line)
    if fence is not None:
        regions.append((fence[2], len(text)))
    spans = []
    edges = [(0, 0)] + regions + [(len(text), len(text))]
    for (_s, gap_start), (gap_end, _e) in zip(edges, edges[1:]):
        i = gap_start
        while i < gap_end:
            ch = text[i]
            if ch == '\\':
                i += 2
                continue
            if ch != '`':
                i += 1
                continue
            run_end = i
            while run_end < gap_end and text[run_end] == '`':
                run_end += 1
            run = run_end - i
            k, close = run_end, -1
            while k < gap_end:
                if text[k] == '`':
                    m = k
                    while m < gap_end and text[m] == '`':
                        m += 1
                    if m - k == run:
                        close = m
                        break
                    k = m
                    continue
                if text[k] == '\n' and _MATH_BLANK_LINE_RE.match(text, k):
                    break
                k += 1
            if close >= 0:
                spans.append((i, close))
                i = close
            else:
                i = run_end
    return sorted(regions + spans)


def _math_body_ok(body: str, inline_dollar: bool = False) -> bool:
    if not body.strip() or not _MATH_TEX_HINT_RE.search(body):
        return False
    if inline_dollar:
        # $5，公式$ / $9.99 买断）**。…$ is prose between two prices, not a formula
        outside_text = _MATH_TEXT_GROUP_RE.sub('', body)
        if _MATH_CJK_PUNCT_RE.search(outside_text) or '**' in body:
            return False
    return True


def _find_math_close(text: str, close: str, start: int) -> int:
    """Index of the next `close` at or after `start` (backslash pairs skipped), or -1 when a
    blank line (end of the paragraph) or the end comes first."""
    i, n = start, len(text)
    while i < n:
        if text.startswith(close, i):
            return i
        if text[i] == '\\':
            i += 2
            continue
        if text[i] == '\n' and _MATH_BLANK_LINE_RE.match(text, i):
            return -1
        i += 1
    return -1


def _inline_dollar_close(text: str, i: int) -> int:
    """Pandoc's rule for $…$: the closing $ of the formula opened at `i`, or -1 (a money sign)."""
    n = len(text)
    if i + 1 >= n or text[i + 1].isspace():
        return -1
    if i > 0 and text[i - 1].isascii() and text[i - 1].isalnum():
        return -1
    j = i + 1
    while j < n:
        ch = text[j]
        if ch == '\\':
            j += 2
            continue
        if ch == '\n':
            return -1
        if ch == '$':
            if text[j - 1].isspace() or (j + 1 < n and (text[j + 1].isdigit() or text[j + 1] == '$')):
                return -1
            return j if _math_body_ok(text[i + 1:j], inline_dollar=True) else -1
        j += 1
    return -1


def _protect_math_in_text(text: str, formulas: list[dict], nonce: str) -> str:
    out = []
    i, n = 0, len(text)

    def token(tex: str, display: bool, source: str) -> str:
        formulas.append({'tex': tex, 'display': display, 'source': source})
        return f'BRXMATH{nonce}N{len(formulas) - 1}X'

    while i < n:
        ch = text[i]
        if ch == '\\' and i + 1 < n:
            nxt = text[i + 1]
            if nxt == '$':                       # \$ : a plain dollar sign
                out.append('$')
                i += 2
                continue
            if nxt in '([':
                close = '\\)' if nxt == '(' else '\\]'
                end = _find_math_close(text, close, i + 2)
                if end >= 0 and _math_body_ok(text[i + 2:end]):
                    out.append(token(text[i + 2:end], nxt == '[', text[i:end + 2]))
                    i = end + 2
                    continue
            match = _MATH_ENV_BEGIN_RE.match(text, i)
            if match and match.group(1) in MATH_DISPLAY_ENVIRONMENTS:
                end_tag = '\\end{' + match.group(1) + '}'
                end = _find_math_close(text, end_tag, match.end())
                if end >= 0:
                    whole = text[i:end + len(end_tag)]
                    out.append(token(whole, True, whole))
                    i = end + len(end_tag)
                    continue
            out.append(text[i:i + 2])            # any other escape stays for markdown2
            i += 2
            continue
        if ch == '$':
            run = 1
            while i + run < n and text[i + run] == '$':
                run += 1
            if run == 2:
                end = _find_math_close(text, '$$', i + 2)
                if end >= 0 and _math_body_ok(text[i + 2:end]):
                    out.append(token(text[i + 2:end], True, text[i:end + 2]))
                    i = end + 2
                    continue
            elif run == 1:
                end = _inline_dollar_close(text, i)
                if end >= 0:
                    out.append(token(text[i + 1:end], False, text[i:end + 1]))
                    i = end + 1
                    continue
            out.append(text[i:i + run])          # a money sign ($$$ too)
            i += run
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


def protect_markdown_math(text: str) -> tuple[str, list[dict], str]:
    """Model markdown with every formula replaced by a placeholder markdown2 leaves alone, the
    formulas ({'tex', 'display', 'source'}), and the placeholders' nonce. Code is left as written."""
    text = str(text or '')
    formulas = []
    nonce = uuid.uuid4().hex[:8].upper()
    if '$' not in text and '\\' not in text:
        return text, formulas, nonce
    out, last = [], 0
    for start, end in _markdown_code_regions(text):
        if start < last:
            continue
        out.append(_protect_math_in_text(text[last:start], formulas, nonce))
        out.append(text[start:end])
        last = end
    out.append(_protect_math_in_text(text[last:], formulas, nonce))
    return ''.join(out), formulas, nonce


def render_math_formula_html(tex: str, display: bool, source: str = '') -> str:
    """A formula for MathJax: its TeX in <script type="math/tex">, and the source as written
    shown until MathJax replaces it (MathJax removes the MathJax_Preview element)."""
    script_tex = re.sub(r'(?i)</(script)', r'< /\1', str(tex or ''))
    shown = source or (('$$%s$$' if display else '$%s$') % tex)
    kind = 'math/tex; mode=display' if display else 'math/tex'
    css = 'md-math md-math-display' if display else 'md-math'
    return (f'<span class="{css}"><span class="MathJax_Preview">{html.escape(shown)}</span>'
            f'<script type="{kind}">{script_tex}</script></span>')


def restore_markdown_math(rendered_html: str, formulas: list[dict], nonce: str) -> str:
    if not formulas:
        return rendered_html
    pattern = re.compile(f'BRXMATH{nonce}N(\\d+)X')
    parts = re.split(r'(<[^>]*>)', str(rendered_html))
    for index, part in enumerate(parts):
        if 'BRXMATH' not in part:
            continue
        if part.startswith('<'):   # inside a tag (an alt or title text): the source as plain text
            parts[index] = pattern.sub(
                lambda m: html.escape(formulas[int(m.group(1))]['source'], quote=True), part)
        else:
            parts[index] = pattern.sub(
                lambda m: render_math_formula_html(**formulas[int(m.group(1))]), part)
    return ''.join(parts)


def html_has_math(html_text: str) -> bool:
    return MATH_HTML_MARK in str(html_text or '')


# markdown2 2.5.5 reads **bold** by GitHub's rule: a closing ** right after punctuation must be
# followed by a space or punctuation, so "**我的判断：**这里" / "**「引用」**は" stay literal stars —
# common in model answers. markdown2_html marks each **…** the way 2.5.4 read it (per line, outside
# code) before markdown2 runs and puts <strong> there afterwards (2026-11-10). Checked on all 652
# saved answers: bold as before, plus the ** that 2.5.4 left as stars after an HTML block.
_MARKDOWN_BOLD_RE = re.compile(r'\*\*(?=\S)(.+?[*_]?)(?<=\S)\*\*')   # 2.5.4's rule, ** only (code-friendly: no __)
_MARKDOWN_RULE_LINE_RE = re.compile(r'^ {0,3}([*\-_])([ \t]*\1){2,}[ \t]*$')   # *** --- ___ lines
_MARKDOWN_CODE_RE = re.compile(r'(^[ \t]*(?:```|~~~).*?^[ \t]*(?:```|~~~)[ \t]*$|`+[^`\n]*?`+)', re.S | re.M)


def markdown2_html(text, **kwargs) -> str:
    """markdown2.markdown with **bold** read as markdown2 2.5.4 did (see above). The marks are
    full-width brackets around a random code: no markdown syntax, never part of a link, not escaped."""
    nonce = uuid.uuid4().hex[:12]
    opening, closing = f'【{nonce}o】', f'【{nonce}c】'

    def bold(segment):
        lines = segment.split('\n')
        for i, line in enumerate(lines):
            if '**' in line and not _MARKDOWN_RULE_LINE_RE.match(line):
                lines[i] = _MARKDOWN_BOLD_RE.sub(lambda match: opening + match.group(1) + closing, line)
        return '\n'.join(lines)

    parts = _MARKDOWN_CODE_RE.split(str(text or ''))   # odd parts are code: left as they are
    marked = ''.join(part if i % 2 else bold(part) for i, part in enumerate(parts))
    html = markdown2.markdown(marked, **kwargs)
    if nonce not in html:
        return html
    # inside code markdown2 found itself (an indented block) the marks are the plain ** again
    html = re.sub(r'<(pre|code)\b.*?</\1>',
                  lambda match: match.group(0).replace(opening, '**').replace(closing, '**'), html, flags=re.S)
    # a heading's id is made from its letters: the marks' letters go
    html = re.sub(r'\b(?:id|href)="[^"]*"',
                  lambda match: match.group(0).replace(opening, '').replace(closing, '')
                  .replace(nonce + 'o', '').replace(nonce + 'c', ''), html)
    return html.replace(opening, '<strong>').replace(closing, '</strong>')

# ── the extra forms ───────────────────────────────────────────────────────────────────────────────────
_HIGHLIGHT_RE = re.compile(r'(?<![=\w])==(?=\S)(.+?)(?<=\S)==(?![=\w])')
_DASH_ITEM_RE = re.compile(r'^(\s*)\+ (?=\S)')
_DASH_MARK = ''
PREVIEW_EXTRAS = ['code-friendly', 'fenced-code-blocks', 'footnotes', 'tables', 'code-color', 'pyshell', 'nofollow',
                  'cuddled-lists', 'header-ids', 'strike', 'task_list', 'link-patterns']
# A web address written as plain text becomes a link (Broccoli's rule; all four apps since 2026-11-28).
# The address ends before CJK punctuation and before a closing . , ; : ! ? of the sentence.
_URL_CHARS = r'[^\s<>()\[\]{}"\'`，。；！？、（）【】「」]'
_URL_LAST = r'[^\s<>()\[\]{}"\'`，。；！？、（）【】「」.,;:!?]'
LINK_PATTERNS = [
    (re.compile(r'(?i)\bhttps?://' + _URL_CHARS + '+' + _URL_LAST), r'\g<0>'),
    (re.compile(r'(?i)\bwww\.' + _URL_CHARS + '+' + _URL_LAST), r'http://\g<0>'),
]


def _extra_forms(text: str, highlight: bool = True) -> str:
    """==highlight== → <mark>; "+ item" marked as a dashed-list item. Code is left as written.
    highlight=False: HTML is escaped later (Broccoli's step outputs), so no <mark> is put in."""
    out, last = [], 0

    def convert(segment):
        lines = segment.split('\n')
        for index, line in enumerate(lines):
            if highlight and '==' in line:
                line = _HIGHLIGHT_RE.sub(r'<mark>\1</mark>', line)
            lines[index] = _DASH_ITEM_RE.sub(lambda m: m.group(1) + '- ' + _DASH_MARK, line)
        return '\n'.join(lines)

    for start, end in _markdown_code_regions(text):
        if start < last:
            continue
        out.append(convert(text[last:start]))
        out.append(text[start:end])
        last = end
    out.append(convert(text[last:]))
    return ''.join(out)


def _finish_extra_forms(rendered: str) -> str:
    """Each item carries its own look (markdown2 puts "- " and "+ " items that follow each other into one
    list, and wraps an item in <p> when a blank line is near)."""
    if _DASH_MARK in rendered:
        rendered = re.sub(r'<li>(\s*<p>)?' + _DASH_MARK, lambda m: '<li class="md-dash-item">' + (m.group(1) or ''), rendered)
        rendered = rendered.replace(_DASH_MARK, '')
    if 'task-list-item-checkbox' in rendered:
        # a box drawn as text: it shows the same in a web view and in Qt's own text view
        rendered = re.sub(r'<li>(\s*<p>)?\s*<input type="checkbox" class="task-list-item-checkbox" checked disabled>\s*',
                          lambda m: '<li class="md-task md-task-done">' + (m.group(1) or '') + '<span class="md-box">☑</span> ', rendered)
        rendered = re.sub(r'<li>(\s*<p>)?\s*<input type="checkbox" class="task-list-item-checkbox" disabled>\s*',
                          lambda m: '<li class="md-task">' + (m.group(1) or '') + '<span class="md-box">☐</span> ', rendered)
        rendered = rendered.replace('<ul class="contains-task-list">', '<ul>')
    return rendered


_FOOTNOTE_MARK_RE = re.compile(r'(<sup class="footnote-ref" id="fnref-[^"]*"><a href="#fn-([^"]*)">)(\d+)(</a></sup>)')


def fix_footnote_numbers(rendered: str) -> str:
    """markdown2 (2.5.5) numbers a footnote cited a second time with a running count, not with the
    note's own number: in "B[^2][^1]" the second [^1] showed "2" (2026-11-27). Every mark gets the
    number of the note it jumps to = that note's place in the list."""
    if 'footnote-ref' not in rendered:
        return rendered
    places = {name: index + 1 for index, name in enumerate(re.findall(r'<li id="fn-([^"]*)">', rendered))}
    rendered = _FOOTNOTE_MARK_RE.sub(lambda m: m.group(1) + str(places.get(m.group(2), m.group(3))) + m.group(4), rendered)
    # Marks side by side ([^4][^6]) read as one number (⁴⁶ = 46?) → a superscript comma between: ⁴,⁶
    # (2026-11-28, the same as Watermelon writes into Apple Notes, where touching superscripts merge).
    rendered = rendered.replace('</a></sup><sup class="footnote-ref"', '</a></sup><sup class="footnote-sep">,</sup><sup class="footnote-ref"')
    # The writer's own --- right before the notes: markdown2 adds a second line of its own → one line, as in Notes.
    return re.sub(r'(<hr\s*/?>\s*<div class="footnotes">\s*)<hr\s*/?>\s*', r'\1', rendered)


def render_markdown_body(text: str, extras=None, keep_line_breaks: bool = False, escape_html: bool = False) -> str:
    """Markdown → the HTML of the body (formulas protected, the extra forms understood). Every app's
    rendering goes through here (preview, answers, cards, Notes, exports).
    keep_line_breaks: a single line break is a break (cards, a selection copied from a rendered page).
    escape_html: HTML written in the text is shown as text (Broccoli's step outputs: a literal <table>
    in a found element must not become a real, unclosed table)."""
    text = str(text or '')
    extras = list(extras or PREVIEW_EXTRAS)
    if keep_line_breaks and 'break-on-newline' not in extras:
        extras.append('break-on-newline')
    options = {'extras': extras}
    if 'link-patterns' in extras:
        options['link_patterns'] = LINK_PATTERNS
    if escape_html:
        options['safe_mode'] = 'escape'
    protected, formulas, nonce = protect_markdown_math(_extra_forms(text, highlight=not escape_html))
    protected = re.sub(r'\|(\n(\t)*\n(\t)*)\|', '|\n|', protected)      # a blank line inside a table (as the apps always did)
    rendered = fix_footnote_numbers(markdown2_html(protected, **options))
    return restore_markdown_math(_finish_extra_forms(rendered), formulas, nonce)


# the colours of highlighted code (the "code-color" extra; the apps' sheet since their first versions)
CODE_COLOR_CSS = """
    .hll { background-color: #ffffcc }
    .c { color: #0099FF; font-style: italic } /* Comment */
    .err { color: #AA0000; background-color: #FFAAAA } /* Error */
    .k { color: #006699; font-weight: bold } /* Keyword */
    .o { color: #555555 } /* Operator */
    .ch { color: #0099FF; font-style: italic } /* Comment.Hashbang */
    .cm { color: #0099FF; font-style: italic } /* Comment.Multiline */
    .cp { color: #009999 } /* Comment.Preproc */
    .cpf { color: #0099FF; font-style: italic } /* Comment.PreprocFile */
    .c1 { color: #0099FF; font-style: italic } /* Comment.Single */
    .cs { color: #0099FF; font-weight: bold; font-style: italic } /* Comment.Special */
    .gd { background-color: #FFCCCC; border: 1px solid #CC0000 } /* Generic.Deleted */
    .ge { font-style: italic } /* Generic.Emph */
    .gr { color: #FF0000 } /* Generic.Error */
    .gh { color: #003300; font-weight: bold } /* Generic.Heading */
    .gi { background-color: #CCFFCC; border: 1px solid #00CC00 } /* Generic.Inserted */
    .go { color: #AAAAAA } /* Generic.Output */
    .gp { color: #000099; font-weight: bold } /* Generic.Prompt */
    .gs { font-weight: bold } /* Generic.Strong */
    .gu { color: #003300; font-weight: bold } /* Generic.Subheading */
    .gt { color: #99CC66 } /* Generic.Traceback */
    .kc { color: #006699; font-weight: bold } /* Keyword.Constant */
    .kd { color: #006699; font-weight: bold } /* Keyword.Declaration */
    .kn { color: #006699; font-weight: bold } /* Keyword.Namespace */
    .kp { color: #006699 } /* Keyword.Pseudo */
    .kr { color: #006699; font-weight: bold } /* Keyword.Reserved */
    .kt { color: #007788; font-weight: bold } /* Keyword.Type */
    .m { color: #FF6600 } /* Literal.Number */
    .s { color: #CC3300 } /* Literal.String */
    .na { color: #330099 } /* Name.Attribute */
    .nb { color: #336666 } /* Name.Builtin */
    .nc { color: #00AA88; font-weight: bold } /* Name.Class */
    .no { color: #336600 } /* Name.Constant */
    .nd { color: #9999FF } /* Name.Decorator */
    .ni { color: #999999; font-weight: bold } /* Name.Entity */
    .ne { color: #CC0000; font-weight: bold } /* Name.Exception */
    .nf { color: #CC00FF } /* Name.Function */
    .nl { color: #9999FF } /* Name.Label */
    .nn { color: #00CCFF; font-weight: bold } /* Name.Namespace */
    .nt { color: #330099; font-weight: bold } /* Name.Tag */
    .nv { color: #003333 } /* Name.Variable */
    .ow { color: #000000; font-weight: bold } /* Operator.Word */
    .w { color: #bbbbbb } /* Text.Whitespace */
    .mb { color: #FF6600 } /* Literal.Number.Bin */
    .mf { color: #FF6600 } /* Literal.Number.Float */
    .mh { color: #FF6600 } /* Literal.Number.Hex */
    .mi { color: #FF6600 } /* Literal.Number.Integer */
    .mo { color: #FF6600 } /* Literal.Number.Oct */
    .sa { color: #CC3300 } /* Literal.String.Affix */
    .sb { color: #CC3300 } /* Literal.String.Backtick */
    .sc { color: #CC3300 } /* Literal.String.Char */
    .dl { color: #CC3300 } /* Literal.String.Delimiter */
    .sd { color: #CC3300; font-style: italic } /* Literal.String.Doc */
    .s2 { color: #CC3300 } /* Literal.String.Double */
    .se { color: #CC3300; font-weight: bold } /* Literal.String.Escape */
    .sh { color: #CC3300 } /* Literal.String.Heredoc */
    .si { color: #AA0000 } /* Literal.String.Interpol */
    .sx { color: #CC3300 } /* Literal.String.Other */
    .sr { color: #33AAAA } /* Literal.String.Regex */
    .s1 { color: #CC3300 } /* Literal.String.Single */
    .ss { color: #FFCC33 } /* Literal.String.Symbol */
    .bp { color: #336666 } /* Name.Builtin.Pseudo */
    .fm { color: #CC00FF } /* Name.Function.Magic */
    .vc { color: #003333 } /* Name.Variable.Class */
    .vg { color: #003333 } /* Name.Variable.Global */
    .vi { color: #003333 } /* Name.Variable.Instance */
    .vm { color: #003333 } /* Name.Variable.Magic */
    .il { color: #FF6600 } /* Literal.Number.Integer.Long */
"""


# ── the page ──────────────────────────────────────────────────────────────────────────────────────────
import os
import urllib.parse

# MathJax: the app's own copy (MathJax-2.7.9/, the trimmed copy the apps ship — no network); only
# when an app has none, the public copy.
MATHJAX_CDN = 'https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.9/MathJax.js?config=TeX-MML-AM_CHTML'
_MATHJAX_FOLDER = ['']


def set_mathjax_folders(*folders) -> str:
    """The first of `folders` that holds MathJax.js becomes the page's MathJax; returns it ('' = none)."""
    _MATHJAX_FOLDER[0] = next((folder for folder in folders if folder and os.path.isfile(os.path.join(folder, 'MathJax.js'))), '')
    return _MATHJAX_FOLDER[0]


def mathjax_source() -> str:
    folder = _MATHJAX_FOLDER[0] or set_mathjax_folders(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MathJax-2.7.9'))
    if folder:
        return 'file://' + urllib.parse.quote(os.path.join(folder, 'MathJax.js')) + '?config=TeX-MML-AM_CHTML'
    return MATHJAX_CDN


def preview_palette(dark: bool) -> dict:
    """The apps' own colours: the table they always had, and what is drawn to go with it."""
    if dark:
        return {'line': '#5A5A5E', 'head': '#3A3A3A', 'cell': '#343436', 'soft': '#343436', 'muted': '#A0A0A6',
                'mark': 'rgba(180, 95, 230, 0.38)', 'link': '#6CB6FF', 'bar': '#6A8F95'}
    return {'line': '#999999', 'head': '#b5cfd2', 'cell': '#dcddc0', 'soft': '#EEF0E4', 'muted': '#6E6E73',
            'mark': 'rgba(180, 95, 230, 0.24)', 'link': '#0A66C2', 'bar': '#8FB3B8'}


def preview_css(dark: bool, text_color: str) -> str:
    p = preview_palette(dark)
    return """
    table { font-family: verdana, arial, sans-serif; font-size: 11px; color: %(text)s; border: 1px solid %(line)s;
            border-collapse: collapse; margin: 0.6em 0; }
    th { background: %(head)s; border: 1px solid %(line)s; padding: 8px; }
    td { background: %(cell)s; border: 1px solid %(line)s; padding: 8px; }
    table, th, td { color: %(text)s !important; }
    blockquote { margin: 0.6em 0; padding: 2px 0 2px 12px; border-left: 3px solid %(bar)s; color: %(muted)s; }
    blockquote p { margin: 0.25em 0; white-space: pre-line; }
    hr { border: none; border-top: 1px solid %(line)s; height: 0; margin: 1em 0; }
    mark { background-color: %(mark)s; color: inherit; padding: 0 2px; border-radius: 3px; }
    code { font-family: Menlo, Courier, monospace; font-size: 0.88em; background-color: %(soft)s; padding: 1px 4px; border-radius: 4px; }
    pre { background-color: %(soft)s; border: 1px solid %(line)s; border-radius: 4px; padding: 8px 10px; overflow-x: auto; }
    pre code { background: none; padding: 0; border-radius: 0; font-size: 0.88em; }
    a { color: %(link)s; }
    img, video { max-width: 100%%; height: auto; }
    li.md-task { list-style-type: none; margin-left: -1.2em; }
    li.md-task p, li.md-dash-item p { margin: 0.2em 0; }
    li.md-task .md-box { font-family: "Apple Symbols", Menlo, sans-serif; margin-right: 2px; }
    li.md-task-done { color: %(muted)s; }
    li.md-dash-item { list-style-type: "–  "; }
    sup, sub { font-size: 0.75em; }
    body { overflow-wrap: break-word; }   /* a long web address wraps instead of running off the edge (2026-11-28) */
    .md-math-display { display: block; margin: 0.6em 0; }
    """ % dict(p, text=text_color)


def mathjax_head(rendered_body: str) -> str:
    """The MathJax scripts — only when the page has a formula. MathJax typesets our formula scripts and
    never looks for $ in the text itself."""
    if not html_has_math(rendered_body):
        return ''
    config = dict(MATHJAX_CONFIG, displayAlign='left', displayIndent='4em', skipStartupTypeset=False,
                  TeX={'equationNumbers': {'autoNumber': 'AMS'}})
    return ('<script type="text/x-mathjax-config">MathJax.Hub.Config(%s);</script>\n<script src="%s"></script>'
            % (json.dumps(config), mathjax_source()))


def preview_page(rendered_body: str, *, font_family: str, font_size: int, background: str, text_color: str,
                 dark: bool, extra_css: str = '') -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
    html, body { margin: 0; padding: 0; font-size: %dpx; font-family: "%s"; background-color: %s; color: %s; }
%s
%s
</style>
%s
</head>
<body>
<div id="%s">%s</div>
%s
</body>
</html>
""" % (int(font_size), font_family, background, text_color, preview_css(dark, text_color) + CODE_COLOR_CSS, extra_css,
       mathjax_head(rendered_body), PREVIEW_ROOT_ID, rendered_body, _PREVIEW_UPDATE_SCRIPT)


# ── a preview that follows the typing without being loaded again (2026-11-30) ────────────────────────
# Ryan: "不要有变化就重新回到第一行，插入图片总是回到第一行很烦。保持在原来的位置比较好" / "一边输入一边闪那种
# 东西如果可以没有的话就太好了。不仅是 watermelon，strawberry 等等其他的这种有同时 realtime 功能的地方都可以修复".
# Every key used to load the whole page again (setHtml): the page jumped back to its first line, went blank
# for a moment, and every picture and formula was drawn again. Now the page is loaded once; after that the
# script below takes the new rendering, keeps every block that did not change (with its pictures and its
# typeset formulas) and replaces only the changed ones. Nothing is reloaded, so the page stays where it is.
PREVIEW_ROOT_ID = 'md-preview-root'
# For any page that shows a rendering inside one element (Strawberry's previews use it from their own page):
#   mdPatchBlocks(root, html)  → the blocks put in (an array, maybe empty); null = cannot be done block by block
#   mdTypesetBlocks(blocks, html) → MathJax draws the formulas of those blocks only (all of them again when the
#                                   text numbers its formulas: the numbers of the whole page are counted anew)
PATCH_BLOCKS_JS = """
window.mdPatchBlocks = function (root, html) {
  function loose(parent) {          // text standing outside every block: such a page is set whole
    for (var i = 0; i < parent.childNodes.length; i++) {
      var node = parent.childNodes[i];
      if (node.nodeType === 3 && node.nodeValue.replace(/\\s+/g, '') !== '') { return true; }
    }
    return false;
  }
  var holder = document.createElement('div');
  holder.innerHTML = html;
  if (loose(root) || loose(holder)) { return null; }
  var fresh = Array.prototype.slice.call(holder.children), old = Array.prototype.slice.call(root.children);
  var sources = fresh.map(function (node) { return node.outerHTML; });
  var head = 0;
  while (head < old.length && head < fresh.length && old[head].__mdSource === sources[head]) { head++; }
  var tail = 0;
  while (tail < old.length - head && tail < fresh.length - head &&
         old[old.length - 1 - tail].__mdSource === sources[fresh.length - 1 - tail]) { tail++; }
  var before = tail > 0 ? old[old.length - tail] : null;
  for (var i = head; i < old.length - tail; i++) { root.removeChild(old[i]); }
  var added = [];
  for (var j = head; j < fresh.length - tail; j++) {
    fresh[j].__mdSource = sources[j];
    root.insertBefore(fresh[j], before);
    added.push(fresh[j]);
  }
  return added;
};
window.mdFlashBlocks = function (blocks, edge, ground) {
  // what was just put in: the page goes to it and it flashes once (Watermelon, 2026-11-30: "插入的时候也有动画，
  // 然后也能知道插入到哪里去了")
  if (!blocks || !blocks.length) { return 0; }
  blocks[0].scrollIntoView({block: 'center', behavior: 'smooth'});
  blocks.forEach(function (node) {
    if (!node.animate) { return; }
    node.animate([{boxShadow: '0 0 0 3px ' + edge, backgroundColor: ground, borderRadius: '6px'},
                  {boxShadow: '0 0 0 3px rgba(0,0,0,0)', backgroundColor: 'rgba(0,0,0,0)', borderRadius: '6px'}],
                 {duration: 1400, easing: 'ease-out'});
  });
  return blocks.length;
};
window.mdTypesetBlocks = function (blocks, html) {
  if (!(window.MathJax && MathJax.Hub && MathJax.Hub.Queue)) { return false; }
  var math = blocks.filter(function (node) { return node.querySelector('script[type^="math/tex"]') !== null; });
  if (!math.length) { return true; }
  if (/\\\\(begin\\{(equation|align|gather|multline|eqnarray)\\}|label\\{|tag\\{|eqref\\{)/.test(html) && MathJax.InputJax && MathJax.InputJax.TeX) {
    MathJax.Hub.Queue(['resetEquationNumbers', MathJax.InputJax.TeX], ['PreProcess', MathJax.Hub], ['Reprocess', MathJax.Hub]);
  } else {
    MathJax.Hub.Queue(['Typeset', MathJax.Hub, math]);
  }
  return true;
};
"""
_PREVIEW_UPDATE_SCRIPT = """<script>
%s
(function () {
  var root = document.getElementById('%s');
  if (!root) { return; }
  for (var i = 0; i < root.children.length; i++) { root.children[i].__mdSource = root.children[i].outerHTML; }
  window.__mdPreviewUpdate = function (html) {
    var hasMath = html.indexOf('type="math/tex') >= 0;
    if (hasMath && !(window.MathJax && MathJax.Hub)) { return -1; }      // this page was loaded without the formula engine
    var added = window.mdPatchBlocks(root, html);
    if (added === null) { return -1; }
    window.__mdLastAdded = added;
    if (hasMath) { window.mdTypesetBlocks(added, html); }
    return added.length;
  };
})();
</script>""" % (PATCH_BLOCKS_JS, PREVIEW_ROOT_ID)


def _preview_loaded(view, ok):
    state = getattr(view, '_md_preview_state', None)
    if not state or state.get('loaded'):
        return
    state['loaded'] = True
    pending = state.pop('pending', None)
    if ok and pending is not None:
        show_preview(view, pending[0], pending[1], pending[2], shell=state['shell'])


def show_preview(view, rendered_body: str, page_html, base_url=None, shell=''):
    """Show a rendered preview in a QWebEngineView. `page_html`: the whole page for `rendered_body` (made by
    preview_page), or a function that makes it — it is only needed the first time and when `shell` (anything
    that says how the page looks: font, size, colours…) is not what the loaded page was made with. Otherwise
    only the blocks that changed are replaced inside the loaded page: no reload, the page stays where it was
    scrolled, nothing flashes. Returns True when the whole page was (or is being) loaded."""
    state = getattr(view, '_md_preview_state', None)
    needs_math = html_has_math(rendered_body)

    def load():
        if not getattr(view, '_md_preview_hooked', False):
            view._md_preview_hooked = True
            view.loadFinished.connect(lambda ok, v=view: _preview_loaded(v, ok))
        view._md_preview_state = {'shell': shell, 'loaded': False, 'math': needs_math, 'token': 0}
        html_text = page_html() if callable(page_html) else page_html
        if base_url is None:
            view.setHtml(html_text)
        else:
            view.setHtml(html_text, base_url)
        return True

    if not state or state['shell'] != shell or (needs_math and not state['math']):
        return load()
    if not state['loaded']:
        state['pending'] = (rendered_body, page_html, base_url)     # the page is still coming: the newest text goes in when it is there
        return True
    state['token'] += 1
    token = state['token']

    def done(result):
        current = getattr(view, '_md_preview_state', None)
        if current is not state or state['token'] != token:
            return
        if not isinstance(result, (int, float)) or isinstance(result, bool) or result < 0:
            load()                                                   # not a page of ours any more (or it cannot be patched)

    view.page().runJavaScript('window.__mdPreviewUpdate ? window.__mdPreviewUpdate(%s) : -1' % json.dumps(rendered_body), done)
    return False


def forget_preview(view):
    """The view was given other content directly (cleared, another page): the next show_preview loads whole."""
    if getattr(view, '_md_preview_state', None) is not None:
        view._md_preview_state = None


# ── "bold reading" (the first part of every word in bold) on a rendered page ─────────────────────────
# ── quick ways for typing in a long text (2026-11-21) ────────────────────────────────────────────────
# Ryan: the bold reading view "放到长文档上速度非常慢。会影响所有输入框的输入速度". Measured on 45 000
# characters: the bold took 406 ms and the Markdown 73 ms on EVERY key, and while that ran on its thread the
# interface got its turn only every 14 ms. Both now remember what they made: a key changes one piece, the
# rest is taken from memory (2 ms and 0.3 ms). The results are the same as before, piece for piece.
_BIONIC_MEMORY = {}
_BIONIC_MEMORY_MAX = 60000
_BLOCK_MEMORY = {}
_BLOCK_MEMORY_MAX = 20000
_TAG_SPLIT = re.compile(r'(<!--.*?-->|<[^>]+>)', re.S)
_TAG_NAME = re.compile(r'</?\s*([a-zA-Z][a-zA-Z0-9]*)')
_VOID_TAGS = frozenset(('br', 'img', 'hr', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'source', 'track', 'wbr'))
_NO_BOLD_TAGS = frozenset(('pre', 'code', 'script', 'style', 'kbd'))
_NO_BOLD_CLASS = re.compile(r'class\s*=\s*["\'][^"\']*\b(?:md-math|md-box)\b')


# A web address written as plain text (not a link) is left exactly as it is: the bold reading used to
# cut it into words and space out its %-codes (2026-11-28, Ryan's article: "https:www.nsd…", "E 7% 87%").
_BARE_ADDRESS = re.compile(r'(?:https?|ftp)://[!-~]+|www\.[!-~]+')


def _bionic_mark(text: str, transform) -> str:
    """Plain text → HTML with the reading aid's <b>; web addresses in it untouched."""
    out, last = [], 0
    for found in _BARE_ADDRESS.finditer(text):
        out.append(_bionic_words(text[last:found.start()], transform))
        out.append(html.escape(found.group(0), quote=False))
        last = found.end()
    out.append(_bionic_words(text[last:], transform))
    return ''.join(out)


def _bionic_words(text: str, transform) -> str:
    if not text.strip():
        return html.escape(text, quote=False)
    marked = html.escape(transform(text), quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', marked, flags=re.S).replace('**', '')


def bionic_html(rendered_body: str, transform) -> str:
    """Applies `transform` (plain text → the same text with **…** around what is to be bold) to the TEXT of
    a rendered page: tags, code, formulas and addresses are never touched. The page is walked tag by tag
    (no tree is built) and what was made for a piece of text is remembered, so typing in a long text only
    costs the piece that changed."""
    try:
        return _bionic_html_quick(rendered_body or '', transform)
    except Exception:
        return _bionic_html_tree(rendered_body, transform)


def _bionic_html_quick(body: str, transform) -> str:
    memory = _BIONIC_MEMORY
    if len(memory) > _BIONIC_MEMORY_MAX:
        memory.clear()
    out, stack = [], []          # stack: (tag name, text under it is left alone)
    blocked = 0
    for piece in _TAG_SPLIT.split(body):
        if not piece:
            continue
        if piece[0] == '<' and piece[-1] == '>':
            if piece.startswith('<!'):
                out.append(piece)
                continue
            found = _TAG_NAME.match(piece)
            name = found.group(1).lower() if found else ''
            if name in ('strong', 'b'):
                continue                             # the bold of this view is the reading aid, not the author's
            if name and name not in _VOID_TAGS and not piece.endswith('/>'):
                if piece[1] == '/':
                    for index in range(len(stack) - 1, -1, -1):
                        if stack[index][0] == name:
                            blocked -= sum(1 for _n, b in stack[index:] if b)
                            del stack[index:]
                            break
                else:
                    no_bold = name in _NO_BOLD_TAGS or bool(_NO_BOLD_CLASS.search(piece))
                    stack.append((name, no_bold))
                    blocked += no_bold
            out.append(piece)
            continue
        if blocked or not piece.strip():
            out.append(piece)
            continue
        marked = memory.get(piece)
        if marked is None:
            marked = memory[piece] = _bionic_mark(html.unescape(piece), transform)
        out.append(marked)
    return ''.join(out)


_FENCE_LINE = re.compile(r'^ {0,3}(```|~~~)')
_NOT_A_PLAIN_START = re.compile(r'^(?:[ \t]|[-*+][ \t]|\d+[.)][ \t]|>|\||<|:|\[\^|={3,}\s*$|-{3,}\s*$|\*{3,}\s*$|_{3,}\s*$)')
_WHOLE_ONLY = re.compile(r'(?m)^ {0,3}\[[^\]]+\]:[ \t]|\[\^[^\]]+\]|^ {0,3}<(?!!--)[a-zA-Z]')


def _markdown_blocks(text: str):
    """The text cut where one part cannot change how the next is read: at blank lines before a heading or
    before an ordinary paragraph — never inside a code block or a $$ formula. None = this text must be
    rendered whole (footnotes, link definitions, raw HTML blocks reach across such cuts)."""
    if _WHOLE_ONLY.search(text):
        return None
    blocks, current, fence, formula, blank = [], [], None, False, False
    for line in text.split('\n'):
        mark = _FENCE_LINE.match(line)
        if mark and not formula:
            fence = None if fence == mark.group(1) else (fence or mark.group(1))
        elif not fence and line.count('$$') % 2 == 1:
            formula = not formula
        if not line.strip():
            blank = True
            current.append(line)
            continue
        if blank and current and not fence and not formula and not mark and (
                line.startswith('#') or not _NOT_A_PLAIN_START.match(line)) and line.count('$$') % 2 == 0:
            blocks.append('\n'.join(current))
            current = []
        blank = False
        current.append(line)
    if current:
        blocks.append('\n'.join(current))
    return None if (fence or formula) else blocks


def render_markdown_body_quick(text: str) -> str:
    """render_markdown_body for a text that is being typed in: every block is rendered by itself and
    remembered, so a key costs the block it is in. A text that cannot be cut safely is rendered whole."""
    text = str(text or '')
    blocks = _markdown_blocks(text) if len(text) > 4000 else None
    if not blocks or len(blocks) < 2:
        return render_markdown_body(text)
    memory = _BLOCK_MEMORY
    if len(memory) > _BLOCK_MEMORY_MAX:
        memory.clear()
    out, used = [], {}
    for block in blocks:
        got = memory.get(block)
        if got is None:
            got = memory[block] = _heading_id_parts(render_markdown_body(block))
        pieces, names = got
        if not names:
            out.append(pieces[0])
            continue
        made = []
        for piece, name in zip(pieces, names):      # a heading name used before gets -2, -3 … as in a whole render
            count = used.get(name, 0) + 1
            used[name] = count
            made.append(piece)
            made.append(name if count == 1 else '%s-%d' % (name, count))
        made.append(pieces[-1])
        out.append(''.join(made))
    return '\n'.join(out)


_HEADING_ID = re.compile(r'(<h[1-6]\b[^>]*?\bid=")([^"]*)(")')


def _heading_id_parts(rendered: str):
    """A rendered block as (the text around its heading names, the names) — the names without the -2, -3
    the block gave to names it holds twice."""
    pieces, names, seen, last = [], [], {}, 0
    for found in _HEADING_ID.finditer(rendered):
        name = found.group(2)
        for base, count in seen.items():
            if name == '%s-%d' % (base, count + 1):
                name = base
                break
        seen[name] = seen.get(name, 0) + 1
        pieces.append(rendered[last:found.start(2)])
        names.append(name)
        last = found.end(2)
    pieces.append(rendered[last:])
    return pieces, names


def _bionic_html_tree(rendered_body: str, transform) -> str:
    """Applies `transform` (plain text → the same text with **…** around what is to be bold) to the TEXT of
    a rendered page: tags, code, formulas and addresses are never touched. (Doing it on the Markdown
    source broke everything that is not plain words: formulas, <sup>, tables, task boxes.)"""
    from bs4 import BeautifulSoup, NavigableString
    soup = BeautifulSoup(rendered_body or '', 'html.parser')
    for strong in soup.find_all(['strong', 'b']):
        strong.unwrap()                      # the bold of this view is the reading aid, not the author's
    for node in list(soup.find_all(string=True)):
        if not isinstance(node, NavigableString) or type(node) is not NavigableString:
            continue                         # comments, doctype …
        if not str(node).strip() or node.find_parent(['pre', 'code', 'script', 'style', 'kbd']) is not None:
            continue
        if node.find_parent(class_='md-math') is not None or node.find_parent(class_='md-box') is not None:
            continue
        marked = _bionic_mark(str(node), transform)
        node.replace_with(BeautifulSoup(marked, 'html.parser'))
    return str(soup)

