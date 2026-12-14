# The Discussion page as a conversation (2026-12-13): the labels in a role's box, "is thinking", "↩ replies to",
# "↓ N new" (style book 5.7.6.1). Short: they sit on one line beside a role's name. Ten more languages:
# languages/<code>.json (run this file to write them in).
FEATURE_TRANSLATIONS = {
    'Adds to {step}': ('补充{step}', '{step}に補足'),
    'Lead decides: {vote}': ('主导拍板：{vote}', 'リードの決定：{vote}'),
    'Picks {option}': ('选「{option}」', '「{option}」を選択'),
    'Proposes': ('提议', '提案'),
    'Takes {step}': ('接手{step}', '{step}を担当'),
    'Votes for {option}': ('投「{option}」', '「{option}」に投票'),
    'Wants it checked': ('要求核实', '確認を求める'),
    'Wants {step} stopped': ('要求停下{step}', '{step}の停止を求める'),
    'is thinking': ('正在想', '考え中'),
    '↓ {n} new': ('↓ {n} 条新消息', '↓ 新着 {n} 件'),
    '↩ replies to {name}': ('↩ 回应 {name}', '↩ {name} への返信'),
}

Z = '​'
MORE = {
    'Adds to {step}': {
        'de': 'Ergänzt {step}', 'es': 'Añade a {step}', 'fr': 'Complète {step}', 'it': 'Aggiunge a {step}',
        'ko': '{step} 보충', 'pt_BR': 'Complementa {step}', 'ru': 'Дополняет {step}', 'th': 'เพิ่ม' + Z + 'เติม {step}',
        'tr': '{step} adımına ekler', 'zh_TW': '補充{step}'},
    'Lead decides: {vote}': {
        'de': 'Leitung entscheidet: {vote}', 'es': 'Decide quien dirige: {vote}', 'fr': 'Le meneur tranche : {vote}',
        'it': 'Decide chi guida: {vote}', 'ko': '리드 결정: {vote}', 'pt_BR': 'Quem lidera decide: {vote}',
        'ru': 'Решение ведущего: {vote}', 'th': 'ผู้นำ' + Z + 'ตัดสิน: {vote}', 'tr': 'Lider karar verdi: {vote}',
        'zh_TW': '主導拍板：{vote}'},
    'Picks {option}': {
        'de': 'Wählt „{option}“', 'es': 'Elige «{option}»', 'fr': 'Choisit « {option} »', 'it': 'Sceglie «{option}»',
        'ko': '“{option}” 선택', 'pt_BR': 'Escolhe “{option}”', 'ru': 'Выбирает «{option}»', 'th': 'เลือก “{option}”',
        'tr': '“{option}” seçeneğini seçer', 'zh_TW': '選「{option}」'},
    'Proposes': {
        'de': 'Schlägt vor', 'es': 'Propone', 'fr': 'Propose', 'it': 'Propone', 'ko': '제안', 'pt_BR': 'Propõe',
        'ru': 'Предлагает', 'th': 'เสนอ', 'tr': 'Önerir', 'zh_TW': '提議'},
    'Takes {step}': {
        'de': 'Übernimmt {step}', 'es': 'Se encarga de {step}', 'fr': 'Prend {step}', 'it': 'Prende {step}',
        'ko': '{step} 맡음', 'pt_BR': 'Assume {step}', 'ru': 'Берёт {step}', 'th': 'รับ' + Z + 'ทำ {step}',
        'tr': '{step} adımını üstlenir', 'zh_TW': '接手{step}'},
    'Votes for {option}': {
        'de': 'Stimmt für „{option}“', 'es': 'Vota por «{option}»', 'fr': 'Vote pour « {option} »',
        'it': 'Vota per «{option}»', 'ko': '“{option}”에 투표', 'pt_BR': 'Vota em “{option}”',
        'ru': 'Голосует за «{option}»', 'th': 'โหวต “{option}”', 'tr': '“{option}” için oy verir',
        'zh_TW': '投「{option}」'},
    'Wants it checked': {
        'de': 'Will es prüfen lassen', 'es': 'Pide comprobarlo', 'fr': 'Demande une vérification',
        'it': 'Chiede una verifica', 'ko': '확인 요청', 'pt_BR': 'Pede verificação', 'ru': 'Просит проверить',
        'th': 'ขอ' + Z + 'ให้' + Z + 'ตรวจสอบ', 'tr': 'Doğrulanmasını ister', 'zh_TW': '要求核實'},
    'Wants {step} stopped': {
        'de': 'Will {step} stoppen', 'es': 'Pide parar {step}', 'fr': 'Veut arrêter {step}', 'it': 'Vuole fermare {step}',
        'ko': '{step} 중지 요청', 'pt_BR': 'Quer parar {step}', 'ru': 'Просит остановить {step}',
        'th': 'ขอ' + Z + 'หยุด {step}', 'tr': '{step} adımının durmasını ister', 'zh_TW': '要求停下{step}'},
    'is thinking': {
        'de': 'denkt nach', 'es': 'está pensando', 'fr': 'réfléchit', 'it': 'sta pensando', 'ko': '생각 중',
        'pt_BR': 'está pensando', 'ru': 'думает', 'th': 'กำลัง' + Z + 'คิด', 'tr': 'düşünüyor', 'zh_TW': '正在想'},
    '↓ {n} new': {
        'de': '↓ {n} neu', 'es': '↓ {n} nuevos', 'fr': '↓ {n} nouveaux', 'it': '↓ {n} nuovi', 'ko': '↓ 새 메시지 {n}개',
        'pt_BR': '↓ {n} novas', 'ru': '↓ новых: {n}', 'th': '↓ ใหม่ {n}', 'tr': '↓ {n} yeni', 'zh_TW': '↓ {n} 則新訊息'},
    '↩ replies to {name}': {
        'de': '↩ antwortet {name}', 'es': '↩ responde a {name}', 'fr': '↩ répond à {name}', 'it': '↩ risponde a {name}',
        'ko': '↩ {name}에게 답함', 'pt_BR': '↩ responde a {name}', 'ru': '↩ отвечает: {name}',
        'th': '↩ ตอบ {name}', 'tr': '↩ {name} kişisine yanıt', 'zh_TW': '↩ 回應 {name}'},
}


if __name__ == '__main__':
    import json
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    for code in ('de', 'es', 'fr', 'it', 'ko', 'pt_BR', 'ru', 'th', 'tr', 'zh_TW'):
        path = os.path.join(here, 'languages', code + '.json')
        with open(path, encoding='utf-8') as handle:
            data = json.load(handle)
        table = data.setdefault('Broccoli', {})
        for source, per in MORE.items():
            table.setdefault(source, per[code])
        data['Broccoli'] = dict(sorted(table.items()))
        with open(path, 'w', encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
    print('written')
