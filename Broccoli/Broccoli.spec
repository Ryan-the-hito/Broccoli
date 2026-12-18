# -*- mode: python ; coding: utf-8 -*-
# Broccoli.app — build from this folder with the project's PyInstaller:
#     /Users/ryanshen/Documents/A-workingfilewithp3.11/.venv/bin/pyinstaller --noconfirm Broccoli.spec
#
# Everything the app needs sits next to this spec (checked 2026-10-26, Broccoli_26new-337):
#   Broccoli.py (= Broccoli_26new.py), browser_use_worker.py, computer_use_worker.py,
#   broccoli_python.py (2026-11-12: the app's own Python for the code runner — see "BroccoliPython" below),
#   computer_use_display.py, computer_use_experience.py, smooth_widgets.py,
#   the images / icons / default .txt files below, vendor/ (xterm + mermaid.min.js),
#   i18n/*.qm (the UI in twelve languages besides English, 2026-12-07), MathJax-2.7.1/ (formulas in the Agent conversation),
#   open_connector/ (2026-10-29: the built-in Open Connector server — Settings › Connected apps),
#   codexbar/ (2026-10-30: CodexBar's command-line build for the usage bars — Settings › Usage),
#   agentsview/ (2026-10-31: reads the AI sessions on this Mac for the AI tasks column — Settings › AI tasks),
#   office_editor/ + office_editor_bridge.py + office_files.py (2026-11-11: Word / Excel / PowerPoint in
#   the editor — see "Office editor" below),
#   cli_proxy/ (2026-11-12: CLIProxyAPI for subscription sign-ins — Settings › Models › Subscriptions),
#   glass_kit.py, markdown_preview.py, watermelon_notes.py, app_desktop.py (2026-11-28: shared by all five
#   apps; byte copies of the source folder's, which are copies of shared/),
#   task_email.py (2026-12-04, 598: the result of a scheduled task sent to the person's mailbox — plain SMTP
#   from Python's own smtplib / ssl / email; the sender passwords in the login keychain through pyobjc's
#   Security, already a hidden import; nothing new to sign, no new entitlement),
#   carry_tidy.py (2026-12-07, 620: what is kept from one run to the next is tidied — a scheduled task's files, the
#   permanent memory, the dated notes, the Wiki; plain Python, imported at the top of Broccoli.py),
#   local_hub.py + local_mlx.py (2026-12-05, 608: the models downloaded in Settings › Models › Local models —
#   the presets, Hugging Face search, the store on disk; the MLX runtime's processes), local_mlx_worker.py +
#   BroccoliLocalModels.spec + mlx_runtime/ (2026-12-06: the process those models run in, built as
#   Contents/Helpers/BroccoliLocalModels.app — see "Local models (MLX)" below).
# A missing one stops the build (REQUIRED below) instead of shipping an app without it.
# (Last synced from the source folder 2026-12-18, Broccoli_26new-692 = 2.0.25, unreleased (releases/latest =
#  v2.0.24, built from 650). 692: the local doors moved to 46152 / 46153 (49152 / 49153 are the first ports macOS
#  hands out by chance; Ollama held 49152), the old ports still listened on when free; nothing new to ship (the PopClip
#  extensions and the userscript live in the GitHub repo, updated there). 691: two more Side-job rows (External answers, Computer Use rules); nothing new to
#  ship. 2026-12-18 components: CLIProxyAPI v8.1.31, Open Connector v1.12.1 (licences same); libraries:
#  claude-agent-sdk 0.2.199 (Claude Code 2.1.352), openai-codex-cli-bin 0.179.0 (LICENSE / NOTICE same as
#  rust-v0.178.0), urllib3 2.8.1, openai 3.73.0 (packaging prep, same day). 690: Settings › Models › Side-job models (each side job picks its model, default =
#  Default chat's; the review model moved there); the background look rests at a daily time, when not in use, while
#  locked / asleep, skips a picture almost the same as the last. Only Broccoli.py + i18n changed; Quartz (already a
#  hidden import) for the lock check; nothing new to ship. 689: icons of the round buttons light in the dark theme.
#  678-688: Terminal tabs get the login shell's PATH; the model bar below the window; the
#  question being answered joined under the typeset conversation; Antigravity's agy on the Terminal page (the person's
#  own copy, not shipped); one Send while an answer is written; voice input that sends by itself; conversations that
#  wait for each other's results; Broccoli's own data folder is not backed up any more. Changed: Broccoli.py,
#  voice_input.py, i18n (13 languages, none unfinished). No new module, import, program, entitlement or data file.
#  Outside programs: Open Connector v1.12.0, agentsview v0.52.0, CLIProxyAPI v8.1.29, CodexBar v0.87.0 (licences same).
#  Libraries: claude-agent-sdk 0.2.198 (Claude Code 2.1.351), openai-codex-cli-bin 0.178.0, openai 3.72.0.
#  Before that, 2026-12-14, 677: a question a task asks a model is answered inside the task (no new conversation);
#  "Show on all Spaces" reaches other apps' full-screen Spaces (windows made and marked before the Dock icon, put back
#  when the system drops them). Only Broccoli.py changed (nothing new to ship). 676: only the floating prompt editor is as wide as the attachment tray (nothing new to ship). 657-675: no round / step cap on "Run to the end" (a run-time setting instead); roles and
#  the Models panel; the step cards (glass, per step, from the bar); Profiles is the first page of Settings › General;
#  roles for every conversation; the Discussion page as a chat; used-up models go last and switching has no cap; the
#  agent's own web-page tool (broccoli_browser_page) = browser_use_worker.py --pages, which also imports cdp_use
#  (named below); CLIProxyAPI runs without its own cooldown; branches from the right-click menu. No new module,
#  program, entitlement or data file; i18n regenerated (13 languages, none unfinished); glass_kit.py = shared/.
#  Outside programs: CLIProxyAPI v8.1.25, CodexBar v0.87.0 (licences same).
#  Libraries: claude-agent-sdk 0.2.193 (Claude Code 2.1.346), openai-codex-cli-bin 0.177.4 (LICENSE / NOTICE same as
#  rust-v0.177.4), openai 3.68.0; same files as before except new openai submodules.
#  Before that, 2026-12-12, 656: a run that goes on to the end no longer stops over Broccoli's own file tool or
#  an app's tool on this Mac when the review calls the call local; what a tool returned counts as proof for the
#  judge; a run stopped by that rule is told it was the rule, not the user. No new import, file or string.
#  655: Settings › General › Automatic approval is one table of three levels (Ask me /
#  Auto / All auto — the new All auto asks nothing, sudo / sending / payments included; new globals key
#  auto_approve_everything), and the old "full autonomy" is now "Run to the end", a page of its own with an example
#  conversation (25 General pages). No new import, module or file; new i18n/translations_feature_approval_levels.py
#  (source only, gen_ts.py globs it), ten languages/*.json, every .qm regenerated, none unfinished.
#  651–654: a scheduled task's conversation group is made with the task (its models can
#  be chosen before the first run) + a new tool update_group_profile (92 tools); the usage bars share the whole
#  capsule however many there are, and how many (1–5, default 3) is a setting; the usage color drop-downs show the
#  whole name. No new import, module or file; i18n regenerated (one new string, four shortened), none unfinished.
#  Outside programs: CLIProxyAPI v8.1.21 (licence same). Libraries: claude-agent-sdk 0.2.192 (Claude Code
#  2.1.345), openai-codex-cli-bin 0.177.1 (LICENSE / NOTICE same as rust-v0.177.1), sherpa-onnx + core 2.0.4,
#  idna 3.22. Nothing new to ship.
#  Earlier, 2026-12-11 = 650 (2.0.24). 642–650: the editor / reader opened again when the system put them on no desktop;
#  Settings › Models › Profiles page + create_profile_test; Broccoli's own settings as tools (update_settings ~100
#  more, local models, Wiki, saved lists, Computer Use rules: 91 tools); six step capabilities as tools of the
#  toolbox (speech/video to text, text to speech, image / video generation, web search); Settings › Prompts › Tools
#  with a switch per tool (app_mcp_host.py reads the family's _tools_off.json — copied again); link names read only
#  from a page's start (a 36 GB model file link froze the app); 649–650: the Tools table gets the settings table look, its columns fit it. Only new import: CoreFoundation (already a hidden
#  import); profile_tests.json is user data. i18n: three new translations_feature_*.py, ten languages/*.json,
#  .qm/.ts regenerated = identical, none unfinished. Nothing new to ship.
#  Earlier, 2026-12-10 afternoon = 641 (2.0.23). 641: the delivery check sees the whole run, an answer written is no longer taken back
#  and lost, a scheduled task's answer missing most of its sections is replaced by the run's own report file (or
#  asked for once more, or mailed marked ⚠️); a new tool send_task_email (82 tools); format_base.py changed (copied
#  again from shared/); i18n regenerated (three new strings, none unfinished). Nothing new to ship.
#  640: the two local doors (49153 for timed tasks, 49152 for the browser) are tried again every 5 s when
#  they cannot open and reopened when they close; a run with a HOME of its own (a test) takes a free port instead —
#  standard library only, nothing new to ship. 639: five tools for what 614-638 added (list_agent_roles, update_conversation_roles,
#  update_conversation_effort, get / set_ui_language) and the setting conversation_auto_names — 81 tools. 638: what
#  opened on hover stays while the pointer is on its way to it and closes 0.8 s after it left (a setting); 637: the
#  roles of a conversation another Mac runs; 634: roles that work on a question instead of the planner; 633: one
#  thinking level for a conversation or a group; 628: new conversations named from the person's own words; 629:
#  scheduled tasks faster (a timeout moves on to the next model, the format check looks at the skeleton); 620 / 625:
#  what is kept from one run to the next is tidied, NEW module carry_tidy.py (REQUIRED + hidden import below); 621:
#  @ Claude Code / Codex go on with a chosen earlier session; 622 / 624: a tool error no longer drops a step, what
#  was found is kept; 619: the update window redone, with this version's release notes; 616 / 618: the UI in
#  thirteen languages and "System Language" — ten new i18n/broccoli_<code>.qm (folder_datas takes every .qm; the
#  twelve are in REQUIRED now); 614, 615, 617, 623, 626, 627, 630-632, 635, 636: smaller changes and fixes. Outside
#  programs: CodexBar v0.86.0, agentsview v0.51.0, CLIProxyAPI v8.1.20 (licences same); the other two unchanged.
#  Libraries: openai 3.66.0, openai-codex-cli-bin 0.175.0 (LICENSE / NOTICE same as rust-v0.175.0),
#  pyinstaller-hooks-contrib 2026.11; claude-agent-sdk 0.2.190 (Claude Code 2.1.337) is the latest; held as before.)
# (Before that: synced 2026-12-06, Broccoli_26new-613 = 2.0.23, still unreleased (releases/latest =
#  v2.0.22). 613: three tools for the models on this Mac (list_local_models, search_local_models,
#  create_local_model_download; 76 tools). 612: bringing the main window out has one way in, approval windows no longer
#  lock the app; 611: the settings pages' checkbox rows; 610: a deliverable that is not done yet is gone on with by
#  itself, task e-mails go to nobody until addresses are ticked; 609: parallel steps share their result sheets;
#  608: the local models moved to MLX (sherpa-onnx is gone: no longer imported, no longer shipped; the voice
#  detector's and the noise remover's small models are MLX files in voice_input/sound_models); 607: a step's
#  several searches merged into one result sheet; 603-606: steps and the final answer share one toolbox and one
#  loop; 602: files the AI makes go into the conversation's own work folder; 601: the task e-mail settings redone.
#  Outside programs: agentsview v0.50.0, CLIProxyAPI v8.1.17 (licences same); the other three unchanged.
#  Libraries: claude-agent-sdk 0.2.190 (Claude Code 2.1.337), openai 3.65.0, openai-codex-cli-bin 0.174.0 (LICENSE /
#  NOTICE same as rust-v0.174.0); held as before. MLX runtime (its own environment): mlx 0.32.5, mlx-lm 0.32.2,
#  mlx-audio 0.6.9 — the latest — with MLX's build for macOS 14 (MLX_MACOS=14.0 mlx_runtime/build.sh: the build pip
#  takes on this Mac is for macOS 27 only; the macOS 14 one gave the same transcripts and chat answers here, no
#  slower, 371 MB instead of 439 MB). The worker app is built before the QtWebEngine check, not between it and the
#  analysis.)
# (Before that: synced 2026-12-04 (second sync that day), Broccoli_26new-600 = 2.0.23, still unreleased
#  (releases/latest = v2.0.22). 599 + 600: a window marked for every Space that the system took off every Space while it
#  was hidden comes up all the same (shared app_desktop.keep_window_on_its_spaces; main window, circle, shelf;
#  600: asked only on the Mac's real screen — offscreen there is no system window);
#  598: scheduled-task results by e-mail, NEW module task_email.py (REQUIRED + hidden import below);
#  597: copied tasks share one format base (format_base.py changed); 596: any picture is converted to JPEG / PNG
#  before it goes to a model. Outside programs: agentsview v0.49.1, CLIProxyAPI v8.1.15 (licences same); the other
#  three unchanged. Libraries that day: openai 3.63.0, lxml 6.2.1, markdown2 2.5.6, Pygments 2.21.0,
#  prompt-toolkit 3.0.53, pynput 1.8.2, mistune 3.4.0, idna 3.21 (held: browser-use 0.13.14 and its pins, numpy,
#  cryptography, pandas; openai-codex-cli-bin stays 0.172.0).
#  Before that, the same day: Broccoli_26new-595 = 2.0.23 (595: an AI edit of a Word / PowerPoint file is no longer dropped — what became of an edit is said under the answer, a file that is no longer in the editor is written directly, the editor's state is taken when the question is sent, a script that writes an office file is not a hand edit, refused tool rounds are not counted, a Word paragraph bold as a whole is **marked** in its text view (office_files.py); 594: a task's fixed format, new module format_base.py (shared/); 593: the share picture no longer cuts a wide table's last column; 592: every request to a model of Settings › Models moves on to the next one of its row when it cannot be reached; a camera's raw picture (.dng) from the phone or attached here becomes a JPEG; 591: every "default model" is Settings › Models › Default chat's first usable one, the profile shown on the profiles page only the last fallback; 590: the dictation's translation uses Settings › Models › Default chat's order, not the active profile; 589: the circle's dictation is translated while it is spoken, sentence by sentence; 588: a shortcut for a same-place screenshot into the attachments, not sent; 587: the region screenshot shortcut goes into an open web bar; 586: a global shortcut is not passed on; 585: a picture reaches a web chat once; 583-584: usual steps in the Models panel and the group settings' Models page; 582: the review of an app's tool; 579-581: memory —
#  glass windows, pictures read from macOS and worker threads no longer kept; a hung Browser Use start is stopped;
#  the planner reads the saved memory; iPhone messages wait in Queued prompts). No new module or file to bundle.
#  Before that: 2026-11-28, Broccoli_26new-578 = 2.0.23 (578: app_family.py, the one prompt when
#  Broccoli needs another app of ours), still unreleased (573 translate after
#  dictation, 574-576 fixes, 577 the five apps share glass_kit / markdown_preview / watermelon_notes / app_desktop:
#  start on login, one copy at a time, Dock click, system notifications, error log); Open Connector v1.11.0, CLIProxyAPI v8.1.8 (licences same);
#  lxml 6.2.0. Before that: 2026-11-27, Broccoli_26new-572 = 2.0.23 (2.0.22 is released; 570: a skill
#  step can call the tools other apps bring, an app's data is changed only through its tools; 571: the remaining
#  right-click menus are the system's); CLIProxyAPI v8.1.7; openai 3.60.0, sherpa-onnx 2.0.3; no new modules.
#  Before that: 2026-11-26, Broccoli_26new-569 = 2.0.22 (546-569: Broccoli's own 69 tools
#  + other apps' tools through app_mcp_host.py, a step can ask the person, skill-creator, editor / reader in the menu,
#  memory sync between Macs, web send / capture rules, MCP names after the model); agentsview v0.48.0, CLIProxyAPI v8.1.4;
#  libraries: claude-agent-sdk 0.2.189 (Claude Code 2.1.332), openai 3.59.0, openai-codex-cli-bin 0.172.0 (LICENSE /
#  NOTICE same as rust-v0.172.0), watchdog 7.1.1. Before that: 2026-11-22, Broccoli_26new-545 = 2.0.22 (the circle's
#  "Don't Insert"; its choosers used at once, what was said heard again; its dictated words editable on the card);
#  CodexBar v0.85.0, CLIProxyAPI v8.1.0 (same day); other outside programs and libraries as below. Before that: 2026-11-21, Broccoli_26new-541 = 2.0.21; Open Connector v1.10.1,
#  CLIProxyAPI v8.0.80. Libraries that day: claude-agent-sdk 0.2.187 (Claude Code 2.1.330), openai 3.57.0,
#  openai-codex-cli-bin 0.171.0 (Codex 0.171.0; LICENSE / NOTICE checked against rust-v0.171.0), sherpa-onnx 2.0.2. Before that: 2026-11-19, Broccoli_26new-537 = 2.0.20;
#  browser-use 0.13.14, checked at build time below. Before that: 2026-11-17, Broccoli_26new-524; Open Connector v1.10.0,
#  CodexBar v0.84.0, agentsview v0.47.0, CLIProxyAPI v8.0.76, Office editor v0.0.9 — all the latest
#  releases on 2026-11-17; claude-agent-sdk 0.2.183 (Claude Code 2.1.326), openai 3.52.0,
#  openai-codex-cli-bin 0.169.0 (Codex 0.169.0). Built with
#  PyInstaller 6.22.3 + hooks-contrib 2026.10: PyMuPDF 2.x and charset-normalizer 3.5 need its hooks.)
#
# BroccoliPython (2026-11-12): a fourth program in Contents/MacOS, built from broccoli_python.py like
# the two workers and sharing their libraries. It reads a command line like python3 and is what
# Settings › General › Code runners uses for Python in the packaged app (the main program is not a
# Python command: started with "-I -c <code>" it is a second Broccoli that leaves at once, status 0,
# no output). It can import everything the app ships (numpy, pandas, requests, openpyxl …) and the
# whole standard library (standard_library_modules() below adds what the app itself never imports).
# Nothing extra to sign: it is signed with the app, like the workers.
#
# Open Connector: open_connector/ is refreshed from the source folder's open_connector_update.py
# (official release build, checksum, licence check, test run). The server goes into
# Contents/Frameworks/open_connector as an executable. SIGN IT LIKE THE APP, with the same
# entitlements.plist (allow-jit …): it is a JavaScript engine and runs much faster with JIT —
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/open_connector/open-connector-darwin-arm64
# then sign the app as usual (an app signed with --deep re-signs it the same way) and notarize.
#
# CodexBar: codexbar/ is refreshed with the source folder's external_update.py (update codexbar
# --copy-to <this folder>): official release, checksum, licence check (MIT), test run. Its
# CodexBarCLI goes into Contents/Frameworks/codexbar as an executable and must find its plug-in
# bundle CodexBar_CodexBarCore.bundle beside it (shipped as data, linked in next to it). Sign it
# like Open Connector:
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/codexbar/CodexBarCLI
# It is the only CodexBar the app uses (no CodexBar app needed); its settings live in
# ~/BroccoliAppPath/CodexBar/config.json.
#
# agentsview: agentsview/ is refreshed with external_update.py (update agentsview --copy-to <this
# folder>): official release, checksum, licence check (MIT), test run. Its single executable goes
# into Contents/Frameworks/agentsview (the app looks in sys._MEIPASS/agentsview). Sign it like the
# others (it is a Go program and needs no JIT, the entitlements do no harm):
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/agentsview/agentsview
# Its data lives in ~/BroccoliAppPath/AgentsView.
#
# CLIProxyAPI (2026-11-12): cli_proxy/ is refreshed with external_update.py (update cli_proxy
# --copy-to <this folder>): official release, checksum, licence check (MIT), test run. Its single
# executable goes into Contents/Frameworks/cli_proxy (the app looks in sys._MEIPASS/cli_proxy). Sign
# it like agentsview (a Go program too):
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/cli_proxy/cli-proxy-api
# Its settings and sign-ins live in the user's data folder (CLIProxy/).
#
# Voice input and local models (2026-11-16): voice_input/BroccoliVoice is Broccoli's own helper for
# dictation and for the Mac's own models (Apple's speech recognizer and language model; Swift;
# rebuild with voice_input/build.sh after changing voice_input_helper.swift — needs the macOS 26
# SDK). It goes into Contents/Frameworks/voice_input and is the program that opens the microphone,
# so it must be signed WITH entitlements.plist (com.apple.security.device.audio-input):
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/voice_input/BroccoliVoice
# Not tried yet with a real Developer ID build: whether macOS asks for the microphone in Broccoli's
# name (it should: Broccoli starts the helper) is to be checked on the first signed build.
#
# Local models (MLX) (2026-12-06; the models themselves are never packaged: the user downloads them in
# Settings › Models › Local models). They run in a process of their own, local_mlx_worker.py, built from the MLX
# runtime's OWN Python — mlx_runtime/env next to this spec, made once with
#     MLX_MACOS=14.0 mlx_runtime/build.sh && mlx_runtime/env/bin/pip install -r mlx_runtime/requirements-build.txt
# (MLX_MACOS=14.0: MLX's build for macOS 14, so the worker runs wherever Broccoli runs — pip alone takes the build
# for the Mac it runs on, and one made on macOS 27 needs 27; the check after QT_MINIMUM_MACOS stops such a build)
# — by BroccoliLocalModels.spec, which this spec runs by itself before its own analysis (with its own PyInstaller
# cache, under build/), and then puts the result into the app as
#     dist/Broccoli.app/Contents/Helpers/BroccoliLocalModels.app      (~370 MB; local_mlx.packaged_worker_path())
# A nested app, not a fifth program in Contents/MacOS: its libraries are other versions of Broccoli's own (numpy,
# transformers …) and keep their own Frameworks / Resources. Signing: like every nested app — its Mach-O files
# (the executable with entitlements.plist), then the .app itself, before the outer app (Ryan's script does it in its
# steps 4 and 5). No new entitlement: it opens no microphone and needs nothing of the system. Without
# INCLUDE_LOCAL_MODELS the app still runs; Settings then says the models cannot run in this copy.
#
# Office editor (2026-11-11): office_editor/ is the bundled office-editing component (ranuts/document
# = the ONLYOFFICE web editors + their converter as WebAssembly, AGPL-3.0, ~530 MB of static files).
# It is refreshed as a whole with the source folder's external_update.py (update office_editor
# --copy-to <this folder>): the release's container image is read from the registry, checked, test-run
# (open + save a Word, an Excel and a PowerPoint file with the network blocked) and only then put in
# place; nothing inside office_editor/site is ever edited (corrections live in manifest.json "fixups").
# All of it ships as data in sys._MEIPASS/office_editor: nothing in it is an executable, so there is
# nothing extra to sign. office_editor_bridge.py (the local file server + the one adapter class that
# knows this component) and office_files.py (text view of .docx / .xlsx / .pptx for the AI edit flow;
# needs python-docx, openpyxl, python-pptx, lxml) are plain modules next to Broccoli.py. Without the
# folder the app still runs: office files then open in the Reader only.
#
# Claude CLI (INCLUDE_CLAUDE_CLI): also a JavaScript engine; Anthropic ships it signed with allow-jit,
# so once re-signed it needs the same entitlements or it may not start:
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/claude_agent_sdk/_bundled/claude
#
# Codex (INCLUDE_CODEX_CLI, 2026-11-10): OpenAI's native programs from the PyPI package
# openai-codex-cli-bin, signed by OpenAI with hardened runtime; codex and codex-code-mode-host use
# allow-jit + allow-unsigned-executable-memory (in entitlements.plist), so give all four the same:
#     for f in bin/codex bin/codex-code-mode-host bin/codex-exec-server codex-path/rg; do
#       codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         "dist/Broccoli.app/Contents/Frameworks/codex_cli_bin/$f"; done
#
# QtWebEngine placeholder version (2026-11-07; put in by the end of this spec, the reason is there):
# a tiny do-nothing library that `codesign --deep` on the app does NOT reach. Sign it with the same
# identity (no entitlements: it never runs):
#     codesign --force --options runtime --timestamp \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Frameworks/PyQt6/Qt6/lib/QtWebEngineCore.framework/Versions/Resources
#
# Local models' worker (2026-12-06): Contents/Helpers/BroccoliLocalModels.app — first every Mach-O file inside it
# (its executable Contents/MacOS/BroccoliLocalModels with entitlements.plist, its libraries without), then the
# nested app itself, then the outer app:
#     codesign --force --options runtime --timestamp --entitlements entitlements.plist \
#         --sign "Developer ID Application: <your name> (<team id>)" \
#         dist/Broccoli.app/Contents/Helpers/BroccoliLocalModels.app
#
# Order: these (Codex: four files) first, the app last (signing anything inside afterwards breaks the app's
# signature). Signing the app with --deep re-signs the first four as well (not the placeholder): give
# that command the same --options runtime --timestamp --entitlements entitlements.plist, or they
# lose JIT. Check before notarizing: codesign --verify --deep --strict dist/Broccoli.app (silent = good).
# entitlements.plist (2026-11-27): + com.apple.security.automation.apple-events — the app runs osascript for
# Notes / Reminders / controlling other apps, and a hardened-runtime app without it is refused (-1743) and
# never even asked about. Camera: not used by the app (no entry needed).

import os
import re
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

SPEC_DIR = Path(SPECPATH)

os.makedirs(os.path.join(SPECPATH, 'build', 'Broccoli'), exist_ok=True)

block_cipher = None

# The version is the app's own (VERSION = '…' in Broccoli.py): the bundle, its Info.plist and the
# in-app updater never disagree. Raise it there before a release.
_version = re.search(r"^VERSION\s*=\s*['\"]([^'\"]+)['\"]",
                     (SPEC_DIR / 'Broccoli.py').read_text(encoding='utf-8'), re.M)
if not _version:
    raise RuntimeError('VERSION = "…" was not found in Broccoli.py')
__version__ = _version.group(1)

# Claude Code sessions go through claude_agent_sdk. It first runs the Claude CLI bundled inside
# the SDK (~240 MB, arm64) — what the app uses when run from source — and only otherwise looks for
# an installed `claude` (~/.npm-global/bin, ~/.local/bin, /usr/local/bin …).
# True: ship it (the packaged app behaves like the source). False: rely on the installed CLI.
INCLUDE_CLAUDE_CLI = True

# @Codex runs the Codex OpenAI ships in its PyPI package openai-codex-cli-bin (module codex_cli_bin:
# bin/codex + helpers, ~400 MB arm64, Apache-2.0) first, and only otherwise an installed `codex`
# (Ryan 2026-11-10: both Agent targets use the bundled copies). The app looks for it where the
# package's own bundled_codex_path() points: <package>/bin/codex beside codex-package.json.
INCLUDE_CODEX_CLI = True

# Local models (2026-12-06): build BroccoliLocalModels.app (BroccoliLocalModels.spec, the MLX runtime's own Python)
# and put it into Contents/Helpers. False: an app whose downloaded models cannot run (Settings says so).
INCLUDE_LOCAL_MODELS = True

REQUIRED = [
    'Broccoli.py', 'browser_use_worker.py', 'computer_use_worker.py', 'broccoli_python.py',
    'computer_use_display.py', 'computer_use_experience.py', 'smooth_widgets.py',
    'Broccolimen.icns', 'Broccolidsk.icns', 'Broccolimen.png',
    'plus2.png', 'set2.png', 'transfer2.png', 'list.png',
    'wechat50.png', 'wechat20.png', 'wechat10.png', 'wechat5.png',
    'alipay50.png', 'alipay20.png', 'alipay10.png', 'alipay5.png',
    'api.txt', 'api2.txt', 'bear.txt', 'output.txt', 'which.txt', 'command.txt', 'history.txt',
    'wp.txt', 'third.txt', 'timeout.txt', 'showref.txt', 'modelnow.txt', 'UI_short.txt', 'showhide.txt',
    'vendor/xterm/xterm.js', 'vendor/xterm/xterm.css', 'vendor/xterm/addon-fit.js', 'vendor/mermaid.min.js',
    # 2026-10-28: the terminal tab's wide characters, renderers and clickable links
    'vendor/xterm/addon-unicode11.js', 'vendor/xterm/addon-webgl.js', 'vendor/xterm/addon-canvas.js',
    'vendor/xterm/addon-web-links.js',
    'i18n/broccoli_zh_CN.qm', 'i18n/broccoli_ja_JP.qm',
    # 2026-12-07 (616): ten more UI languages (i18n/languages/<code>.json → gen_ts.py → .ts → lrelease → .qm)
    'i18n/broccoli_de.qm', 'i18n/broccoli_es.qm', 'i18n/broccoli_fr.qm', 'i18n/broccoli_it.qm', 'i18n/broccoli_pt_BR.qm',
    'i18n/broccoli_tr.qm', 'i18n/broccoli_ru.qm', 'i18n/broccoli_th.qm', 'i18n/broccoli_ko.qm', 'i18n/broccoli_zh_TW.qm',
    'MathJax-2.7.1/MathJax.js', 'MathJax-2.7.1/config/TeX-MML-AM_CHTML.js',
    # 2026-10-29: the built-in Open Connector server, what it was taken from and its licence
    'open_connector/open-connector-darwin-arm64', 'open_connector/manifest.json',
    'open_connector/LICENSE.txt', 'open_connector/NOTICE.md',
    # 2026-11-07: from v1.9.9 on LICENSE.txt is "Apache 2.0 with OOMOL conditions" and points at the
    # full Apache 2.0 text, shipped beside it
    'open_connector/LICENSE-APACHE-2.0.txt',
    # 2026-10-30: CodexBar's command-line build (usage bars), its plug-in bundle and licences
    'codexbar/CodexBarCLI', 'codexbar/manifest.json', 'codexbar/LICENSE.txt', 'codexbar/THIRD_PARTY_NOTICES',
    'codexbar/VERSION', 'codexbar/CodexBar_CodexBarCore.bundle/Contents/Info.plist',
    # 2026-10-31: agentsview (AI tasks column), what it was taken from and its licence
    'agentsview/agentsview', 'agentsview/manifest.json', 'agentsview/LICENSE.txt',
    # 2026-11-12: CLIProxyAPI (subscription sign-ins), what it was taken from and its licence (MIT)
    'cli_proxy/cli-proxy-api', 'cli_proxy/manifest.json', 'cli_proxy/LICENSE.txt',
    # 2026-11-16: voice input — the module and the dictation helper (built by voice_input/build.sh
    # from voice_input/voice_input_helper.swift; Apple's on-device recognizer, macOS 26+)
    'voice_input.py', 'voice_input/BroccoliVoice',
    # the sound before a downloaded speech model hears it — the voice detector's and the noise remover's small
    # models, found by voice_sound_models_dir(). 2026-12-05 (608): MLX files (Silero VAD, MIT; DeepFilterNet 3,
    # MIT / Apache-2.0), each in a folder of its own under sound_models/ (the .onnx ones of 2026-11-21 are gone)
    'voice_input/sound_models/silero-vad/model.safetensors', 'voice_input/sound_models/silero-vad/config.json',
    'voice_input/sound_models/deepfilternet/model.safetensors', 'voice_input/sound_models/deepfilternet/config.json',
    # 2026-11-16: the models on this Mac as ordinary profiles (a small local server answered by BroccoliVoice)
    'local_models.py',
    # the speech models Broccoli downloads and runs itself (2026-12-05: on MLX, in the worker process below)
    'local_speech.py',
    # 2026-12-05 (608): the downloadable models (presets, Hugging Face search, the store) and the MLX runtime's
    # processes; 2026-12-06: the worker and what builds it (see "Local models (MLX)" above)
    'local_hub.py', 'local_mlx.py', 'local_mlx_worker.py', 'BroccoliLocalModels.spec',
    'mlx_runtime/build.sh', 'mlx_runtime/requirements.txt', 'mlx_runtime/requirements-build.txt',
    # 2026-11-10: the bundled Codex's licence (Apache-2.0) and notice, from openai/codex rust-v0.167.0
    # (2026-11-21: byte-identical in rust-v0.171.0, the bundled version now)
    'codex_cli/LICENSE.txt', 'codex_cli/NOTICE.txt',
    # 2026-11-11: Word / Excel / PowerPoint in the editor — the two modules, the component, what it
    # was taken from and its licence (AGPL-3.0) and notice
    'office_files.py', 'office_editor_bridge.py',
    'app_mcp_host.py',   # 2026-11-26: Broccoli's own tools for other AI apps + the family's shared tool host (since 551)
    # 2026-11-28 (577): the modules all five apps now share (byte copies of shared/): the glass / menus / dialogs,
    # the Markdown rendering, Apple Notes, and the desktop behaviour (start on login, one copy, Dock click,
    # system notifications, error log)
    'glass_kit.py', 'markdown_preview.py', 'watermelon_notes.py', 'app_desktop.py',
    'app_family.py',     # 2026-11-28 (578): the one prompt when Broccoli needs another app of ours (shared/app_family.py)
    'format_base.py',    # 2026-12-03 (594): a task's fixed format — its base, the check of a result (shared/format_base.py)
    'task_email.py',     # 2026-12-04 (598): scheduled-task results by e-mail (imported at the top of Broccoli.py)
    'carry_tidy.py',     # 2026-12-07 (620): what is kept from one run to the next is tidied (imported at the top of Broccoli.py)
    'office_editor/manifest.json', 'office_editor/LICENSE.txt', 'office_editor/NOTICE.txt',
    'office_editor/site/editor.html', 'office_editor/site/sdkjs/common/AllFonts.js',
    'office_editor/site/sdkjs/common/wasm/x2t/x2t.wasm.br',
]
_missing = [name for name in REQUIRED if not (SPEC_DIR / name).is_file()]
if _missing:
    raise RuntimeError('Missing next to Broccoli.spec: ' + ', '.join(_missing))


def folder_datas(folder, target=None, skip=(), only_suffixes=None):
    """Every file of a folder next to this spec, keeping its layout; without .DS_Store,
    __pycache__ and the relative sub-folders in `skip`."""
    base = SPEC_DIR / folder
    target = Path(target or folder)
    out = []
    for root, dirs, files in os.walk(base):
        rel = Path(root).relative_to(base)
        dirs[:] = sorted(d for d in dirs if d != '__pycache__' and (rel / d).as_posix() not in skip)
        for name in sorted(files):
            if name == '.DS_Store' or (only_suffixes and not name.endswith(only_suffixes)):
                continue
            out.append((str(Path(root) / name), str(target / rel)))
    return out


# browser_use_worker.py is written for the browser-use 0.13 series (0.13.14 is its last release).
# 1.0 is a different program and most of the worker's calls do not exist there, so a build made
# with any other series would ship a Browser Use that cannot run a single step. Stop here instead.
# (Ryan, 2026-11-19: stay on the old version until the new one is adapted on purpose. The same
# series is named in browser_use_worker.py SUPPORTED_LIBRARY_SERIES and pinned for pip in the
# source folder's pip-constraints.txt.)
from importlib.metadata import version as _installed_version
BROWSER_USE_SERIES = '0.13.'
BROWSER_USE_VERSION = _installed_version('browser-use')
if not BROWSER_USE_VERSION.startswith(BROWSER_USE_SERIES):
    raise SystemExit(f'browser-use {BROWSER_USE_VERSION} is installed in the build environment, but Broccoli '
                     f'works with {BROWSER_USE_SERIES}x only. Put it back: pip install "browser-use==0.13.14"')

browser_automation_hiddenimports = (
    collect_submodules('browser_use')
    + collect_submodules('cdp_use')     # browser_use_worker.py --pages talks to Chrome with it directly
    + collect_submodules('playwright')
)
browser_automation_datas = (
    collect_data_files('browser_use')
    + collect_data_files('playwright')
)

# BroccoliPython runs code the models write, so it gets the whole standard library, not only the
# part the app happens to import (shelve, wave, filecmp, graphlib, cProfile, imaplib … were missing).
# Left out: what needs Tcl/Tk, the test suites, the installers, and site (a packaged Python has none).
STDLIB_NOT_SHIPPED = {
    'tkinter', '_tkinter', 'turtle', 'turtledemo', 'idlelib',
    'test', 'lib2to3', 'distutils', 'ensurepip', 'venv',
    'site', 'sitecustomize', 'usercustomize',
    'antigravity', 'this', '__hello__', '__phello__',
}


def standard_library_modules():
    """Every module of this Python's standard library that exists on this Mac, packages with all
    their modules (read from disk, nothing is imported)."""
    import importlib.util
    import sys

    names = []
    for name in sorted(sys.stdlib_module_names):
        if name in STDLIB_NOT_SHIPPED or name.startswith(('_test', '_xx', 'xx', '_ctypes_test')):
            continue
        try:
            found = importlib.util.find_spec(name)
        except Exception:
            found = None
        if found is None:
            continue
        names.append(name)
        for location in (found.submodule_search_locations or []):
            for root, dirs, files in os.walk(location):
                dirs[:] = sorted(d for d in dirs if d not in ('__pycache__', 'test', 'tests', 'idle_test')
                                 and os.path.isfile(os.path.join(root, d, '__init__.py')))
                prefix = '.'.join((name, *Path(root).relative_to(location).parts))
                if root != location:
                    names.append(prefix)
                names.extend(f'{prefix}.{f[:-3]}' for f in sorted(files)
                             if f.endswith('.py') and f not in ('__init__.py', '__main__.py'))
    return names


common_hiddenimports = [
    *standard_library_modules(),
    'PyQt6.QtWebEngineWidgets',
    'PyQt6.QtWebEngineCore',
    'PyQt6.QtWebChannel',        # 2026-10-28: the terminal tab talks to xterm through it
    'PyQt6.QtPdf',               # 2026-11-10: PyQt6 6.12 ships it as its own package (PyQt6-Pdf)
    'pymupdf',                   # 2026-11-10: PyMuPDF 2.x; the old name 'fitz' is no longer used
    'pdfminer.high_level',
    'PIL.Image',
    'pytesseract',
    'watchdog.observers',
    'watchdog.events',
    'anyio._backends._asyncio',
    # imported inside functions / try blocks (the static scan usually finds them; listed to be sure)
    'smooth_widgets',
    # 2026-11-28 (577): the shared modules and what they import (glass_kit: numpy for the soft shadow,
    # QtTest to reset the mouse after a system menu; app_desktop: QtNetwork for "one copy at a time",
    # UserNotifications for system notifications; markdown_preview / watermelon_notes: markdown2, bs4)
    'glass_kit', 'markdown_preview', 'watermelon_notes', 'app_desktop',
    'app_family',        # 2026-11-28 (578)
    'format_base',       # 2026-12-03 (594)
    'task_email',        # 2026-12-04 (598); it imports smtplib / ssl / email (standard library) and, inside functions, Security
    'carry_tidy',        # 2026-12-07 (620); standard library only
    'numpy', 'PyQt6.QtTest', 'PyQt6.QtNetwork', 'markdown2', 'bs4',
    'charset_normalizer',        # the editor's file-encoding detection
    'objc', 'AppKit', 'Foundation', 'CoreFoundation', 'Quartz', 'Vision', 'UserNotifications',
    'Security',                  # 2026-10-29: Open Connector's key and tokens live in the keychain
    # 2026-11-13 sync (427–462): reading other apps' windows for the circle's scan, file thumbnails
    # for its tray, and the password-locked model-profile files
    'ApplicationServices', 'QuickLookThumbnailing',
    'cryptography.exceptions', 'cryptography.hazmat.primitives.ciphers.aead',
    'cryptography.hazmat.primitives.kdf.scrypt',
    # Computer Use worker helpers (imported lazily inside the worker):
    'computer_use_display',
    'computer_use_experience',
    *collect_submodules('claude_agent_sdk'),
    'codex_cli_bin',             # 2026-11-10: finds the bundled Codex (bundled_codex_path)
    # 2026-11-11: office files in the editor (imported inside try blocks in Broccoli.py)
    'voice_input', 'local_models', 'local_speech', 'local_hub', 'local_mlx', 'office_files', 'office_editor_bridge', 'app_mcp_host', 'docx', 'pptx', 'openpyxl', 'lxml.etree',
    'openpyxl.formula.translate', 'openpyxl.styles.numbers', 'openpyxl.utils.datetime',
    *collect_submodules('mcp'),
    *browser_automation_hiddenimports,
]

common_excludes = [
    'PyQt5', 'PyQt5_sip', 'PySide2', 'PySide6',
    'torch', 'torchvision', 'torchaudio', 'torchtext', 'torchao',
    'transformers', 'sentence_transformers',
    'tensorflow', 'onnxruntime', 'easyocr', 'cv2',
    # 2026-12-06: the local models' runtime never runs inside Broccoli (BroccoliLocalModels.app has it), and the
    # runtime before it is gone (608)
    'mlx', 'mlx_lm', 'mlx_audio', 'sherpa_onnx',
]

import jieba as _jieba   # its dictionary is loaded from the package folder

resource_datas = [
    ('Broccolimen.icns', '.'),
    ('Broccolidsk.icns', '.'),
    ('Broccolimen.png', '.'),
    ('wechat50.png', '.'),
    ('wechat20.png', '.'),
    ('wechat10.png', '.'),
    ('wechat5.png', '.'),
    ('alipay50.png', '.'),
    ('alipay20.png', '.'),
    ('alipay10.png', '.'),
    ('alipay5.png', '.'),
    ('api.txt', '.'),
    ('output.txt', '.'),
    ('which.txt', '.'),
    ('command.txt', '.'),
    ('history.txt', '.'),
    ('wp.txt', '.'),
    ('api2.txt', '.'),
    ('bear.txt', '.'),
    ('third.txt', '.'),
    ('timeout.txt', '.'),
    ('showref.txt', '.'),
    ('set2.png', '.'),
    ('plus2.png', '.'),
    ('modelnow.txt', '.'),
    ('transfer2.png', '.'),
    ('UI_short.txt', '.'),
    ('showhide.txt', '.'),
    ('list.png', '.'),
    (os.path.dirname(_jieba.__file__), 'jieba'),
    # xterm (terminal tab) + mermaid.min.js (editor diagrams)
    *folder_datas('vendor'),
    # UI translations: the app loads sys._MEIPASS/i18n/broccoli_<lang>.qm when frozen
    *folder_datas('i18n', only_suffixes=('.qm',)),
    # formulas in the Agent conversation (config TeX-MML-AM_CHTML = CommonHTML output with the
    # woff web fonts): the 114 MB PNG image fonts and the 20 MB unminified copy are never loaded
    *folder_datas('MathJax-2.7.1', skip=('unpacked', 'fonts/HTML-CSS/TeX/png')),
    # what the bundled Open Connector server was taken from (version, checksum) and its licence
    ('open_connector/manifest.json', 'open_connector'),
    ('open_connector/LICENSE.txt', 'open_connector'),
    ('open_connector/NOTICE.md', 'open_connector'),
    ('open_connector/LICENSE-APACHE-2.0.txt', 'open_connector'),
    # CodexBar (usage bars): what it was taken from, its licences, and the plug-in bundle the
    # command-line build loads from beside itself
    ('codexbar/manifest.json', 'codexbar'),
    ('codexbar/LICENSE.txt', 'codexbar'),
    ('codexbar/THIRD_PARTY_NOTICES', 'codexbar'),
    ('codexbar/VERSION', 'codexbar'),
    *folder_datas('codexbar/CodexBar_CodexBarCore.bundle'),
    # agentsview (AI tasks column): what it was taken from (the settings page shows its version)
    # and its licence
    ('agentsview/manifest.json', 'agentsview'),
    ('agentsview/LICENSE.txt', 'agentsview'),
    # CLIProxyAPI (subscription sign-ins): what it was taken from (the settings page shows its
    # version) and its licence
    ('cli_proxy/manifest.json', 'cli_proxy'),
    ('cli_proxy/LICENSE.txt', 'cli_proxy'),
    # the voice detector's and the noise remover's small MLX models (voice_sound_models_dir(): <_MEIPASS>/voice_input/
    # sound_models/<model>/); BroccoliLocalModels runs them
    *folder_datas('voice_input/sound_models'),
    # the bundled Codex: its licence and notice beside it
    ('codex_cli/LICENSE.txt', 'codex_cli_bin'),
    ('codex_cli/NOTICE.txt', 'codex_cli_bin'),
    # the office-editing component, whole (the app looks in sys._MEIPASS/office_editor); the copy
    # kept for a rollback (site.previous) and an interrupted update's work folder stay behind
    *[item for item in folder_datas('office_editor')
      if not Path(item[1]).as_posix().startswith(('office_editor/site.previous', 'office_editor/update_'))],
    # python-docx / python-pptx read their blank templates from their package folders
    *collect_data_files('docx'),
    *collect_data_files('pptx'),
    *browser_automation_datas,
]

claude_cli_binaries = []
if INCLUDE_CLAUDE_CLI:
    import claude_agent_sdk as _claude_sdk
    _claude_cli = Path(_claude_sdk.__file__).parent / '_bundled' / 'claude'
    if not _claude_cli.is_file():
        raise RuntimeError(f'INCLUDE_CLAUDE_CLI is on but {_claude_cli} is missing')
    # where the SDK looks for it: <package>/_bundled/claude
    claude_cli_binaries.append((str(_claude_cli), 'claude_agent_sdk/_bundled'))

codex_cli_binaries, codex_cli_datas = [], []
if INCLUDE_CODEX_CLI:
    import codex_cli_bin as _codex_cli_bin
    _codex_dir = Path(_codex_cli_bin.__file__).parent
    _codex_files = ['bin/codex', 'bin/codex-code-mode-host', 'bin/codex-exec-server', 'codex-path/rg']
    _codex_missing = [f for f in _codex_files + ['codex-package.json'] if not (_codex_dir / f).is_file()]
    if _codex_missing:
        raise RuntimeError(f'INCLUDE_CODEX_CLI is on but {_codex_dir} lacks: ' + ', '.join(_codex_missing))
    # same layout as the package: bundled_codex_path() needs codex-package.json beside bin/
    codex_cli_binaries = [(str(_codex_dir / f), 'codex_cli_bin/' + os.path.dirname(f)) for f in _codex_files]
    codex_cli_datas = [(str(_codex_dir / 'codex-package.json'), 'codex_cli_bin')]

# the Open Connector server: an executable, next to its manifest (the app looks in
# sys._MEIPASS/open_connector); never UPX-compressed (it carries its JavaScript bundle inside)
OPEN_CONNECTOR_BINARY = 'open-connector-darwin-arm64'
open_connector_binaries = [(str(SPEC_DIR / 'open_connector' / OPEN_CONNECTOR_BINARY), 'open_connector')]
# CodexBar's command-line build (usage bars): an executable in sys._MEIPASS/codexbar; not UPX-compressed
CODEXBAR_BINARY = 'CodexBarCLI'
codexbar_binaries = [(str(SPEC_DIR / 'codexbar' / CODEXBAR_BINARY), 'codexbar')]
# agentsview (AI tasks column): an executable in sys._MEIPASS/agentsview; not UPX-compressed
AGENTSVIEW_BINARY = 'agentsview'
agentsview_binaries = [(str(SPEC_DIR / 'agentsview' / AGENTSVIEW_BINARY), 'agentsview')]
# CLIProxyAPI (2026-11-12, subscription sign-ins — Settings › Models › Subscriptions): an executable in
# sys._MEIPASS/cli_proxy (cli_proxy_binary_path); not UPX-compressed
CLI_PROXY_BINARY = 'cli-proxy-api'
cli_proxy_binaries = [(str(SPEC_DIR / 'cli_proxy' / CLI_PROXY_BINARY), 'cli_proxy')]
# Voice input (2026-11-16): the dictation helper, an executable in sys._MEIPASS/voice_input
# (voice_helper_path); it opens the microphone, so entitlements.plist carries
# com.apple.security.device.audio-input and Info.plist says why (NSMicrophoneUsageDescription)
voice_input_binaries = [(str(SPEC_DIR / 'voice_input' / 'BroccoliVoice'), 'voice_input')]
# (2026-12-06: the downloadable models' runtime is no longer sherpa-onnx inside Broccoli but MLX in
# BroccoliLocalModels.app, built below)


# Local models (2026-12-06): BroccoliLocalModels.app, built first with the MLX runtime's own Python and its own
# PyInstaller cache (PyInstaller's cache is shared by every Python 3.11 environment: a build from another
# environment must never write into the one the .venv's builds use — 2026-11-17 that broke a Broccoli build).
LOCAL_MODELS_APP_NAME = 'BroccoliLocalModels.app'


def build_local_models_app():
    import subprocess as _subprocess
    runtime_python = SPEC_DIR / 'mlx_runtime' / 'env' / 'bin' / 'python'
    if not runtime_python.is_file():
        raise SystemExit(f'{runtime_python} is missing (the MLX runtime the local models run in). Make it once, from '
                         'this folder: MLX_MACOS=14.0 mlx_runtime/build.sh && mlx_runtime/env/bin/pip install -r '
                         'mlx_runtime/requirements-build.txt — or set INCLUDE_LOCAL_MODELS = False.')
    have = _subprocess.run([str(runtime_python), '-c', 'import PyInstaller, mlx, mlx_lm, mlx_audio'],
                           capture_output=True, text=True)
    if have.returncode:
        raise SystemExit('mlx_runtime/env lacks PyInstaller or the MLX libraries: mlx_runtime/env/bin/pip install -r '
                         'mlx_runtime/requirements.txt -r mlx_runtime/requirements-build.txt\n' + have.stderr[-800:])
    base = Path(workpath) / 'local_models'
    import shutil
    shutil.rmtree(base / 'dist', ignore_errors=True)
    print('Building', LOCAL_MODELS_APP_NAME, 'with', runtime_python, '…')
    built = _subprocess.run(
        [str(runtime_python), '-m', 'PyInstaller', '--noconfirm', '--clean', '--distpath', str(base / 'dist'),
         '--workpath', str(base / 'work'), str(SPEC_DIR / 'BroccoliLocalModels.spec')],
        cwd=str(SPEC_DIR), env=dict(os.environ, PYINSTALLER_CONFIG_DIR=str(base / 'pyinstaller')),
        capture_output=True, text=True)
    (base / 'build.log').write_text(built.stdout + built.stderr, encoding='utf-8')
    worker_app = base / 'dist' / LOCAL_MODELS_APP_NAME
    if built.returncode or not (worker_app / 'Contents' / 'MacOS' / 'BroccoliLocalModels').is_file():
        raise SystemExit(f'Building {LOCAL_MODELS_APP_NAME} failed — see {base / "build.log"}\n'
                         + (built.stdout + built.stderr)[-1500:])
    print(LOCAL_MODELS_APP_NAME, 'built:', worker_app)
    return worker_app


# first (a failure stops the build before the long part): the local models' worker app.
# It is built BEFORE the QtWebEngine check below, so that check stays right before the analysis: a
# Broccoli (or a test) running from the same venv meanwhile can make the stray folder again (2026-12-06:
# the trial build stopped with "QtWebEngine was packaged in the wrong place" when the 80-second worker
# build sat between the check and the analysis while tests with web views ran from the .venv).
LOCAL_MODELS_APP = build_local_models_app() if INCLUDE_LOCAL_MODELS else None

# QtWebEngine's stray "version" in the BUILD environment (2026-11-09; the build failed with
# "QtWebEngine placeholder: … already exists"). Running Broccoli from source lets Chromium create the
# same empty QtWebEngineCore.framework/Versions/Resources inside the venv's PyQt6 (the reason is at
# the end of this spec). PyInstaller's Qt hook takes the LAST name in Versions/ as the framework's
# version — "Resources" sorts after "A" — and puts QtWebEngine's helper app and its resources (65 MB)
# under Versions/Resources instead of Versions/A, where the framework's links point: the packaged
# app's web pages would not work. An EMPTY extra folder there holds nothing (Chromium makes it again
# whenever it likes) and is removed before the analysis; anything else stops the build.
import PyQt6 as _pyqt6
_webengine_versions = Path(_pyqt6.__file__).parent / 'Qt6' / 'lib' / 'QtWebEngineCore.framework' / 'Versions'
if _webengine_versions.is_dir():
    # (the wheel ships only Versions/A; PyInstaller makes Versions/Current itself)
    for _entry in sorted(_webengine_versions.iterdir()):
        if _entry.name != 'Current' and _entry.is_dir() and not _entry.is_symlink() and not any(_entry.iterdir()):
            _entry.rmdir()
            print('Removed an empty stray QtWebEngine version folder from the build environment:', _entry)
    _versions_left = sorted(e.name for e in _webengine_versions.iterdir() if e.name != 'Current')
    if len(_versions_left) != 1:
        raise RuntimeError(f'{_webengine_versions} holds {_versions_left}, not one version: PyInstaller would '
                           'package QtWebEngine under the last one. Remove the one that is not part of PyQt6 '
                           '(PyQt6 ships "A") and build again.')

# Minimum macOS (2026-11-10): the one Qt's own libraries are built for (Qt 6.12: 14.4; 6.10 was 13),
# read from QtCore at build time, so a Mac that is too old says so instead of the app crashing at start.
import subprocess as _subprocess
_qtcore = Path(_pyqt6.__file__).parent / 'Qt6' / 'lib' / 'QtCore.framework' / 'Versions' / 'A' / 'QtCore'
_minos = re.search(r'^\s*minos\s+([0-9.]+)', _subprocess.run(['otool', '-l', str(_qtcore)], check=True,
                                                               capture_output=True, text=True).stdout, re.M)
if not _minos:
    raise RuntimeError(f'Cannot read the minimum macOS of {_qtcore}')
QT_MINIMUM_MACOS = _minos.group(1)
print('Minimum macOS (from Qt):', QT_MINIMUM_MACOS)

# The local models' worker must run wherever Broccoli runs (2026-12-06): MLX has one build per macOS (14.0, 15.0,
# 26.0, 27.0) and pip installs the one for the Mac it runs on — a runtime made on macOS 27 gives a worker that
# needs 27, and the packaged app's local models would fail on every older Mac it installs on.
if LOCAL_MODELS_APP:
    import plistlib as _plistlib
    _lm_minimum = _plistlib.loads((LOCAL_MODELS_APP / 'Contents' / 'Info.plist').read_bytes())['LSMinimumSystemVersion']
    _as_tuple = lambda text: tuple(int(part) for part in text.split('.'))
    if _as_tuple(_lm_minimum) > _as_tuple(QT_MINIMUM_MACOS):
        raise SystemExit(f'{LOCAL_MODELS_APP_NAME} needs macOS {_lm_minimum}, Broccoli runs from {QT_MINIMUM_MACOS}: '
                         'mlx_runtime/env has MLX\'s build for a newer macOS. Make it again with the build for macOS '
                         '14: rm -rf mlx_runtime/env && MLX_MACOS=14.0 mlx_runtime/build.sh && '
                         'mlx_runtime/env/bin/pip install -r mlx_runtime/requirements-build.txt')
    print(LOCAL_MODELS_APP_NAME, 'runs from macOS', _lm_minimum)

a = Analysis(
    ['Broccoli.py', 'browser_use_worker.py', 'computer_use_worker.py', 'broccoli_python.py'],
    pathex=[str(SPEC_DIR)],
    binaries=(claude_cli_binaries + codex_cli_binaries + open_connector_binaries + codexbar_binaries
              + agentsview_binaries + cli_proxy_binaries + voice_input_binaries),
    datas=resource_datas + codex_cli_datas,
    hiddenimports=common_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=common_excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

runtime_scripts = [script for script in a.scripts if script[0].startswith('pyi_rth_')]
main_scripts = runtime_scripts + [script for script in a.scripts if script[0] == 'Broccoli']
worker_scripts = runtime_scripts + [script for script in a.scripts if script[0] == 'browser_use_worker']
cua_worker_scripts = runtime_scripts + [script for script in a.scripts if script[0] == 'computer_use_worker']
python_scripts = runtime_scripts + [script for script in a.scripts if script[0] == 'broccoli_python']

if len(main_scripts) != len(runtime_scripts) + 1:
    raise RuntimeError('Broccoli entry script was not found in PyInstaller analysis output.')
if len(worker_scripts) != len(runtime_scripts) + 1:
    raise RuntimeError('Browser Use worker entry script was not found in PyInstaller analysis output.')
if len(cua_worker_scripts) != len(runtime_scripts) + 1:
    raise RuntimeError('Computer Use worker entry script was not found in PyInstaller analysis output.')
if len(python_scripts) != len(runtime_scripts) + 1:
    raise RuntimeError('BroccoliPython entry script was not found in PyInstaller analysis output.')

exe = EXE(
    pyz,
    main_scripts,
    [],
    exclude_binaries=True,
    name='Broccoli',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
worker_exe = EXE(
    pyz,
    worker_scripts,
    [],
    exclude_binaries=True,
    name='BroccoliBrowserUseWorker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
# Computer Use helper — the main app resolves it as a sibling executable named
# exactly 'BroccoliComputerUseWorker' (see computer_use_worker_command()).
cua_worker_exe = EXE(
    pyz,
    cua_worker_scripts,
    [],
    exclude_binaries=True,
    name='BroccoliComputerUseWorker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
# The app's own Python for the code runner — the main app resolves it as a sibling executable named
# exactly 'BroccoliPython' (see bundled_python_runner_path()).
python_exe = EXE(
    pyz,
    python_scripts,
    [],
    exclude_binaries=True,
    name='BroccoliPython',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    worker_exe,
    cua_worker_exe,
    python_exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[OPEN_CONNECTOR_BINARY, CODEXBAR_BINARY, AGENTSVIEW_BINARY, CLI_PROXY_BINARY,
                 'claude', 'codex', 'codex-code-mode-host', 'codex-exec-server', 'rg'],
    name='Broccoli',
)
app = BUNDLE(
    coll,
    name='Broccoli.app',
    icon='Broccolidsk.icns',
    # the in-app updater accepts only a bundle with exactly this identifier (BROCCOLI_UPDATE_BUNDLE_ID =
    # BROCCOLI_BUNDLE_ID in Broccoli.py). Reverse-DNS like Raspberry's since 2026-11-07 (was 'Broccoli'):
    # an app with the old id updates to the first build with this one by hand, once; macOS asks again
    # for its permissions (Accessibility, Screen Recording, Automation …), which belong to the bundle id.
    bundle_identifier='com.ryanthehito.broccoli',
    version=__version__,
    info_plist={
        'CFBundleShortVersionString': __version__,
        'CFBundleVersion': __version__,
        # as the installed app has it (the console workers made PyInstaller set it): Broccoli shows
        # or hides its own Dock icon at run time
        'LSBackgroundOnly': True,
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': QT_MINIMUM_MACOS,
        # Apple Notes and other apps are driven through osascript (macOS asks the user once)
        'NSAppleEventsUsageDescription': 'Broccoli reads and writes your Apple Notes and Reminders and controls other apps when you ask it to.',
        # voice input (2026-11-16): the microphone buttons of the prompt bars; recognized on this Mac
        'NSMicrophoneUsageDescription': 'Broccoli listens through the microphone when you use voice input, and turns what you say into text on this Mac.',
        # a kept recording also listens to what this Mac plays (2026-11-19: the other side of an online
        # meeting). Without this sentence macOS does not ask the user and the helper records silence.
        'NSAudioCaptureUsageDescription': 'Broccoli records the sound this Mac plays while you make a recording, so the other side of an online meeting is written down too.',
    },
)

# QtWebEngine placeholder version (2026-11-07). Without it the installed app's signature breaks the
# first time a page in Broccoli's web view asks for the camera / microphone list (claude.ai does,
# a few seconds after loading): Chromium then starts its video-capture helper, the only web helper
# that runs WITHOUT a sandbox on macOS, and while starting it creates an empty
# QtWebEngineCore.framework/Versions/Resources (Chromium's guess of the locales folder, made before
# Qt tells it the real one; sandboxed helpers try too but may not write). Everything in Versions/
# counts as a framework version and an empty folder is never a valid one, so the app then fails
# `codesign --verify` with "embedded framework contains modified or invalid version".
# Fix: ship that folder as a tiny but complete version: a do-nothing library + the framework's own
# Info.plist. Chromium finds it already there and writes nothing; signed with the same Developer ID
# it is a valid version. Nothing ever loads it. Sign it first (notes at the top of this spec).
# Pre-creating an EMPTY folder or a symlink does not work (tested: invalid version / unsealed).
QTWEBENGINE_PLACEHOLDER_SOURCE = 'void broccoli_qtwebengine_placeholder_version(void) {}\n'


def add_qtwebengine_placeholder_version(bundle_path):
    import shutil
    import subprocess
    import tempfile

    framework = os.path.join(bundle_path, 'Contents', 'Frameworks', 'PyQt6', 'Qt6', 'lib',
                             'QtWebEngineCore.framework')
    real_binary = os.path.join(framework, 'Versions', 'A', 'QtWebEngineCore')
    real_info = os.path.join(framework, 'Versions', 'A', 'Resources', 'Info.plist')
    placeholder = os.path.join(framework, 'Versions', 'Resources')
    for needed in (real_binary, real_info):
        if not os.path.isfile(needed):
            raise RuntimeError(f'QtWebEngine placeholder: {needed} is missing')
    # QtWebEngine itself must sit in Versions/A (where the framework's links point), not elsewhere
    for needed in (os.path.join(framework, 'Versions', 'A', 'Helpers', 'QtWebEngineProcess.app'),
                   os.path.join(framework, 'Versions', 'A', 'Resources', 'qtwebengine_resources.pak')):
        if not os.path.exists(needed):
            raise RuntimeError(
                f'QtWebEngine was packaged in the wrong place: {needed} is missing'
                + (f' (it went to {placeholder}: an extra folder in the build environment\'s '
                   'QtWebEngineCore.framework/Versions — see the check before Analysis)'
                   if os.path.isdir(placeholder) else '') + '. Build again.')
    if os.path.lexists(placeholder):
        raise RuntimeError(f'QtWebEngine placeholder: {placeholder} already exists')

    # the same architectures and minimum macOS as the real library
    archs = subprocess.run(['lipo', '-archs', real_binary], check=True, capture_output=True,
                           text=True).stdout.split()
    minos = re.search(r'^\s*minos\s+([0-9.]+)',
                      subprocess.run(['otool', '-l', real_binary], check=True, capture_output=True,
                                     text=True).stdout, re.M)
    if not archs or not minos:
        raise RuntimeError('QtWebEngine placeholder: cannot read the architecture / minimum macOS of '
                           + real_binary)

    os.makedirs(os.path.join(placeholder, 'Resources'))
    with tempfile.TemporaryDirectory() as tmp:
        source = os.path.join(tmp, 'placeholder.c')
        with open(source, 'w', encoding='utf-8') as fh:
            fh.write(QTWEBENGINE_PLACEHOLDER_SOURCE)
        command = ['xcrun', 'clang', '-dynamiclib']
        for arch in archs:
            command += ['-arch', arch]
        command += [f'-mmacosx-version-min={minos.group(1)}',
                    '-install_name', '@rpath/QtWebEngineCore.framework/Versions/Resources/QtWebEngineCore',
                    '-o', os.path.join(placeholder, 'QtWebEngineCore'), source]
        result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        shutil.rmtree(placeholder, ignore_errors=True)
        raise RuntimeError('QtWebEngine placeholder: clang failed (it needs the Xcode Command Line '
                           'Tools: xcode-select --install)\n' + result.stderr)
    shutil.copy2(real_info, os.path.join(placeholder, 'Resources', 'Info.plist'))
    print('QtWebEngine placeholder version added:', placeholder)
    print('  sign it with your Developer ID BEFORE signing the app (notes at the top of Broccoli.spec)')


add_qtwebengine_placeholder_version(app.name)


def add_local_models_app(bundle_path, worker_app):
    """BroccoliLocalModels.app into Contents/Helpers, as it is (ditto keeps its links and its layout)."""
    helpers = os.path.join(bundle_path, 'Contents', 'Helpers')
    target = os.path.join(helpers, LOCAL_MODELS_APP_NAME)
    os.makedirs(helpers, exist_ok=True)
    if os.path.lexists(target):
        raise RuntimeError(f'{target} already exists')
    _subprocess.run(['ditto', str(worker_app), target], check=True)
    executable = os.path.join(target, 'Contents', 'MacOS', 'BroccoliLocalModels')
    if not os.access(executable, os.X_OK):
        raise RuntimeError(f'{executable} is missing after copying {worker_app}')
    print('Local models worker added:', target)
    print('  sign it like the other nested apps, before the app (notes at the top of Broccoli.spec)')


if LOCAL_MODELS_APP is not None:
    add_local_models_app(app.name, LOCAL_MODELS_APP)
