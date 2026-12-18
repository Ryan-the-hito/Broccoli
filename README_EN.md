# 🥦Broccoli: A Floating Helper on Mac Desktop

<p align="center"><a href="README.md">简体中文</a> · <b>English</b> · <a href="README_JA.md">日本語</a></p>

<p align="center">
  <img src="img/readme/main_en.png" width="300" />
  <img src="img/readme/plan_en.png" width="300" />
</p>

**Broccoli is an AI workstation that floats on your Mac desktop.** One small window holds your API models, the web versions of ChatGPT, Claude and Gemini, Claude Code / Codex, and a terminal. It still chats, translates, polishes and summarizes like it always did. It can now also make a plan and carry it out: run commands, drive a browser, use your computer and edit files. When several tasks run at once, a coordinator decides who goes first, so no task overwrites another's changes. Every conversation and setting stays on your own Mac.

Latest version: **v2.0.25** · Interface: 13 languages (English, 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Español, Français, Italiano, Português (Brasil), Türkçe, Русский, ไทย), or the system's

<details>
<summary>The old introduction (v1, out of date)</summary>

![Theme](https://i.imgur.com/fJ2NrUt.png)

~~Broccoli is a simple floating helper of GPT. Private APIs needed.~~

~~Broccoli is a desktop GPT assistant for Q&A, commands, translation, polishing and summarizing. It stores your prompts and fills them in quickly, reads long texts of any length, and exports conversations as Markdown…~~

</details>

## Why Broccoli

I built the first Broccoli in three days in February 2023. Version 2.0.8 (2026) rewrote it from scratch, and every release since has moved it towards one goal: an AI workstation on your desktop. Today it tries to solve three problems:

1. **There are more and more AIs, and they are scattered everywhere**

   ChatGPT, Claude and Gemini on the web, each provider's API, Claude Code and Codex on the command line, plus your own terminal: each lives in its own window, and you keep copying questions and answers between them. Broccoli puts them in one floating window. The **Agent** tab uses your own API models. The **Web** tab opens the web AIs directly and keeps you signed in. The **Terminal** tab runs Claude Code, Codex and Antigravity. Type `@` in the prompt to send the same question to any web AI and bring its answer back.

2. **AIs talk but don't act, and when they act they get in each other's way**

   Broccoli's agent first makes a plan, then works through it step by step: terminal commands, a browser, your computer, reading web pages, searching, making images and speech. You can watch every step, stop it and change it. When several tasks run at once, a coordinator keeps order. Before a task starts, it reserves the files it will change. If two tasks need the same file, one waits, and the coordinator decides who goes first. Every file write goes through Broccoli's write gate: the original is kept first, and each change can be undone on its own. Claude Code and Codex no longer write files themselves either: Broccoli reviews their changes and writes them.

3. **Your data is locked inside someone else's app**

   This is the same as on day one. Conversations, prompts, the language list and memory are plain files on your Mac (JSON, txt, Markdown): you can read, edit and export them at any time. One long-term memory can be synced to several AIs, and through iCloud your other Macs and your iPhone can continue the same conversations.

<details>
<summary>The old "Why Broccoli" (v1, out of date)</summary>

~~I built Broccoli in three days in February 2023. It began as a desktop assistant riding the trend; chat alone soon felt like too little, so I added other modes until it covered most of what "desktop assistant" apps do.~~

~~Desktop GPT apps today have these problems:~~

1. ~~**The same features, the same competitors**~~

   ~~There are a great many AI wrapper apps on the market, and people who haven't used Broccoli may take it for one. To be precise, it may once have been one, though not a browser wrapper: it was built by adapting the sample code in the official documentation. But as such apps multiply, talking to an AI is no longer the hard part; the hard part is taking the technology out of the website and fitting it to real situations and needs. So Broccoli kept adding new things. It may move a little slowly, but it starts from tools and real needs. From the start it had two unique features. First, Broccoli had a Command mode very early: from your request, an AI writes an AppleScript that you can run inside the app (system permissions required), so writing and sending an email, or searching for something in Safari, is easy. Second, long-text reading. Most document-reading services are online subscriptions that need an account and come with daily question quotas and limits on upload size and page count. Broccoli moved this to the desktop with no limits at all: all embeddings happen between your Mac and OpenAI, and questions go only to OpenAI's servers, through no third-party service (unless you use a third-party API). As long as embedding works, you can ask about a text of any length.~~

2. ~~**Similar UIs, conflicting features**~~

   ~~About a month after I wrote Broccoli, besides keeping up with daily updates, I kept seeing fresh wrappers from all sorts of developers. The most obvious sameness was in UI design. First, fonts: many apps use a web-page style. Broccoli wanted to connect with local text apps, so it chose Times New Roman, closer to a text reader, and shows conversations cleanly in Markdown, which also makes them easy to export and continue elsewhere. Second, the floating window: many desktop AI assistants use a Spotlight-like design that you summon for a quick chat. But with so many similar apps, there are only so many shortcuts to summon them, so this form may not really help people use the features and may just add redundant ones. If another app already does this, rather than reinvent the wheel, I'd like Broccoli to work well alongside it. So Broccoli can float as a small ball in the bottom-right corner of the desktop: click to expand it, and click the blue bar at the top to minimize it again. Also, a Spotlight-like window makes the floating panel an accessory of the app's main window, a fully featured add-on, which feels disjointed. If records can't be linked and synced, a careless click can make the panel vanish, and the lost information is unsettling. Making Broccoli's main window itself the floating window avoids this.~~

3. ~~**Product walls, no way to move your data**~~

   ~~Among the many similar apps, conversation history is often hard to export, especially in apps that keep a browser style; few offered the option (at least early on; later almost all did). Another striking thing: long-text reading mostly depends on online services, yet the embedding files for those texts can't be exported. If you delete the stored history, you have to do it all again, wasting computing power and money. The reason is that these apps generally don't intend to offer open text data. A similar pain point: people often want to save prompts, but prompts used inside a particular desktop app can only be reached through that app and can't be viewed on their own. So Broccoli tries to offer a plain txt file where you can read and edit your saved prompts.~~

</details>

## Highlights

### One floating window, four tabs

- **Agent**: chat, plan and run tasks with your own models (API).
- **Web**: use claude.ai, chatgpt.com, gemini.google.com and other web AIs directly; you stay signed in. Broccoli's own prompt bar sits on top of the page, so Translate, Polish and the other modes work on web pages too.
- **Localhost**: preview the dev servers you run on your Mac.
- **Terminal**: a built-in terminal that runs Claude Code, Codex and Antigravity, with levels (Strict / Balanced / Auto) that decide what they must ask you about first.

### Agent: plan first, then act

- A request is split into steps. The plan panel shows how far each step has got and which model runs it. You can Hold, Run now, Skip or Retry any step, and add Compare or Verify branches so another model does it again.
- **Step cards**: in the conversation each step is a small glass card that says which step it is, which tool is used, what for, and what came of it. A finished step folds into one line, "✓ step name · time"; click it for the full text. Change the card height in Settings › General › Window & startup › Process box height.
- Capabilities (type `/` to pick one): `/task reasoning` `/web search` `/read web page` `/browser use` `/computer use` `/terminal command` `/image generation` `/video generation` `/text to speech` `/speech to text` `/video to text`.
- **Send while it answers**: type in the prompt and press 🔺 Send at any time. The model decides whether your words go to the work going on now or are asked after this answer (after, when it is not sure). They are listed under the answer with what will happen to them; one click changes it, and a waiting question can be deleted. Browser, computer-use and terminal steps that are already running read what you add. With the prompt empty the button is ⛔️ Stop; what was not used yet goes back into the prompt.
- **Earlier answers keep their layout**: while an answer is written, the typeset conversation stays above and the new question continues right below it, in one scroll; when it is done it is typeset in place.
- Every command or change is reviewed by a model before it asks you. Approval has three levels, side by side in one table in Settings: **Ask me**; **Auto** (what the review finds fine is backed up and then done, while admin rights, erasing disks, changing system files and sending things out still ask you first); **All auto** (nothing is asked; what can be copied is copied first, and everything is logged).
- **Run to the end** (formerly Autonomous mode) keeps going until what you asked for can be handed over, with no cap on rounds or steps; when the same thing is tried again with no progress, it changes course or stops and says what is still missing. Choose the Longest run in Settings › General › Run to the end (2 hours at first; reaching it pauses the run). The same page shows how it differs from a normal conversation with an example.
- After an answer, Broccoli guesses your next question and shows it in grey in the prompt; press Return to fill it in (not shown while you are in a branch).
- When a step cannot see a picture itself, or wants another model's opinion, it asks inside the task and carries on. It does not open a conversation of its own; it opens one only when you ask for a new conversation.
- Computer Use moves its own cursor and leaves your real mouse alone unless there is no other way.
- When what you asked for is not made yet (a Word file asked for, no .docx so far), it goes on by itself instead of waiting for you to say "go on"; skill, reasoning and terminal steps use the same tools, review and approval as the final answer.
- What a step found over several searches, or parallel steps found side by side, is merged into shared result sheets: differing values are kept and marked, and a step is sent to look up what is still missing.
- Files the AI makes go into the conversation's own work folder (the group's folder when the group has one, wherever you say when you say so), never a place it picks such as the Desktop.
- **Roles**: tick a few roles on the By role page of the "🧠 Models" panel (built in: Content editor, Designer, Reviewer, Researcher, Product manager — rewrite them or add your own) and they take on the conversation's questions together in place of the planner: they send out searches while they talk, vote where they disagree, and one main model writes the answer. The plan panel's Discussion page shows what they said and decided. The Discussion page reads like a chat, one color per role, and shows who answers whom. Groups can have roles too; tick none and nothing changes.
- **Roles for every conversation**: rest the pointer on the faint circle at the left of the Agent page and it splits into a column of role circles: click one to turn the role on or off, right-click it for its settings. Roles that are on are used in every conversation that chose no roles of its own (not in scheduled tasks or requests from other apps).
- **One thinking effort**: the top row of the By capability page sets one effort (Low / Medium / High) for the whole conversation (or group); the plan panel shows which one was really sent.
- **Model bar**: a row of small capsules below the window with the models this work may use. The lit one is in use now; what it is doing stands on the left, the thinking effort on the right, and when a model is used up you see the light slide to the next. Click it to open the 🧠 Models panel. To hide it, untick "Show the model bar below the window" in Settings › General › Usage.
- **Nothing found is lost**: a tool's result is saved the moment it arrives; a step that fails or a model that drops out goes on with what was already found; an unreadable check does not count as passed, and "not found" values are looked up again.
- **Out of quota, on to the next model**: a model whose quota is used up goes to the end of the line for the rest of the task and the next one takes over, as many times as needed.

### Many tasks at once, without overwriting each other

- A coordinator sits above all conversations. Before a plan runs, the files it will change are reserved. If a file it needs is being changed by another task, it waits, and the plan panel shows ⏸ and whom it is waiting for.
- When two tasks collide, the planner model decides: wait, run alongside, hand the request over, drop a duplicate, or re-plan.
- Tasks share one pool of information: every conversation can see what the others are doing, have changed and have found, and can ask another task a question through the coordinator.
- **Conversations wait for each other's results**: when a task needs what another conversation is making (a food summary that needs today's meals recorded first), it waits, takes the result and then starts. What one task writes into an app such as Tomato is passed on to the others at once. Choose the longest wait on the first page of Settings › General, "Wait for another conversation" (15 minutes by default).
- The plan panel has two columns: plans on the left and an overview on the right, with the files in use, recent changes and the coordinator's log. Right-click a change to undo just that change.

### Web AIs and command-line AIs plug in too

- Type `@` and a site name (for example `@chatgpt-com` or `@claude-ai`) and the question goes to that web AI; the answer comes back into Broccoli. ChatGPT, Claude, Gemini, Perplexity, Grok and Copilot are supported, and any page in the Localhost tab can be a target too.
- No API key? Each role in Model roles can be handed to a web AI instead.
- Claude Code and Codex run in the Terminal tab. The files they want to change go to Broccoli first, which reviews and writes them, and then they run their tests.

### What Broccoli supports: web AIs and command-line tools

Broccoli does not work with everything. The sites and programs below are specially supported; others can still be opened and used, but only through generic rules, so sending or reading back may fail or be incomplete.

**Web AIs** (the Web tab, `@` in the prompt box, giving a model role to a web AI)

| Site | Address | Sends questions | Reads the conversation back | Reopens an `@` target that was closed |
|---|---|---|---|---|
| ChatGPT | chatgpt.com | ✓ | ✓ | ✓ |
| Claude | claude.ai | ✓ | ✓ | ✓ |
| Gemini | gemini.google.com | ✓ | ✓ | ✓ |
| Copilot | copilot.microsoft.com (incl. the Microsoft 365 Copilot page) | ✓ | ✓ | ✓ |
| Grok | grok.com | ✓ | ✓ | ✓ |
| Perplexity | perplexity.ai | ✓ | ✓ | ✓ |
| DeepSeek | chat.deepseek.com | ✓ | ✓ | — |
| Kimi | kimi.com | ✓ | ✓ | — |
| Z.ai | chat.z.ai | ✓ | ✓ | — |
| Doubao | doubao.com | ✓ | ✓ | — |
| Yuanbao | yuanbao.tencent.com | ✓ | ✓ | — |
| Lumo | lumo.proton.me | ✓ | ✓ | — |
| Qwen | chat.qwen.ai | Recognised, not specially tested | Generic rules | — |

- "—": an open tab of that site can be an `@` target; once it is closed, Broccoli does not reopen it by itself.
- Other sites: the Web tab opens any site, and modes such as translate and polish work as usual; sending and reading back use generic rules and are not guaranteed.
- Pages in the Localhost tab can be `@` targets too.
- Tested in November 2026. If a site is redesigned, its special rules may stop matching; Broccoli then falls back to the generic rules.

**Command line (the Terminal tab)**

| Program | How far it is supported |
|---|---|
| Claude Code | Terminal tab, "＋ › New Claude Code". Files it wants to change go through Broccoli's review before they are written; you are told when it waits for your approval and when it is done; it can be an `@` target, and its answers are read from its own records. The packaged app includes Claude Code. |
| Codex | Terminal tab, "＋ › New Codex"; otherwise as above. The packaged app includes Codex. |
| Antigravity (`agy`) | Terminal tab only: start one, see its past conversations, go on with one, delete one. It cannot be an `@` target, a model profile or a role. Broccoli does not include it: install `agy` and sign in yourself. It manages its own file changes and approvals; they do not go through Broccoli's review. |
| Other command-line programs (Gemini CLI, OpenCode, …) | Run as usual in a plain terminal, but without special support: no review by Broccoli, no approval alerts; they can be `@` targets, but answers can only be read from the screen output. |
| Plain terminal | Runs any command. For commands sent by Broccoli's agent, the Strict / Balanced / Auto levels decide which ones ask you first. |

- **AI task dots**: Claude Code and Codex sessions show whether they are waiting for your approval; sessions of the other command-line AIs the built-in agentsview recognises (Gemini CLI, OpenClaw, Cursor, Copilot CLI, …) are shown too, only as running or finished.

### The classic modes are all still here

The sliders button in the Agent tab's bottom bar (it opens the mode and language drop-downs) and the prompt bar on web pages both offer the eight modes: Chat and ask, Command (AppleScript), Translate, Polish, Summarize, Grammatically analyze, Explain code, Customize.

- Press Send with an empty prompt and Broccoli reads what is on the clipboard.
- In Translate, Polish, Summarize, Grammatically analyze and Explain code, the answer is copied to the clipboard automatically.
- Command mode writes an AppleScript; it runs only when you click **Run command**, after you have read (and maybe edited) it.
- Customize uses the prompts you saved (Settings › Prompts › Saved prompts).
- With the PopClip extension you can translate or ask about any text you select.

### Memory

- **Permanent memory**: type `/remember` to have Broccoli remember something, `/forget` to have it forget.
- **A small Wiki**: every night, the names, people and ideas from your conversations are gathered into a small Wiki (Settings › Memory).
- **Online memory sync**: read one long-term memory in and write it out to several AIs.
- **Retrieval**: old conversations and attachments can be searched; tick **Embed** on an attachment card to use embeddings.
- **Plans follow your memory**: the agent reads your saved memory while it plans the steps too — with "always use rednote for 小红书" in it, the browser step it writes does so.
- **Tidied, not only added to**: after every run a scheduled task's own lists and notes for the next run are tidied ("What's needed" by default, or "By days"); the permanent memory and the small Wiki once a week. Only what is certainly of no use goes, and a full copy is kept first. Settings › Memory › Permanent memory sets how many days stay word for word and how a task's files are tidied.

### Your models, your way

- A **profile** is a name + an endpoint + an API key + a model. You can have many; any service with an OpenAI-compatible API works.
- **Settings › Models › Model roles** decides who handles default chat, planning, the sub agent, embeddings and each tool (web search, speech, images, video, terminal commands, Browser Use, Computer Use).
- **Settings › Models › Side-job models** picks a model for each thing Broccoli does on the side: voice tidy-up, screen vision, names and next question, translation, memory and summaries, reports and formats, editor and screenshots, external answers (tidying up what @ brings back from a web page), Computer Use rules, and the review model that checks every command. A row left alone follows Default chat's model.
- You can also set models for one conversation or one group: click the model bar below the window, or 🧠 Models in the history right-click menu or the group settings. A scheduled task gets a group of the same name in History as soon as it is created, so you can pick its models in the group settings before its first run.
- The 🧠 Models panel also has a **By step** page: the steps a conversation usually takes, learned from its answers, each with its own model and effort (two Browser Use steps can run on different models), plus steps you add yourself, such as a review at the end. The group settings' Models page has the same, for the whole group. A change on the By capability, By step or By role page of this panel takes effect at once, in the answer being worked on too.
- **Models on this Mac**: "Search models…" in Settings › Models › Local models searches Hugging Face for MLX chat and speech-to-text models and downloads the one you pick; once downloaded it is run once and, if it runs, becomes a profile by itself. The models run in a process of their own (Apple silicon), never hold up the window, and end after ten idle minutes to give the memory back.
- **Profiles page**: the first page of Settings › General lists every profile in one table, edited right below it and saved at once. Use makes a profile the one in use (marked ✓); each row can be tested to see whether it still answers (Test / Test all), with the results kept per Mac; sharing and importing profiles is here too.
- **These abilities while writing an answer**: speech to text, video to text, text to speech, image generation, video generation and web search can be used directly by the model writing the answer and by every step (same model settings as the steps); a model for this Mac that isn't downloaded yet is downloaded into Broccoli's own model folder first, never outside the app.

### The circle (the collapsed button)

<p align="center"><img src="img/readme/grid_en.png" width="260" /></p>

Click the blue bar at the top and the main window folds into a small glass circle. The circle is its own small window. It starts in the bottom-right corner of the screen, and never takes the front. With "🪟 Show on all Spaces" on in the menu bar, it shows on every desktop and over full-screen apps. It can also stay on screen while the main window is open (you can turn that off in Settings › General › Window & startup).

The same circle does different things for a left click, a right click, a long press and a drag:

| What you do | What happens |
|---|---|
| **Left click** | The main window comes out if it is folded into the circle, folds in if it is open, and slides out if it is hidden at the screen edge. While the circle glows green, it opens the conversation that finished most recently. |
| **Left double-click** | Reopens the last answer you asked for from the circle. If the answer card is open, a double-click puts it away. |
| **Left long press (half a second)** | Voice input for other apps: the circle turns into a red recording ball; let go to finish, and the text is typed into the box you were in when you started. |
| **Left press and drag** | Moves the circle. It remembers where you leave it, also after a restart. |
| **Rest the pointer on it for 0.6 s** | Opens the grid. |
| **Right click** | An input box drips out below the circle, so you can ask Broccoli right there. Right-click again to close it. |
| **Right press and drag** | Scan: the circle becomes a black hole that follows the pointer, and the windows and files you pass over are pulled into the tray. Let go and the input box drips out. |
| **Drag files onto the circle** | They go into the tray, stuck in above the circle like bookmarks. |

A single click waits for the double-click interval before it acts, because Broccoli has to tell the two apart. If that feels slow, turn the double-click off in Settings › General › Window & startup and a click acts at once. "Move Back to Default Position" is on the same page.

**Right click: asking and answering**

- In the input box, Return sends, Shift + Return starts a new line, and Esc closes it (what you typed is kept). The box does not bring Broccoli to the front; the app you are using stays in front.
- Each question is a new Agent conversation that runs in the background and also appears in the history list. The answer drips out above the circle as a glass card.
- The card has four buttons at the top right: copy, follow up (continues the same conversation), open in the main window, and close. Closing the card does not stop an answer that is still being written.
- You can select text in the card and drag it into another app. Right-click the card to copy, append the selection to the input box, or open a link in the default browser.
- When something needs your approval, the dialog appears beside the card.

**The tray: drag things onto the circle**

- It takes files, folders, links, pictures and pieces of text. The tray only remembers where things are; it does not move your files. It is still there after a restart.
- Rest the pointer on the bookmarks and they spread into a row. Click = Quick Look (a link opens in the browser), double-click = open with the default app, press and drag = drag into another app, right-click = Show in Finder, Copy Path, Remove.
- ⌘-click adds to the selection and ⇧-click selects a range, so you can drag several out at once.
- While the tray holds something, a question sent from the circle takes it along by default. A paperclip with a number sits at the left of the input box; click the paperclip to leave the things behind this time.

**Right drag: scan**

- Each window you pass over is captured as a screenshot and put in the tray (up to 6 per scan), together with as much as can be read of its title, file path or address, and the text inside it. Files you pass over in Finder windows and on the desktop are collected too.
- Let go of the right button and the circle returns to its place and drips the input box; your question is sent with what was scanned, and scanned items leave the tray once sent. Press Esc to cancel the scan.
- Screenshots need the Screen Recording permission; without it only the app's icon is collected.

**Long press: voice input**

- A card comes out above the circle and shows what is heard, live, and the name of the app the text will go to. The text is delivered only as typing: what was already in the box stays, and Return is never pressed for you.
- If the text cannot be delivered, Broccoli says so and copies it to the clipboard.
- If you would rather not hold the button, change "Long press on the circle" in Settings › General › Voice input to "Let go and keep speaking, click to end".

**The grid**

- The middle cell is Broccoli itself: click it to bring out or fold the main window; right-clicking it drips the input box, the same as right-clicking the circle.
- The 8 cells around it hold shortcuts from the Mac's Shortcuts app, or Broccoli's own quick commands (a fixed question, an AppleScript or a shell script, managed in Settings › General › Quick commands). A click runs one in the background.
- There are five layers: scroll or swipe sideways on the grid to change layer, or click the dots at the bottom. Each layer can have its own keyboard shortcut.
- Rest on an empty cell and a "+" appears; click it to add. Press and drag a cell to reorder; right-click a cell to replace or remove it.

**The green glow**

- While the main window is folded away, the circle pulses green when a conversation has finished and you have not looked at it yet. Left-click the circle to open that conversation. If the unread one is a question you asked from the circle, a right click drips its answer card out again.

### Voice input

- The Agent, Web and Localhost prompt bars and the circle's input box each have a microphone on the right: click to start listening, click again to stop. Recognition runs on this Mac, and by default nothing is sent when you finish.
- **Send when you finish speaking**: switch on "Send as soon as I finish speaking" in Settings › General › Voice input, and the click that ends the listening also sends. Nothing is sent when nothing was heard, something went wrong, you changed the text while speaking, or you have moved to another conversation. With it off, pressing Send while you speak still waits for the last words first. Dictating into other apps from the circle and long recordings never send by themselves.
- Long-press the microphone on the Agent tab for a long recording. The recording is saved on your Mac and also captures what the Mac is playing (the other side of an online meeting, for example); the text is labelled "Me" and "Them". An audio file dragged into the main window can be turned into text too.
- Long-press the circle with the left button to dictate into other apps (see the section above).
- A model can tidy up what was heard (Default chat's model unless you pick another under Side-job models › Voice), with tidy-up prompts you write yourself. Dictation learns from your corrections: a word you fixed is fixed automatically next time.
- Besides Apple's built-in recognizer, you can download the Qwen3, SenseVoice and Whisper speech models (as MLX models) or find others on Hugging Face. The speech and chat models on this Mac are listed in Settings › Models › Local models.
- While you dictate with a long press on the circle, the card has three small choosers at the bottom: how the text is tidied, the language you speak, and which speech model listens. A change is used at once: what you have already said is heard again with the new language or model and the words on the card are replaced, so you never have to say it again; changing the tidy-up while the words are being tidied starts the tidy-up again with the new one. The row ends with a "Cancel" button: one click stops the recording at once and drops all of it — nothing typed into the app in front, copied or kept; it works while the words are being tidied too.
- The dictated words on the card can be edited right there: click into them and type (the fainter words still being spoken can be changed once they are final), then ✓ or ⌘↩ to finish, Esc to take it back. Clicked into before the words went in, they wait for ✓ and then go in as edited; edited after they went in, the copy on the clipboard and the dictation history follow, and the app they went into keeps what it got. Every finished edit teaches Broccoli its small corrections ("Learned corrections"), so the same mistake is fixed by itself next time. An AI answer on the card still cannot be edited.
- With a downloaded model (Qwen3, SenseVoice, Whisper), the sound is treated before it is recognized. Settings › General › Voice input has three switches: find the speech with a voice detector (on by default), make quiet sound louder (on by default), and remove noise such as typing (off by default). Quiet or far-away speech is still heard, and typing alone no longer turns into words. Apple Speech listens by itself and is not affected by these switches.
- **Translated once it is written down**: turn on the round button at the top right of the circle's dictation card, and dictation and long recordings are translated once after they are written down (by the same model as the tidy-up). The circle's translation appears in a card of the same size above the dictation card, with the language picked at its bottom (by default it follows Settings › Languages); a long recording's translation goes into the same conversation. The app in front still gets the original. Settings › General › Voice input has the same switch.

### And more

- **Conversation groups**: group conversations, bind a folder and watch files. When a watched file changes, the change is split into tasks, each one a conversation in the group.
- **Open Connector**: connect other apps in Settings › Connected apps. Keys stay in the keychain, and you approve each action.
- **Usage bars**: coloured bars above the blue bar show how much of each AI plan you have used (CodexBar built in). Up to 5 side by side (3 by default), set in Settings › General › Usage › Number of bars; with fewer bars, each one grows to fill the row.
- **AI task dots**: small dots beside the pointer show the AI tasks running on this Mac (Claude Code, Codex and others — see "What Broccoli supports" above); hover to open them as a column of capsules.
- **Questions from iPhone**: run the "Broccoli" shortcut on your iPhone, choose a Mac and a conversation, type your question, and the answer is written into Notes (see item 7 under How to use). A question can carry photos and files, files in the answer are sent back to the iPhone, and you can read this Mac's conversation history on your phone. Send another while the Mac is still answering that conversation and it waits in the conversation's Queued prompts (marked as from iPhone), then runs when the answer is done; delete it there and it never runs, and the iPhone is told it was cancelled.
- **Browser scripts**: two userscripts. Broccoli Bridge puts a 🥦 button in the corner of any web page that sends the selected text, the address and your question to Broccoli; Broccoli WebFetch collects the text of web pages and hands it to Broccoli as attachments (see item 8 under How to use).
- **One Mac, several people**: everyone gets their own settings and conversations; switch users in Settings, or share this Mac with someone through an iCloud folder.
- **Question branch tree**: any question can branch off, and the whole tree is drawn as a graph. Click a question to choose whether it is sent along with your next one; right-click › Branch from here puts your next question under it and sends only the questions on that line. While you are in a branch the prompt says "Branch: …"; click Question History at the top to go back to the default, with the ticks you had before.
- **Editor and reader**: AI changes are checked against the original and stop on a conflict; saving keeps the file's own encoding and line endings.
- **One Chrome for Browser Use**: all browser steps share one dedicated Chrome, so you sign in once and every task can use it; steps that run at the same time each get their own window. With "🌐 Browser Use in background" turned on in the menu bar, that Chrome is parked in a corner of the screen and only comes out when it needs you. While writing an answer, the agent can also read pages, click and fill in forms in this Chrome directly; it asks you before ordering, paying or submitting, and passwords are yours to type.
- **Activity panel and reports**: the Agent start page has an activity panel that can write daily, weekly and monthly reports.
- **Merging conversations**: select several conversations in the history list and merge them into one new conversation. Conversations in the same group know about each other.
- **Office files**: the editor opens and edits Word, Excel and PowerPoint files; AI changes are written to the file only after you approve them.
- **Subscription sign-in**: in Settings › Models › Subscriptions, sign in to an AI subscription you already have in the browser and add its models as profiles in one click (CLIProxyAPI built in, used on this Mac only).
- **Broccoli's own tools**: 92 tools for conversations, questions, memory, skills, scheduled tasks (and mailing a result again), deliverables, reports, start on login, the models on this Mac (list, search, download, delete), testing whether profiles still answer, roles, thinking effort, the interface language, the small Wiki, saved lists such as quick commands, the models a group uses, more than a hundred settings (approvals, keys and the like stay yours alone) and more. Broccoli's own agent uses them; other AI apps (Claude Code, Codex and others) connect with "Copy setup" in Settings › External context & MCP. The tools of Tomato, Raspberry, Watermelon and Strawberry on the same Mac are attached by themselves, and every step of a skill can use them; content in those apps is changed only through their tools, never by editing their files. When an answer used MCP services, their names are written after the model.
- **Writes its own skills, asks you midway**: ask Broccoli to save a way of working as a skill, or use the built-in `//skill-creator`; a skill or a step can ask you in the middle, you can answer from another Mac or the iPhone, and with no answer in time it goes on with the recommended one.
- **Memory sync**: memory is synced by itself between your own Macs.
- **Web AIs, more reliable**: when no send button is recognised, the general rule is tried and then the keyboard sends; conversations on Claude, ChatGPT, Gemini, Grok, Copilot, Perplexity, Lumo, Kimi, DeepSeek, z.ai, Doubao and Yuanbao can all be read off the page.
- **The reader follows the conversation**: open the editor and the reader from the 🥦 menu; the reader remembers files and pages per conversation and sends the text of the current page with your question.
- **One rendering for all five apps**: Markdown looks the same as in Watermelon, Tomato and Strawberry (footnotes, strikethrough, task lists, ==highlight==, web addresses as links); saving into Notes no longer changes the look.
- **Behaves like a proper Mac app**: with "🛠️ Start on login" in the menu bar, a start at login stays in the menu bar with no window; only one copy runs, and opening it again brings the window up; a click on the Dock icon brings the window back; with "🪟 Show on all Spaces" on in the menu bar, the main window, the column of conversation tags to its left and the circle are on every desktop and over other apps in full screen; the error log is `~/Library/Application Support/com.ryanthehito.broccoli/broccoli_errors.log`.
- **Scheduled-task results by email**: turned on in Settings › General › Completion alerts, the full answer of a scheduled task, of a one-sentence timed item or of Broccoli's own daily / weekly / monthly report is sent to your mailbox with the files the run made; Broccoli sends it itself (the sender's password is kept in the keychain), with several addresses to send to and several accounts to send from. Nobody is mailed by default: a task goes only to the addresses you tick for it in Settings. A run that failed or stopped to ask you something gets a short message too.
- **A fixed format for tasks and reports**: a task's first result is its base, given to the model every time and compared afterwards; a result that differs is sent back to be rewritten, and the base changes only when you say so. A copied task shares one base with the original: change one and the other follows.
- **Any picture format**: HEIC, TIFF, BMP, cameras' raw pictures and the like are turned into JPEG or PNG before they go to a model; the file you attached is kept in the conversation as it is.
- **Short names for new conversations**: a new conversation is named with your own words only; when the topic changes it reads "first · latest", and hovering shows your words (Settings › History & iCloud turns it off). Conversations from scheduled tasks and other apps keep their own names.
- **@ Claude Code / Codex go on with an earlier session**: the first @ in a conversation asks once — go on with the session open in the Terminal tab, pick another from the history, or start a new one. Scheduled tasks and the phone start a new one.
- **Hover menus do not close the moment you leave**: they stay while the pointer is on its way to them, and close 0.8 seconds after it left (Settings › General › Window & startup).
- **Release notes in the update window**: see what a version changes when you check for updates, or skip that version.
- **A switch for every tool**: Settings › Prompts › Tools lists every tool the AI can use in one table; a tool switched off can't be used for answers, steps, the iPhone, scheduled tasks or by other AI apps, and only you can switch them. Typing "/" in the input box can list tools too, and text after "/tool name" goes to the model to do with that tool.
- **Also**: background vision, skills, userscripts, MCP, running code locally, finish alerts (sound and Reminders), system notifications, keeping selected text in Broccoli or Notes, one-click updates.

### Local storage

All of Broccoli's data is in this folder:

```
~/Library/Application Support/com.ryanthehito.broccoli/BroccoliAppPath
```

Each person's things are in `Users/<user>/` inside it (yours is `Users/owner/`):

- `Conversations/`: one JSON file per conversation, with its attachments in a folder next to it.
- `CustomPrompt.txt`, `lang.txt`: plain-text copies of your saved prompts and your language list, so you can read them outside the app. To change them, use Settings › Prompts and Settings › Languages: both files are rewritten from the settings every time.
- `Wiki/`, `Retrieval/`, `Editor/`…: the small Wiki, the search index, the editor's history and so on.

To save a conversation, rest the pointer on **View**: click **🔺 Share**, then choose Save to file… (Markdown), Full Markdown, Task Capsule or Screenshot.

When you upgrade from an old version, whatever is in `~/BroccoliAppPath` and `~/Library/Application Support/Broccoli` is moved here the first time Broccoli opens, with a backup kept first.

<details>
<summary>The old feature notes (v1, out of date)</summary>

### ~~Local storage~~

~~All of Broccoli's portable files are stored in the folder `/Users/[user name]/BroccoliAppPath`.~~

~~The `Local` folder holds every long text after cleaning, all as txt files; in long-text mode you can open them at any time to read alongside.~~

~~The `Index` and `Embed` folders hold the documents waiting for embedding and the embedded documents, matching those in `Local`, all as csv files. For long-document reading to work, do not delete or rename them, but you can look at them at any time, and back them up or move them if you have other uses (for example reading them with code for research, to avoid doing the work twice).~~

~~`CustomPrompt.txt` is your own prompt library. Prompts are separated by `—`; each consists of a name and a content, each inside a pair of `<|``|>`. To extract them, copy them by hand, or use the rule above to clean them up with a regular expression.~~

~~Finally, `lang.txt` lists the languages you want for translating, polishing, summarizing and so on. The defaults are Chinese, English and Japanese; add or remove languages as you need. Better not to add too many: a long list is hard to search.~~

### ~~Choosing a model~~

~~Broccoli offers seven models; choose one in the first drop-down in Settings (some are outdated and no longer supported):~~

1. ~~ChatGPT (openai module, API needed)~~
2. ~~ChatGPT (httpx module, API needed; supports custom third-party services and third-party proxy APIs)~~

<details>
<summary>Modules that no longer work</summary>

1. ~~GPT-3 (openai module, API needed)~~
3. ~~ChatGPT (revChatGPT.V3 module, API needed. Note: this library is no longer maintained.)~~
4. ~~ChatGPT (revChatGPT.V1 module, session tokens needed. Note: this library is no longer maintained.)~~
6. ~~Poe (POE module, needs Quora's Formkey and Poe's cookies) (includes several sub-models such as GPT-4, ChatGPT, Claude and Claude+; convenient with a Poe subscription and syncs across platforms)~~
7. ~~EdgeGPT (EdgeGPT module, needs an imported cookies.json)~~

</details>

### ~~Saving prompts~~

~~In Settings you can save your favourite prompts in Broccoli. With the mode set to Customize, you see the prompts you saved and can switch between them easily. As described above, prompts are saved locally by a fixed rule; you can also add them in the app following that rule, and Broccoli saves every change locally. You can open, read and edit them outside the app at any time.~~

### ~~AI + AppleScript: commands written and run by AI in one click~~

~~With the mode set to Command, a new split pane appears in the main window. After you describe what you need, the AI suggests an AppleScript in that pane; you can edit it there and click Run. So you can operate the system with natural-language commands. This needs Accessibility permission in System Preferences, and if you need local files, turn on Full Disk Access beforehand. It currently works best with apps that come with macOS.~~

### ~~Talking with long texts on the desktop~~

~~Once you turn this on in the menu bar's drop-down, a split pane appears as above, and the main window's Chat and ask mode offers three embedding options: read from a new txt file, from what you type, or from old content. If your text is already in a txt file, choose the first; after that you never need to process that file again, just find it in the folder of old documents and import it. If you have no txt file, paste the text into the split pane and click the matching button to start embedding; afterwards you can reach the processed file by opening old documents. When it finishes, "Done" appears in the main window, and you can type your prompt and start the conversation.~~

### ~~Adding and removing models freely~~

~~Just like saved prompts, Broccoli now lets you define the names of every model you have used or may use.~~

### ~~One answer inserted anywhere, in any app~~

~~In the latest version, Broccoli can open a floating window anywhere in any app; after you send a prompt, select the place to insert the text with the cursor and you get one round of answer there.~~

### ~~Floating window design~~

~~Unlike Spotlight-like designs, Broccoli cares less about looking like or replacing system UI and more about continuity of use and information. After looking at other floating designs, Broccoli keeps a bar-shaped button design like Strawberry and Tomato (two apps I wrote before) when expanded, and turns the minimized window into a round icon: clear at a glance, without getting in the way of your desktop.~~

</details>

## Screenshots

1. The main window (the Agent tab): questions, answers, tables and formulas laid out cleanly, every answer marked with the model that wrote it.

<p align="center">
  <img src="img/readme/main_en.png" width="300" />
</p>

2. The plan panel: plans at the top left, the overview at the top right (files in use, recent changes, the coordinator's log), and the steps of the selected plan below.

<p align="center">
  <img src="img/readme/plan_en.png" width="300" />
</p>

3. Settings (Models › Model roles): which profile does which job, on one page.

<p align="center">
  <img src="img/readme/settings_en.png" width="300" />
</p>

4. The Shortcuts grid that opens from the collapsed circle.

<p align="center">
  <img src="img/readme/grid_en.png" width="240" />
</p>

<details>
<summary>Old screenshots (v1, out of date)</summary>

~~New version · main window~~

<p align="center">
  <img src="https://i.imgur.com/ryxqfrE.png" width=240 />
  <img src="https://i.imgur.com/IT1BA4J.png" width=240 />
</p>

~~New version · settings~~

<p align="center">
  <img src="https://i.imgur.com/8YtaXZq.png" width=240 />
  <img src="https://i.imgur.com/ujWrHxu.png" width=240 />
</p>

~~New version · minimize animation~~

![scaling](https://github.com/Ryan-the-hito/Broccoli/blob/main/img/scale-ori.gif)

~~Old version~~

<p align="center">
  <img src="https://i.imgur.com/q5vkJru.png" width=240 />
</p>

![example](https://github.com/Ryan-the-hito/Broccoli/blob/main/img/My%20Movie%203.gif)

</details>

## Requirements

- A Mac with Apple silicon (M series).
- Developed and tested on macOS 27. The Liquid Glass look needs macOS 26 or later; older systems show the plain style. Older macOS versions have not been specifically tested.
- At least one source of models: an API key for any OpenAI-compatible service, a web AI you are signed in to, or Claude Code / Codex installed.
- Optional: Browser Use needs Google Chrome (Broccoli opens one dedicated Chrome; sign in once and every task shares it); Computer Use needs CuaDriver installed separately (Broccoli's settings show the install command).
- Your own network access.

<details>
<summary>The old requirements (v1, out of date)</summary>

- ~~macOS (tested on macOS 13.6)~~
- ~~M1 or M2 chip~~
- ~~Your own network access~~

</details>

## Download and install

1. Download the latest DMG from [Releases](https://github.com/Ryan-the-hito/Broccoli/releases/latest) (its name starts with `Broccoli_v2.0.25`).
2. Open the DMG and accept the licence (GPL-3.0).
3. Drag Broccoli into the Applications folder.
4. Open Broccoli. A 🥦 icon appears in the menu bar, with "🥦 Start Broccoli!", "⚙️ Settings", "🌐 Language", "🆕 Check for Updates" and more.
5. Turn on permissions in System Settings › Privacy & Security as you need them:
   - **Accessibility**: global shortcuts, Computer Use.
   - **Screen Recording**: screenshots, background vision, Computer Use.
   - **Automation**: lets Broccoli control Notes, Reminders, System Events and others.
   - **Full Disk Access**: shows your shortcuts' icons in the collapsed circle, and reads protected files on your Mac.
   - **Microphone**: voice input.
   - **System Audio Recording**: lets a long recording capture what the Mac is playing (the system asks the first time).
6. **Updating later**: click "🆕 Check for Updates" in the menu bar. Broccoli downloads, verifies, replaces itself and reopens; your settings and conversations stay.
   - Upgrading from v2.0.13 or earlier, **install by hand once**: the app identifier is now `com.ryanthehito.broccoli`, which the old one-click updater cannot install. Afterwards, grant the permissions above again.
7. `source_open_connector.zip` and `source_agentsview.zip` in Releases: these two programs are too large for the GitHub repository, so they are attached to the release. The DMG already includes them; you only need them to run Broccoli from source. Unzip them into `open_connector/` and `agentsview/` folders next to the main script.

<details>
<summary>The old install steps (v1, out of date)</summary>

1. ~~In [Releases](https://github.com/Ryan-the-hito/Broccoli/releases), click the latest release and download the zip. Broccoli.Keyword.to.Script.alfredworkflow is a shortcut setup for Alfred that wakes and minimizes Broccoli, the same as clicking. If you have installed and bought Alfred, set it up in the workflow with the global shortcut you want.~~
2. ~~Unzip it after downloading.~~
3. ~~Drag the unzipped app into the Applications folder in Finder.~~
4. ~~Start Broccoli.~~
5. ~~A prompt asks for Accessibility permission, as below. Allow it in System Preferences. If Broccoli isn't in the list, add it by hand and tick it.~~

<p align="center">
  <img src="https://i.imgur.com/Lyudory.png" width=440 />
</p>

6. ~~A prompt asks to control System Events, as below. Allow it.~~

<p align="center">
  <img src="https://i.imgur.com/mpOMyhD.png" width=340 />
</p>

7. ~~The first time you open Broccoli, the window below appears on the desktop, and Broccoli's icon appears in the menu bar (on Macs with a notch, check that the notch isn't hiding it).~~

<p align="center">
  <img src="https://i.imgur.com/P2VlOmj.png" width=240 />
  <img src="https://i.imgur.com/wC1ncFe.png" width=240 />
</p>

8. ~~About updates: download the newest version from GitHub or Baidu Netdisk and drag it into Applications the same way, replacing the old one. Then open System Preferences, select Broccoli under Accessibility, click minus, then plus, and add it again. Back in the app, set up your api key, session tokens and so on again. Languages and prompts you added are kept for good, but api settings are reset when the app is replaced.~~

</details>

## How to use

1. **The window**: click the blue bar at the top and the window shrinks into the circle. Below it are the four tabs: Agent, Web, Localhost, Terminal. The bottom bar, from left to right: ☷ (opens the plan panel), the sliders button (mode and language), **View**, the prompt, **Send**. The shortcut for Send is ⌘↩.
   - Rest the pointer on **View**: 🔺 Share (Save to file… is in there), 📸 Shot, 🌐 Chrome.
   - The model bar below the window: click it to choose the models of this conversation.
   - Rest the pointer on **Send**: 🎛️ Move to, 🔸 New, 🔹 Again.
   - While an answer is written, the button is Send when there is text in the prompt and Stop when it is empty.

2. **Setting up models**:
   1. Open Profiles, the first page of Settings › General, and make a profile: name, endpoint, API key and model (saved as you go). Then click Use to make it the one in use.
   2. For the endpoint, enter only the address, such as `https://api.openai.com`, without `/v1/chat/completions`; a checkbox decides whether `/v1` is added.
   3. In Settings › Models › Model roles, give default chat, Planner / Router, Sub agent and the other roles to the right profiles.
   4. No API key? Give the roles to a web AI you are signed in to, or use Claude Code / Codex in the Terminal tab.

3. **Letting the agent work**: just say what you want done. To pick a specific capability, type `/` and choose from the list; to ask a web AI, type `@`. Click ☷ at the far left of the bottom bar to open the plan panel and follow each step.

4. **Classic modes**: click the sliders button in the bottom bar and pick Translate, Polish, Summarize and so on. Copy some text, leave the prompt empty and press Send: Broccoli reads the clipboard. In those five modes, the answer is copied back to the clipboard.

5. **Global shortcuts** (change them in Settings › General › Shortcuts & tools):
   - ⌃⌥B: show / hide the main window
   - ⌃⌥N: show / hide the edge-docked window
   - ⌃⌥A: the AI tasks column
   - Screenshot, same-position screenshot, the circle, each layer of the grid, and voice input (circle / prompt box / long recording) have no shortcut by default; set them if you like
   - A shortcut can also be a double press of ⌃, ⌥, ⇧, ⌘ or Fn, and a modifier key can be limited to the left or the right one

6. **Custom prompts**: open Settings › Prompts › Saved prompts, click **New**, give the prompt a name in the list, write it in **Prompt body** below, then click **Save**. Wherever the body says `{text}`, what you type in the prompt goes in. To use one, pick Customize in the mode drop-down, then pick the prompt.

7. **Questions from iPhone**: run a shortcut called "Broccoli" on your iPhone: choose a Mac → choose a new conversation or one of that Mac's recent ones → type your question. When the Mac has answered, the answer is in Notes › Broccoli, and a reminder goes off on the iPhone.
   1. Before you start: the iPhone and the Mac are signed in to the same Apple Account, with iCloud Drive on for both. In Broccoli's Settings › General › History & iCloud, under "iCloud remote tasks", keep "Apple Notes mirror + iPhone Shortcuts" on (it is on by default).
   2. On each Mac, open Broccoli again and wait 15 seconds: it makes a Broccoli folder in the Shortcuts folder of iCloud Drive.
   3. In the Files app on the iPhone, touch and hold iCloud Drive › Shortcuts › Broccoli and tap Keep Downloaded.
   4. Get the shortcut: if someone has shared an iCloud link, tap it to add the shortcut (it holds no names or device codes); or build it yourself with the [step-by-step guide](docs/IPHONE_SHORTCUT_SETUP.md).
   5. The first time it answers, the Mac asks whether Broccoli may control Notes and Reminders; click OK both times.

   In Settings you also decide separately whether your other Macs, your iPhone and other people may send tasks to this Mac.

8. **Browser scripts**: install [Tampermonkey](https://www.tampermonkey.net/) in your browser, then click a link below and Tampermonkey opens its install page. Both scripts need Broccoli to be running.
   - [Broccoli Bridge](https://github.com/Ryan-the-hito/Broccoli/raw/main/userscripts/broccoli-bridge.user.js): a 🥦 button appears in the bottom-right corner of web pages. Select some text (or not), click 🥦, write your question in the small box, then click "Send to Broccoli" or press ⌘↩. The title, address, selected text and question go into the prompt of Broccoli's current tab and are sent. "Sent to Broccoli ✓" means it went through; "Broccoli not running" means Broccoli isn't open. If the 🥦 is in the way, drag it elsewhere; each site keeps its own place.
   - [Broccoli WebFetch](https://github.com/Ryan-the-hito/Broccoli/raw/main/userscripts/broccoli-webfetch.user.js): a round button appears on web pages. Open it to "➕ Add Current Page", "📄 Export JSON" or "🗑 Clear All" (the same three are in the Tampermonkey menu). First, in Broccoli's Settings › General › Web & files, set "WebFetch download folder" to your browser's download folder. As soon as an exported file lands there, Broccoli takes it into the WebFetch panel at the top of the Agent tab; tick the pages you want and your next question takes them along. The round button can be dragged out of the way too; each site keeps its own place.

9. **The circle**: what a left click, right click, long press and drag each do is in the table under "The circle (the collapsed button)" above. The two you will use most: left click = bring out or fold the main window; right click = drip the input box and ask right there.

10. **Browser Use in background**: click 🥦 in the menu bar and tick "🌐 Browser Use in background". From then on the Chrome used by browser steps is parked in a corner of the screen; when it needs you to sign in or do something, it comes out by itself and sends a notification. Click the item again to go back to the normal mode.

<details>
<summary>The old usage notes (v1, out of date)</summary>

1. ~~**The interface**: the pictures below show the two basic layouts and the main buttons. This is what you see the first time you open the app. Send has the shortcut cmd+return.~~

<p align="center">
  <img src="https://i.imgur.com/7DcH9sq.png" width=340 />
  <img src="https://i.imgur.com/LuIt0Wp.png" width=340 />
</p>

2. ~~**Setting up keys**: in Settings, **first** choose the model you need.~~

<details>
<summary>Deprecated modules</summary>

- ~~GPT-3 (openai module, API needed)~~

- ~~ChatGPT (revChatGPT.V3 module, API needed. Note: this library is no longer maintained.) Same as above.~~

- ~~Poe (POE module, needs Quora's Formkey and Poe's cookies) (includes several sub-models such as GPT-4, ChatGPT, Claude and Claude+; convenient with a Poe subscription and syncs across platforms)~~
	- ~~Formkey: sign in to Quora.com (you need an account), right-click and view the Page Source (any normal browser), search for "Formkey" and put the key you find in the matching box.~~
	- ~~Cookies: sign in to Quora.com, right-click and choose Inspect, pick Cookie Editor at the top, find the cookie named "m-b", copy its value, and in the matching box first type "m-b=", then paste the value after it.~~

<p align="center">
  <img src="https://i.imgur.com/qmmhtvv.png" width=340 />
</p>
<p align="center">
  <img src="https://i.imgur.com/z5ioGrZ.png" width=340 />
</p>
<p align="center">
  <img src="https://i.imgur.com/FwLmEnD.png" width=340 />
</p>

- ~~ChatGPT (revChatGPT.V1 module, session tokens needed. Note: this library is no longer maintained.) Sign in to ChatGPT in your browser, click the button in the app to open it in that browser, find the session tokens, copy the long string into the box on the left and save.~~

<p align="center">
  <img src="https://i.imgur.com/T6RfQI9.png" width=340 />
</p>

<p align="center">
  <img src="https://i.imgur.com/j9UNF3C.png" width=340 />
</p>

- ~~EdgeGPT (EdgeGPT module, needs an imported cookies.json)~~
  - ~~Sign in to your Bing account in Edge, then download the [extension](https://chrome.google.com/webstore/detail/cookie-editor/hlkenndednhfkekhgcdicdfddnkalmdm).~~
  - ~~Open bing.com.~~
  - ~~Click the extension, choose "Export" and "Export as JSON".~~
  - ~~In Settings, click Add cookies.json and choose the file you saved.~~

<p align="center">
  <img src="https://i.imgur.com/8AFzBgO.png" width=340 />
</p>

</details>

- ~~ChatGPT (openai module, API needed.)~~

<p align="center">
  <img src="https://i.imgur.com/XghIOs6.png" width=340 />
</p>

- ~~ChatGPT (httpx module, API needed — as above, not marked again in the picture below; supports custom third-party services and third-party proxy APIs, set up as below.) Note: when filling in the endpoint, don't include parts like "/v1/chat/completions"; enter only the address, such as "https://api.openai.com" or "https://oa.apiXXX.net". I use third-party keys from [API2D](https://api2d.com).~~

<p align="center">
  <img src="https://i.imgur.com/LXMOdIA.png" width=340 />
</p>

~~**🚨If you want to customize your HOST/ENDPOINT, then you should choose the httpx module (the second one). And both two modules are by default using the official API, so it will check if the input box in Settings is blank or not. If you don’t have an official API from OpenAI, just input anything you want into that box and check “Third-party” below. Like this:**~~

<p align="center">
  <img src="https://i.imgur.com/Xoc7Th3.png" width=340 />
</p>

3. ~~**Talking with a file**: after you choose "Chat with a file" in the menu bar's drop-down, the main window looks like the pictures below. In Settings you can tick or untick "Show references when chatting with a file"; when ticked, after answering from a long text Broccoli also shows the passages the AI relied on. The three buttons are the three ways to read a text: import a new document, type into the text box, or open an old processed document. Importing a new document reads txt and Word files; just pick the format in the file picker.~~

<p align="center">
  <img src="https://i.imgur.com/zaWDBNV.png" width=340 />
  <img src="https://i.imgur.com/kfl5QS2.png" width=340 />
</p>

4. ~~**Translate, Polish, Summarize and more**: choose a built-in mode in the main window, or choose and save your own prompts.~~

   ~~Inside Broccoli, command+enter (Return) is the shortcut for "send".~~

   ~~Also, to bring in a long passage from elsewhere, for translating or polishing for example, copy it and, instead of pasting it into the box and pressing "send", just choose the mode and click "send": when the box is empty, Broccoli reads the clipboard and uses its content as the prompt.~~

   ~~Finally, in Translate, Polish, Summarize, Grammatically analyze and Explain code, Broccoli copies the answer to the clipboard, so you don't have to go back into the app to copy it.~~

- ~~Chat and ask: chat, talk, and ask about long texts.~~
- ~~Command (AppleScript): generate an AppleScript and run it in one click.~~
- ~~Translate: translate between any languages. Three are preset; add language names in Settings, preferably in their own language, one per line, save and refresh the main window to choose the new ones.~~
- ~~Polish: polish a text into the language you choose.~~
- ~~Summarize: enter a passage within the character limit (1024 tokens by default) and the AI shortens it, drawing out the gist and logic, in a target language you can choose.~~
- ~~Grammatically analyze: explain a sentence or passage in a target language, from the point of view of a grammar teacher.~~
- ~~Explain code: explain the code you enter in a target language of your choice, and point out possible errors.~~
- ~~Customize: all the prompts you saved in Settings. Prompts follow a fixed format: separated by `---`, each with a name and a content, each inside a pair of `<|` and `|>`. Here is an example.~~

```
<|Name 1|><|Content 1…|>
---
<|Name 2|><|Content 2…|>
```

5. ~~**Importing a conversation history**: in the menu bar's drop-down you can also choose "Open a chat history" to import an exported history and continue that conversation. (Note: with models that don't use an api, the platform's own history may stop it from remembering the history accurately.)~~

</details>

## Notes

1. Upgrading from v2.0.13 or earlier: install by hand once, then grant the permissions again in System Settings › Privacy & Security.
2. Settings, conversations and API keys are kept in Broccoli's data folder, so replacing the app doesn't lose them. Open Connector's keys are kept in the keychain.
3. Anything that changes your computer (terminal commands, file edits, Computer Use) asks you first by default. On the **Auto** approval level, admin rights, erasing disks, changing system files and sending things out still always ask first; nothing is asked only if you choose **All auto** yourself.

<details>
<summary>The old notes (v1, out of date)</summary>

1. ~~After updating, grant the app its permissions again.~~
2. ~~After updating, set up the api and other keys in the app again.~~

</details>

## Licence

GPL-3.0 license

## Thanks

1. [Qt](https://github.com/qt) / PyQt6
2. [browser-use](https://github.com/browser-use/browser-use)
3. [Open Connector](https://github.com/oomol-lab/open-connector)
4. [CodexBar](https://github.com/steipete/CodexBar)
5. [agentsview](https://github.com/kenn-io/agentsview)
6. [xterm.js](https://github.com/xtermjs/xterm.js)
7. [MathJax](https://github.com/mathjax/MathJax)
8. [Mermaid](https://github.com/mermaid-js/mermaid)
9. [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI)

<details>
<summary>Projects used by early versions</summary>

1. ~~[acheong08/ChatGPT](https://github.com/acheong08/ChatGPT)~~
2. ~~[acheong08/EdgeGPT](https://github.com/acheong08/EdgeGPT)~~
3. ~~[vaibhavk97/Poe](https://github.com/vaibhavk97/Poe)~~
4. ~~[openai-translator/openai-translator](https://github.com/yetone/openai-translator)~~

</details>

## Support the author

<p align="center">
  <img src="https://i.imgur.com/OHHJD4y.png" width=240 />
  <img src="https://i.imgur.com/6XiKMAK.png" width=240 />
</p>
