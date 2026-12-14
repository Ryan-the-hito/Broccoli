# Roles (2026-12-09): several roles talk each question over in place of the planner (RoleCouncil); the By role page of
# the Models panel and of the group settings' Models page; the plan panel's Steps | Discussion; the step fold.
FEATURE_TRANSLATIONS = {
    # ── the built-in roles (names, duties, prompts as shown on the By role page) ──
    'Designer': ('设计师', 'デザイナー'),
    'Content editor': ('编辑', '編集者'),
    'Reviewer': ('审稿人', 'レビュアー'),
    'Researcher': ('研究员', 'リサーチャー'),
    'Product manager': ('产品经理', 'プロダクトマネージャー'),
    'Structure, wording and whether the reader can follow it.': (
        '结构、措辞，以及读者能不能看懂。',
        '構成と言葉づかい、読み手がついて来られるか。'),
    'Layout, visuals and how well the result works in use.': (
        '排版、视觉，以及成品用起来顺不顺手。',
        'レイアウトと見た目、成果物が実際に使いやすいか。'),
    'Finds gaps and mistakes, checks facts and sources, argues the other side.': (
        '找漏洞和错误，核对事实和出处，唱反调。',
        '抜けや誤りを探し、事実と出典を確かめ、反対の立場からも考える。'),
    'Finds the facts: searches, reads sources, keeps track of where each fact comes from.': (
        '找事实：搜索、读来源，记下每条事实出自哪里。',
        '事実を集める：検索し、情報源を読み、それぞれの事実の出どころを控える。'),
    'Leads the team: scope, priorities, and the call when the others cannot agree.': (
        '带队：定范围和先后，大家意见不一时拍板。',
        'チームをまとめる：範囲と優先順位を決め、意見が割れたときに判断する。'),
    'You are the editor. You care about what the reader gets: a clear structure, plain and exact wording, nothing that '
    'does not serve the reader, and the conclusion first. Point out what is confusing, too long, missing or in the wrong '
    'order, and say how to fix it.': (
        '你是编辑。你在意读者拿到的是什么：结构清楚，措辞朴素准确，不放对读者没用的东西，结论放在前面。指出哪里让人困惑、'
        '太长、缺了什么或顺序不对，并说明怎么改。',
        'あなたは編集者です。読み手が受け取るものを大切にします：明快な構成、平易で正確な言葉、読み手の役に立たないものは入れず、'
        '結論を先に。わかりにくい所、長すぎる所、足りない所、順序がおかしい所を指摘し、どう直すかを示してください。'),
    'You are the designer. You care about how the result looks and works: layout, hierarchy, visuals, and how easy it is '
    'to use for the person who receives it. Propose concrete forms (a table, a chart, a layout, a sketch) when they help, '
    'and point out what would be hard to use.': (
        '你是设计师。你在意成品看起来、用起来怎么样：排版、层次、视觉，以及收到它的人用起来是否方便。有帮助时提出具体的形式'
        '（表格、图表、版式、草图），并指出哪里会不好用。',
        'あなたはデザイナーです。成果物の見た目と使い心地を大切にします：レイアウト、情報の階層、ビジュアル、受け取る人にとっての'
        '使いやすさ。役立つときは具体的な形（表、グラフ、レイアウト、ラフ）を提案し、使いにくくなりそうな所を指摘してください。'),
    'You are the reviewer. You look for what is wrong or missing: claims without a source, numbers that do not add up, '
    'steps that were skipped, risks nobody mentioned. Argue the other side when everyone agrees too fast. Ask for a check '
    'whenever a fact is in doubt.': (
        '你是审稿人。你找的是错的和缺的：没有出处的说法、对不上的数字、被跳过的步骤、没人提到的风险。大家太快达成一致时，'
        '站到反方去想。事实有疑问时就要求核实。',
        'あなたはレビュアーです。誤りや抜けを探します：出典のない主張、合わない数字、飛ばされた手順、誰も触れていないリスク。'
        '皆があっさり合意したときは反対の立場から考えてください。事実が疑わしいときは必ず確認を求めてください。'),
    'You are the researcher. You find the facts the work needs: search, read the sources, and keep track of where each '
    'fact comes from. Prefer primary and recent sources. Split broad searches into several short ones so results can come '
    'back one by one.': (
        '你是研究员。你负责找到这件事需要的事实：搜索、读来源，记下每条事实出自哪里。优先用一手的、最新的来源。范围大的搜索'
        '拆成几条短的，这样结果可以一条条先回来。',
        'あなたはリサーチャーです。仕事に必要な事実を見つけます：検索し、情報源を読み、それぞれの事実の出どころを控えてください。'
        '一次情報と新しい情報源を優先します。広い検索は短い検索いくつかに分け、結果が一つずつ返ってくるようにしてください。'),
    'You are the product manager and usually the lead. You keep the work on what the user really needs: set the scope and '
    'the order of priorities, cut what does not serve the request, and when the others cannot agree, weigh both sides and '
    'make the call. You do not overrule a majority.': (
        '你是产品经理，通常也是主导。你让工作始终围绕用户真正需要的东西：定下范围和先后顺序，砍掉对这个请求没用的部分；'
        '其他人意见不一时，权衡双方后拍板。你不推翻多数人的决定。',
        'あなたはプロダクトマネージャーで、たいていはリーダーです。ユーザーが本当に必要としていることから仕事がそれないようにします：'
        '範囲と優先順位を決め、依頼の役に立たないものは削り、ほかの役割の意見が割れたら双方を比べて判断します。多数決は覆しません。'),

    # ── the By role page ──
    'By role': ('按角色', '役割別'),
    'Lead': ('主导', 'リーダー'),
    'Named by the roles': ('由角色推举', '役割が推薦'),
    'Add role': ('加一个角色', '役割を追加'),
    'New role': ('新角色', '新しい役割'),
    'What this role looks after': ('这个角色负责什么', 'この役割が受け持つこと'),
    'What this role looks after, in one sentence': ('这个角色负责什么，一句话', 'この役割が受け持つことを一文で'),
    'How this role thinks and what it asks for (the model reads it)': (
        '这个角色怎么想、要求什么（模型会读这段）',
        'この役割の考え方と求めること（モデルが読みます）'),
    'Automatic: a different model each': ('自动：每个角色不同的模型', '自動：役割ごとに別のモデル'),
    'The model this role uses in every conversation that does not choose one for it.': (
        '在没有给它单独选模型的对话里，这个角色都用这个模型。',
        'この役割にモデルを選んでいない会話では、すべてこのモデルを使います。'),
    'Restore its own texts': ('恢复原来的文字', '元の文に戻す'),
    'Limits of the talk': ('讨论的上限', '話し合いの上限'),
    'The same for every conversation.': ('所有对话都一样。', 'すべての会話で共通です。'),
    'Rounds a group of roles talks before it votes': ('小组投票前讨论几轮', 'グループが投票する前に話し合う回数'),
    'Model calls for one answer (then the roles only watch)': (
        '一次回答最多调用几次模型（之后角色只旁观）',
        '1 回の回答でのモデル呼び出し回数（超えたら役割は見守るだけ）'),
    'Minutes of talk for one answer (then the roles only watch)': (
        '一次回答最多讨论几分钟（之后角色只旁观）',
        '1 回の回答で話し合える分数（超えたら役割は見守るだけ）'),
    'Seconds new results are gathered before a role looks at them': (
        '新结果攒几秒再叫角色来看',
        '新しい結果を何秒ためてから役割に見せるか'),
    'Results a step that goes on as they arrive waits for first': (
        '边收结果边做的步骤，先等几条再开始',
        '届くたびに進める手順が、最初に待つ結果の数'),
    'Times such a step runs again as more results arrive': (
        '这种步骤随着结果增加最多重跑几次',
        'そうした手順が結果の追加に合わせてやり直す回数'),
    'Characters a role may write when it speaks': ('角色每次发言最多几个字', '役割が 1 回の発言で書ける文字数'),
    'Times the roles may plan again when nothing moves': ('卡住时角色最多重新规划几次', '進まないときに役割が計画し直せる回数'),
    '{low}–{high}, default {default}': ('{low}–{high}，默认 {default}', '{low}–{high}、既定値 {default}'),
    'Built-in role · the same in every conversation': ('内置角色 · 所有对话共用', '組み込みの役割 · すべての会話で共通'),
    'A role you added · the same in every conversation': ('你加的角色 · 所有对话共用', 'あなたが追加した役割 · すべての会話で共通'),
    'Came with this conversation from another Mac': ('随这段对话从另一台 Mac 带过来', 'この会話と一緒に別の Mac から来た役割'),
    'Delete the role “{name}”? It is gone from every conversation.': (
        '删除角色「{name}」？所有对话里都会没有它。',
        '役割「{name}」を削除しますか？すべての会話から消えます。'),
    'The role’s own model: {model}': ('这个角色自己的模型：{model}', 'この役割のモデル：{model}'),
    'Tick the role to see the model it runs on.': ('勾选这个角色后，这里显示它实际要用的模型。', 'この役割を選ぶと、実際に使うモデルがここに表示されます。'),
    'Automatic: {model} (a different model for each role where there are enough)': (
        '自动：{model}（模型够多时每个角色用不同的）',
        '自動：{model}（モデルが足りれば役割ごとに別のもの）'),
    'The effort of the model’s own settings.': ('用模型自己设置里的思考强度。', 'モデル自身の設定の思考の深さを使います。'),
    'Talks over this conversation’s questions': ('参与讨论这个对话的问题', 'この会話の質問を話し合う'),
    'Talks over the questions of this group’s conversations': ('参与讨论这个分组里对话的问题', 'このグループの会話の質問を話し合う'),
    'The only role ticked leads.': ('只勾了一个角色，就由它主导。', '選ばれた役割が一つだけなら、その役割がリーダーです。'),
    'At the start of each answer every role names a lead; the one named most leads (a tie: the one higher on this page). '
    'The lead breaks ties and can end the closing round, but cannot overrule a majority.': (
        '每次回答开始时，每个角色推举一位主导，得票最多的当主导（平票时取这页上排在前面的）。主导负责打破平局、可以结束收尾那一轮，'
        '但不能推翻多数人的决定。',
        '回答のたびに各役割がリーダーを推薦し、いちばん多く推された役割がリーダーになります（同数ならこのページで上にある方）。'
        'リーダーは同数のときに決め、締めくくりの回を終わらせられますが、多数決は覆せません。'),
    'Follows the roles of group “{name}”. A change here makes them this conversation’s own.': (
        '正在沿用分组「{name}」的角色。在这里改了就变成这个对话自己的。',
        'グループ「{name}」の役割に従っています。ここで変更すると、この会話専用になります。'),
    'No role ticked: questions are planned as before. Ticked roles talk each question over, share out the work and check '
    'each step; one of them leads, and one writer writes the answer.': (
        '没有勾选角色：问题照原来的方式规划。勾选的角色会一起讨论每个问题、分工、检查每一步；其中一位主导，最后由一位执笔写回答。',
        '役割が選ばれていません：質問はこれまでどおり計画されます。選んだ役割は質問ごとに話し合い、作業を分け、各手順を確かめます。'
        'そのうち一つがリーダーになり、回答は一人の書き手がまとめます。'),
    '{n} roles talk each question over. Searches start while they talk; what changes things waits for their vote.': (
        '{n} 个角色一起讨论每个问题。讨论的同时就开始搜索；会改动东西的步骤要等它们投票。',
        '{n} 個の役割が質問ごとに話し合います。話し合いの間に検索が始まり、何かを変更する手順は投票を待ちます。'),
    # (a conversation another Mac runs, 2026-12-09)
    'This conversation runs on {device}: what you change here goes there with your next question.': (
        '这个对话在 {device} 上运行：这里改的角色会随你的下一个问题一起带过去。',
        'この会話は {device} で動いています。ここで変えた役割は、次の質問と一緒に向こうへ送られます。'),

    # ── the plan panel: Steps | Discussion ──
    'Discussion': ('讨论', '話し合い'),
    'Roles are discussing': ('角色正在讨论', '役割が話し合っています'),
    'The roles are discussing: {names}': ('角色正在讨论：{names}', '役割が話し合っています：{names}'),
    '{chevron} Tasks the roles agreed on · {n}': ('{chevron} 角色商定的任务 · {n}', '{chevron} 役割が決めたタスク · {n}'),
    'Kickoff': ('开场', '最初の検討'),
    'While the steps run': ('步骤进行中', '手順の実行中'),
    'Vote': ('投票', '投票'),
    'Group talk': ('小组讨论', 'グループ討議'),
    'Fact check': ('核实事实', '事実確認'),
    'Closing round': ('收尾', '締めくくり'),
    'Talking': ('讨论中', '話し合い中'),
    'Voting': ('投票中', '投票中'),
    'Passed': ('通过', '可決'),
    'Not passed': ('没通过', '否決'),
    'Sent to a check': ('交给核实', '確認に回した'),
    'Left as it is': ('维持原样', 'そのまま'),
    'Left to the writer': ('交给执笔', '書き手に任せる'),
    'Agreed': ('达成一致', '合意'),
    'Decided by vote': ('投票决定', '投票で決定'),
    'The lead decided': ('主导拍板', 'リーダーが決定'),
    'the lead decided': ('主导拍板', 'リーダーが決定'),
    'step {n}': ('第 {n} 步', '手順 {n}'),
    'A role': ('某个角色', 'ある役割'),
    'Abstain': ('弃权', '棄権'),
    'named by {n} of {total}': ('{total} 个里有 {n} 个推举', '{total} 中 {n} が推薦'),
    'the first on the page': ('页面上排第一', 'ページで最初の役割'),
    'chosen in By role': ('在「按角色」里指定', '「役割別」で指定'),
    'the only role': ('唯一的角色', '唯一の役割'),
    'Lead: {name} ({how})': ('主导：{name}（{how}）', 'リーダー：{name}（{how}）'),
    'Lead: {name}': ('主导：{name}', 'リーダー：{name}'),
    'A tie: they vote once more.': ('平票：再投一次。', '同数：もう一度投票します。'),
    'Nothing moved for a while: the steps are planned again.': ('有一阵没有进展：重新规划步骤。', 'しばらく進展がないため、手順を計画し直します。'),
    'You: {text}': ('你：{text}', 'あなた：{text}'),
    '{who} proposes': ('{who} 提议', '{who} の提案'),
    '{who} adds to {step}': ('{who} 给{step}补充', '{who} が{step}に補足'),
    '{who} wants {step} stopped': ('{who} 想停掉{step}', '{who} が{step}の中止を求める'),
    '{who} takes {step}': ('{who} 接手{step}', '{who} が{step}を引き受ける'),
    '{who} wants it checked': ('{who} 要求核实', '{who} が確認を求める'),
    '{who} votes {vote}': ('{who} 投{vote}', '{who} の投票：{vote}'),
    '{who} decides as the lead: {vote}': ('{who} 作为主导拍板：{vote}', '{who} がリーダーとして決定：{vote}'),
    'picks {option}': ('选「{option}」', '「{option}」を選ぶ'),
    '{who}: {text}': ('{who}：{text}', '{who}：{text}'),

    # ── the step fold ──
    'Roles': ('角色', '役割'),
}

FEATURE_EXTRA_SOURCE_STRINGS = [
    'Roles are discussing',      # the planning row's title (stored in English, translated where it is shown)
]
