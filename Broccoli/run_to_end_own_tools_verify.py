#!/usr/bin/env python3
"""Run to the end stopped over Broccoli's own tools (2026-12-12, Ryan: "应该显示的弹窗没出现，这个我觉得是 bug？ …
改，改就是了").

What happened on 12-12 (日程检查 10:30, Noon report 14:00, both run to the end, approval on Auto):
  1. Broccoli's own file edit tool, writing in the conversation's own folder, was refused as "an MCP tool would
     send or change something outside this Mac" — although the review said "local" — and the run stopped
     "waiting for you".
  2. The model was told "The file change was denied by the user." and told Ryan to click Allow in a window that
     this mode never shows.
  3. The Noon report was saved to Tomato at 14:07 ("Saved "Noon report", the report of 2026-12-12 up to 14:00."),
     but the judge's quote of that was rejected: only terminal / Computer Use / browser output counted. The run
     saved it three more times.

  A  the gate helper: own tools / app tools the review calls local go on; an outside service's tool, or what the
     review would ask about, stops the run; All auto stops nothing; the text says it was a rule, not the user
  B  the real gate (MyWidget.on_mcp_tool_permission_requested) on a run going to the end
  C  the real tool loop (AsyncChatThread._run_completion_with_mcp_tools) with the real permission request, the real
     gate and the real file edit tool: the file is written, Tomato's save is kept as evidence, the outside tool is
     refused with the rule's words
  D  the judge: Tomato's "Saved …" proves the criterion (the 12-12 quote, word for word); the judge, the planner and
     the next round are shown the tool calls; the report never sends the user to an approval window

Run:  python3 run_to_end_own_tools_verify.py
      BROCCOLI_SRC=<Broccoli_26new-655….py> python3 run_to_end_own_tools_verify.py     # what 655 did
HOME is a temp folder: real settings and data are never touched; no network, no real model.
"""
import importlib.util
import json
import os
import sys
import tempfile
import threading
import time
import types

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ.setdefault('QTWEBENGINE_CHROMIUM_FLAGS', '--disable-gpu --disable-gpu-compositing')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['HOME'] = tempfile.mkdtemp(prefix='broccoli_run_to_end_tools_home_')   # before Broccoli is loaded
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = os.environ.get('BROCCOLI_SRC') or os.path.join(HERE, 'Broccoli_26new.py')
spec = importlib.util.spec_from_file_location('Broccoli_26new', SRC)
m = importlib.util.module_from_spec(spec)
sys.modules['Broccoli_26new'] = m
spec.loader.exec_module(m)

m.objc = None
m.AppKit = None
m.w1 = m.window_about()
m.w2 = m.window_update()
w = m.MyWidget()

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print('%s %02d %s%s' % ('PASS' if ok else 'FAIL', len(results), name,
                            (' | ' + str(detail)[:400]) if detail and not ok else ''), flush=True)


def set_level(level):
    m.update_settings_globals(m.auto_approve_level_globals(level) if hasattr(m, 'auto_approve_level_globals')
                              else {'auto_approve_all': level != 'ask'})


TOMATO = 'app-connector:com.ryanthehito.tomato'
OWN = 'app-connector:' + str(getattr(m, 'BROCCOLI_BUNDLE_ID', 'com.ryanthehito.broccoli'))
LOCAL = {'decision': 'ok', 'level': 'local', 'ask_kinds': [], 'changes': []}
ASKS = {'decision': 'ok', 'level': 'ask', 'ask_kinds': ['send'], 'changes': []}
SAVED = 'Saved "Noon report", the report of 2026-12-12 up to 14:00.'      # Tomato's answer on 12-12, verbatim
RULE_WORDS = 'no approval window was shown and the user refused nothing'

# ── A. the gate helper ───────────────────────────────────────────────────────────────────────────────
set_level('auto')
state = m.autonomy_state_register(m.AutonomyRunState('run-a'))
run = {'run_id': 'run-a'}


def gate(source_id, review, *, manual=False, tool='t'):
    return m.autonomy_block_approval(run, 'mcp', {'source_id': source_id, 'tool_name': tool, 'mutating': True,
                                                  'review': review}, needs_manual=manual)


check('A1 Auto: Broccoli\'s file edit tool, review "local" → goes on (12-12: refused, the run stopped)',
      gate('broccoli_files', LOCAL, tool='broccoli_file_edit') == '' and not state.blocks, state.blocks)
check('A2 Auto: a Tomato tool and one of Broccoli\'s own tools, review "local" → go on',
      gate(TOMATO, LOCAL, tool='save_daily_report') == '' and gate(OWN, LOCAL) == '' and not state.blocks,
      state.blocks)
text = gate(TOMATO, ASKS, manual=True, tool='send_report_mail')
check('A3 Auto: the same app tool when the review would ask (sending …) → stops the run',
      'Blocked' in text and state.blocks and state.blocks[-1]['kind'] == 'needs_approval', state.blocks)
text = gate('notion-remote', LOCAL, tool='update_page')
check('A4 Auto: a tool of an outside service → stops the run, even when the review calls it local',
      'Blocked' in text and state.blocks[-1]['reason'] == 'An MCP tool would send or change something outside this Mac.',
      state.blocks[-1:])
check('A5 Auto: a review that sent it back, or no review at all → not let through on the tool\'s name alone',
      'Blocked' in gate(TOMATO, {'decision': 'reject', 'level': 'local'}) and 'Blocked' in gate('broccoli_files', {}))
check('A6 the text the model reads says it was Broccoli\'s rule — nobody asked, no window, the user refused nothing — '
      'and never to send the user to click Allow',
      RULE_WORDS in text and 'never ask them to click Allow' in text and 'denied by the user' not in text, text)
set_level('all')
check('A7 All auto: nothing stops the run (an outside tool, what the review would ask about)',
      gate('notion-remote', LOCAL) == '' and gate(TOMATO, ASKS, manual=True) == '')
set_level('auto')
check('A8 not going to the end → never interferes',
      m.autonomy_block_approval({'run_id': 'nobody'}, 'mcp', {'source_id': 'x', 'mutating': True}) == '')

# ── B. the real gate ────────────────────────────────────────────────────────────────────────────────
conversation = m.create_conversation_record('noon report', history_messages=[])['path']
m.autonomy_state_register(m.AutonomyRunState('run-b', conversation))
w._agent_runs_by_id = dict(getattr(w, '_agent_runs_by_id', {}) or {})
w._agent_runs_by_id['run-b'] = {'run_id': 'run-b', 'conversation_path': conversation,
                                'config': {'autonomy': {'enabled': True}, 'conversation_path': conversation}}


def gate_request(source_id, source_name, tool, review):
    request = {'run_id': 'run-b', 'conversation_path': conversation, 'source_name': source_name,
               'source_id': source_id, 'tool_name': tool, 'arguments': {'x': 1}, 'mutating': True,
               'read_only': False, 'permission_key': source_id + ':' + tool, 'review': review,
               'review_escalated': False, 'review_action': source_name + ' · ' + tool, 'decision': 'deny',
               'event': threading.Event()}
    w.on_mcp_tool_permission_requested(request)
    return request


own = gate_request('broccoli_files', 'Broccoli', 'broccoli_file_edit', LOCAL)
tomato = gate_request(TOMATO, 'Tomato', 'save_daily_report', LOCAL)
outside = gate_request('notion-remote', 'Notion', 'update_page', LOCAL)
check('B1 the gate: the file edit tool and Tomato\'s save are allowed by themselves (no window)',
      own['decision'] == 'allow' and tomato['decision'] == 'allow' and own.get('auto_approved')
      and own['event'].is_set() and tomato['event'].is_set(), (own['decision'], tomato['decision']))
check('B2 the gate: the outside tool is refused and the refusal carries the rule\'s words for the model',
      outside['decision'] == 'deny' and RULE_WORDS in str(outside.get('denied_text', '')) and outside['event'].is_set(),
      outside.get('denied_text'))

# ── C. the real tool loop ───────────────────────────────────────────────────────────────────────────
work = tempfile.mkdtemp(prefix='run_to_end_work_')
written = os.path.join(work, 'noon-report-submitted.md')
m.autonomy_state_register(m.AutonomyRunState('run-c', conversation))
w._agent_runs_by_id['run-c'] = {'run_id': 'run-c', 'conversation_path': conversation,
                                'config': {'autonomy': {'enabled': True}, 'conversation_path': conversation}}
reviewed = []


def fake_review(kind, action, **_kw):
    reviewed.append(kind)
    return dict(LOCAL, changes=[{'path': written, 'action': 'create'}] if kind == 'file_edit' else [])


m.review_agent_action = fake_review
mcp_calls = []


def fake_mcp(source, tool_name, arguments):
    mcp_calls.append(tool_name)
    return {'content': [{'type': 'text', 'text': SAVED}]} if tool_name == 'save_daily_report' else {
        'content': [{'type': 'text', 'text': 'page updated'}]}


m.call_mcp_source_tool = fake_mcp
if hasattr(m, 'DELIVERY_CHECK'):
    m.DELIVERY_CHECK['judge'] = lambda prompt, stop_event=None: json.dumps(
        {'status': 'done', 'files': [], 'missing': '', 'next': ''})

FILE_EDIT = m.FILE_EDIT_TOOL_NAME
toolmap = {
    FILE_EDIT: {'runtime': 'file_edit', 'source': {'id': 'broccoli_files'}, 'source_name': 'Broccoli',
                'tool_name': FILE_EDIT, 'description': 'Change a file through Broccoli.', 'read_only': False,
                'mutating': True, 'review_kind': 'file_edit', 'review_action': m.file_edit_review_action},
    'save_daily_report': {'source': {'id': TOMATO, 'app_connector': {}}, 'source_name': 'Tomato',
                          'tool_name': 'save_daily_report', 'read_only': False, 'mutating': True},
    'update_page': {'source': {'id': 'notion-remote'}, 'source_name': 'Notion', 'tool_name': 'update_page',
                    'read_only': False, 'mutating': True},
}
tooldefs = [{'type': 'function', 'function': {'name': name, 'description': name,
                                              'parameters': {'type': 'object', 'properties': {}}}} for name in toolmap]


class Writer:
    def __init__(self):
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(list(kwargs.get('messages') or []))
        if len(self.requests) == 1 and kwargs.get('tools'):
            calls = [(FILE_EDIT, {'path': written, 'action': 'create', 'content': '# 2026-12-12 截至 14:00\n',
                                  'summary': 'keep a copy of what was saved'}),
                     ('save_daily_report', {'kind': 'day', 'day': '2026-12-12', 'part': 'Noon report', 'text': '…'}),
                     ('update_page', {'page': 'diet', 'text': '…'})]
            message = types.SimpleNamespace(content='', tool_calls=[types.SimpleNamespace(
                id='c%d' % i, function=types.SimpleNamespace(name=n, arguments=json.dumps(a, ensure_ascii=False)))
                for i, (n, a) in enumerate(calls)])
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=message, finish_reason='tool_calls')])
        message = types.SimpleNamespace(content='Saved the Noon report.', tool_calls=[])
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=message, finish_reason='stop')])


writer = Writer()
client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=writer), base_url='http://fake.invalid')
thread = object.__new__(m.AsyncChatThread)
status = []
thread.config = {'endpoint': 'http://fake.invalid', 'model': 'writer', 'run_id': 'run-c', 'stream': False,
                 'question_text': 'Noon report', 'mode_index': 0, 'conversation_path': conversation}
thread.signals = types.SimpleNamespace(status=types.SimpleNamespace(emit=status.append),
                                       answer_reset=types.SimpleNamespace(emit=lambda: None),
                                       tool_permission=types.SimpleNamespace(emit=w.on_mcp_tool_permission_requested))
thread._emitted_any_delta = False
thread._finalize_idx = 0
thread._stop_event = threading.Event()
thread._memory_tool_changes = []
thread._consume_supplement_instruction = lambda continuation=False: ''
thread._reasoning_kwargs = lambda: {}
thread._build_toolbox = lambda: (tooldefs, toolmap)
started = time.monotonic()
answer, finish = thread._run_completion_with_mcp_tools(client, [{'role': 'user', 'content': 'Noon report'}])
c_state = m.autonomy_state_for_run('run-c')
tool_messages = {}
for item in (writer.requests[1] if len(writer.requests) > 1 else []):
    if item.get('role') == 'tool':
        tool_messages[item.get('tool_call_id')] = str(item.get('content') or '')
check('C1 the loop ran through (no wait for a window that never comes)',
      answer and time.monotonic() - started < 30 and len(writer.requests) >= 2, (answer, finish))
check('C2 Broccoli\'s file edit tool wrote the file in the work folder (12-12: refused)',
      os.path.isfile(written) and '截至 14:00' in open(written, encoding='utf-8').read(), tool_messages.get('c0'))
check('C3 Tomato\'s save ran; the outside tool did not', mcp_calls == ['save_daily_report'], mcp_calls)
check('C4 the outside tool\'s refusal reads as Broccoli\'s rule, not "denied by the user"',
      RULE_WORDS in tool_messages.get('c2', '') and 'denied by the user' not in tool_messages.get('c2', ''),
      tool_messages.get('c2'))
logged = [entry['tool'] for entry in getattr(c_state, 'tool_log', [])]
check('C5 what the file tool and Tomato returned is kept for the judge; the refused call is not',
      len(logged) == 2 and logged[0].endswith(FILE_EDIT) and logged[1] == 'Tomato · save_daily_report'
      and any(SAVED in entry['output'] for entry in getattr(c_state, 'tool_log', [])), logged)
check('C6 only the outside tool stopped the run', [b['detail'] for b in c_state.blocks] == ['update_page'],
      c_state.blocks)

# ── D. the judge, the planner, the report ──────────────────────────────────────────────────────────
contract = {'goal': 'Noon report', 'criteria': [
    {'id': 'c1', 'text': "The report is saved to Tomato as part 'Noon report' for 2026-12-12.", 'kind': 'system'}]}
d_state = m.AutonomyRunState('run-d', '', contract)
if hasattr(d_state, 'record_tool_result'):
    d_state.record_tool_result('Tomato · save_daily_report', {'part': 'Noon report'}, SAVED)
verdict = m.verify_autonomy_verdict({'status': 'done', 'criteria': [{'id': 'c1', 'met': True, 'evidence': SAVED}]},
                                    d_state)
check('D1 the 12-12 quote of Tomato\'s answer now proves the criterion (12-12: rejected, 3 more saves)',
      verdict['status'] == 'done' and verdict['criteria'][0]['met'], verdict['criteria'])
check('D2 a quote that is not in what the tool returned is still rejected',
      not m.verify_autonomy_verdict({'status': 'done', 'criteria': [
          {'id': 'c1', 'met': True, 'evidence': 'Saved "Evening report"'}]}, d_state)['criteria'][0]['met'])
judge_text = '\n'.join(str(x.get('content', '')) for x in m.build_autonomy_judge_messages('Noon report', d_state, [], 1))
check('D3 the judge is shown the tool calls and what they returned, and told such a result can prove a criterion',
      'Tool calls of this run and what each tool itself returned' in judge_text and SAVED in judge_text
      and 'what a tool itself returned' in judge_text, judge_text[-600:])
planner = m.build_autonomy_planner_note(d_state, 2, None)
digest = m.autonomy_round_digest(d_state, None)
check('D4 the planner and the next round\'s steps see the save that already worked (so it is not saved again)',
      SAVED in digest and '[tool] Tomato · save_daily_report' in digest
      and 'Tool calls already made in this run' in planner and SAVED in planner, (digest, planner[-500:]))
report = m.build_autonomy_report_instructions({'status': 'blocked', 'reason': 'x'})
check('D5 the report of a stopped run never sends the user to an approval window',
      'never tell the user to click Allow' in report and 'never say they refused something' in report)

# ── R. a real judge (REAL_SETTINGS=<settings_profiles.json> REAL_PROFILE=<profile>; the file is only read) ────
REAL_SETTINGS, REAL_PROFILE = os.environ.get('REAL_SETTINGS', ''), os.environ.get('REAL_PROFILE', '')
if REAL_SETTINGS and REAL_PROFILE:
    with open(REAL_SETTINGS, encoding='utf-8') as handle:
        real = next((p for p in json.load(handle).get('profiles') or [] if p.get('name') == REAL_PROFILE), None)
    real = m.normalize_profile_entry(dict(real), REAL_PROFILE)
    # made-up content with the shape of 12-12's Noon report run (no real diary data leaves this Mac)
    r_contract = {'goal': "Write today's Noon report and save it to Tomato with save_daily_report.", 'criteria': [
        {'id': 'c1', 'text': "The report is saved to Tomato as part 'Noon report' for 2026-12-12.",
         'check': "save_daily_report returns success for part 'Noon report'.", 'kind': 'system'},
        {'id': 'c2', 'text': "The report starts with the heading '# 2026-12-12 截至 14:00'.", 'kind': 'info'}]}
    step_text = ('I wrote the report and saved it with save_daily_report (kind day, day 2026-12-12, part Noon report).\n\n'
                 '# 2026-12-12 截至 14:00\n\n## 进度\n\n| 项目 | 已经吃了 | 目标 | 还差 |\n|---|---|---|---|\n'
                 '| 热量 | 650 kcal | 2400 kcal | 1750 kcal |\n\n## 提醒\n\n- 下午加一份蛋白质。')
    verdicts = []
    for attempt in range(3):
        r_state = m.AutonomyRunState('run-r%d' % attempt, '', r_contract)
        r_state.record_tool_result('Tomato · save_daily_report', {'kind': 'day', 'day': '2026-12-12',
                                                                  'part': 'Noon report'}, SAVED)
        results_r = [{'capability': 'task_reasoning', 'metadata': {'goal': 'write and save the Noon report'},
                      'text_output': step_text}]
        r_state.record_step_results(results_r)
        started = time.time()
        raw = w._run_profile_chat_completion(real, m.build_autonomy_judge_messages(
            'Noon report: write it and save it to Tomato.', r_state, results_r, 1),
            reasoning_effort=m.FIXED_CALL_EFFORT['autonomy_round'])
        verdict = m.verify_autonomy_verdict(m.parse_json_object_from_text(raw) or {}, r_state)
        print('   (real judge %.0f s) %s | c1 quote: %s' % (time.time() - started, verdict['status'],
                                                         verdict['criteria'][0].get('evidence') or
                                                         verdict['criteria'][0].get('rejected_evidence')), flush=True)
        verdicts.append(verdict)
    check('R1 a real judge, three times: Tomato\'s "Saved …" proves c1 and the run is done in round 1',
          all(v['criteria'][0]['met'] and v['status'] == 'done' for v in verdicts),
          [(v['status'], v['criteria']) for v in verdicts])

failed = [name for name, ok in results if not ok]
print('\nRUN TO THE END · OWN TOOLS: %d/%d passed (%s)' % (len(results) - len(failed), len(results),
                                                          os.path.basename(SRC)), flush=True)
os._exit(1 if failed else 0)
