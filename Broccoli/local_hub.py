"""The MLX models on this Mac, and where they come from — 2026-12-05.

Ryan: "就做 MLX 这一个入口……再加一个入口，让他们可以去搜索，然后去下载所有在互联网上可以下载的那些模型".

A model that runs on this Mac is a folder of MLX files from Hugging Face (huggingface.co): a few
preset ones (PRESETS — the speech models the Local models page always lists) and whatever the user
finds with search() and downloads. Two kinds can run here: 'speech' (speech-to-text, through
mlx-audio) and 'chat' (through mlx-lm). Other formats (GGUF, PyTorch weights) cannot, and are never
offered.

    search(text, kind)      Hugging Face, MLX models only → [{id, name, kind, owner, downloads, …}]
    model_info(repo)        one model: its files and sizes, its kind, whether it needs a sign-in
    ModelStore              the folders on disk: <root>/models/<id>/…, downloads in <root>/downloads/

Downloads are plain HTTP with resume (the library's own way of fetching did not move at all on the
Mac this was written on, 2026-12-05; plain requests took a minute a gigabyte).

No Qt, no MLX and nothing of Broccoli's main file in here.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HUB = 'https://huggingface.co'
USER_AGENT = 'local-model-downloader'      # (a plain client name: nothing about the person or the Mac goes out)
MANIFEST = 'broccoli_model.json'
KINDS = ('speech', 'chat')

# The models the Local models page always lists (not downloaded → "Not downloaded" + Download).
# The ids are the ones the speech models had before 2026-12-05 (then in another format, run by
# another library), so the profiles made for them and the "Speech to text" row go on working.
#   language: 'auto' = the model hears which language is spoken; 'given' = it is told
PRESETS = (
    {'id': 'qwen3-asr-0.6b', 'name': 'Qwen3-ASR 0.6B', 'kind': 'speech', 'language': 'auto',
     'repo': 'mlx-community/Qwen3-ASR-0.6B-8bit', 'bytes': 1010 * 1000 * 1000, 'licence': 'Apache-2.0'},
    {'id': 'sensevoice-small', 'name': 'SenseVoice Small', 'kind': 'speech', 'language': 'auto',
     'repo': 'mlx-community/SenseVoiceSmall', 'bytes': 936 * 1000 * 1000, 'licence': 'FunASR Model Open Source License'},
    {'id': 'whisper-turbo', 'name': 'Whisper large-v3-turbo', 'kind': 'speech', 'language': 'given',
     'repo': 'mlx-community/whisper-large-v3-turbo-asr-fp16', 'bytes': 1619 * 1000 * 1000, 'licence': 'MIT'},
)
_PRESET_BY_ID = {entry['id']: entry for entry in PRESETS}
_SKIP_FILE = re.compile(r'(^|/)\.|\.(md|png|jpe?g|gif|svg|webp|mp4|wav|mp3|flac|ipynb|py)$', re.IGNORECASE)
_WEIGHTS = re.compile(r'\.(safetensors|npz|bin)$', re.IGNORECASE)


# Whisper models in mlx-whisper's own layout are the weights and a config.json only; the runtime
# also needs the "processor" (how sound becomes the model's input, and its word list). Those files are
# the same for every Whisper of one vocabulary, so they are fetched from OpenAI's own model of it.
_WHISPER_PROCESSOR_FILES = ('preprocessor_config.json', 'tokenizer.json', 'tokenizer_config.json', 'vocab.json',
                            'merges.txt', 'normalizer.json', 'added_tokens.json', 'special_tokens_map.json')
_WHISPER_PROCESSOR_SOURCE = {51864: 'openai/whisper-tiny.en', 51865: 'openai/whisper-tiny', 51866: 'openai/whisper-large-v3'}


class DownloadCancelled(Exception):
    pass


class HubError(Exception):
    """Hugging Face could not be asked, or said no. `code`: 'offline' | 'not_found' | 'needs_sign_in' |
    'not_mlx' | 'cannot_run' (downloaded, but the trial run failed) | 'failed'."""

    def __init__(self, code: str, detail: str = ''):
        super().__init__(detail or code)
        self.code = code
        self.detail = detail


def preset(model_id: str) -> dict | None:
    return _PRESET_BY_ID.get(str(model_id or ''))


def folder_name(model_id: str) -> str:
    """The folder of a model: its id with what a path cannot hold replaced."""
    return re.sub(r'[^A-Za-z0-9._-]+', '--', str(model_id or '').strip()).strip('-.') or 'model'


def repo_from_text(text: str) -> str:
    """'owner/name' when the text is a Hugging Face address or just that; else ''."""
    text = str(text or '').strip()
    found = re.match(r'^(?:https?://)?(?:www\.)?huggingface\.co/([\w.-]+/[\w.-]+)(?:[/?#].*)?$', text)
    if found:
        return found.group(1)
    return text if re.fullmatch(r'[\w.-]+/[\w.-]+', text) else ''


def _get_json(url: str, timeout: float = 20.0):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            raise HubError('needs_sign_in', str(error))
        if error.code == 404:
            raise HubError('not_found', str(error))
        raise HubError('failed', str(error))
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        raise HubError('offline', str(error))
    except ValueError as error:
        raise HubError('failed', str(error))


def kind_of(info: dict) -> str:
    """'speech' | 'chat' | '' (not something that runs here) from what Hugging Face says of a model."""
    tags = {str(tag).lower() for tag in info.get('tags') or []}
    library = str(info.get('library_name', '') or '').lower()
    pipeline = str(info.get('pipeline_tag', '') or '').lower()
    if not (library in ('mlx', 'mlx-lm', 'mlx-audio', 'mlx-vlm') or 'mlx' in tags):
        return ''
    if pipeline == 'automatic-speech-recognition' or tags & {'speech-to-text', 'automatic-speech-recognition', 'stt', 'asr'}:
        if tags & {'text-to-speech', 'tts'} and pipeline != 'automatic-speech-recognition' and not tags & {'speech-to-text', 'asr'}:
            return ''
        return 'speech'
    if pipeline == 'text-generation' or (not pipeline and tags & {'text-generation', 'conversational'} and library in ('mlx', 'mlx-lm')):
        return 'chat'
    return ''


def _entry(info: dict) -> dict | None:
    repo = str(info.get('id') or info.get('modelId') or '')
    kind = kind_of(info)
    if not repo or not kind:
        return None
    owner, _slash, name = repo.partition('/')
    return {'id': repo, 'repo': repo, 'name': name or repo, 'owner': owner, 'kind': kind,
            'downloads': int(info.get('downloads') or 0), 'likes': int(info.get('likes') or 0),
            'gated': bool(info.get('gated')) and info.get('gated') != 'false',
            'updated': str(info.get('lastModified') or '')[:10]}


def search(text: str = '', kind: str = '', limit: int = 40, hub: str = HUB) -> list:
    """Hugging Face's MLX models that match, most downloaded first. kind: '' = both, 'speech', 'chat'.
    An address or 'owner/name' gives that one model. HubError when Hugging Face cannot be asked."""
    text = str(text or '').strip()
    repo = repo_from_text(text)
    if repo:
        try:
            info = model_info(repo, hub=hub)
        except HubError as error:
            # (an address that does not exist is answered "sign in", like one that is private)
            if error.code in ('not_found', 'needs_sign_in'):
                return []
            raise
        return [info] if info.get('kind') and (not kind or info['kind'] == kind) else []
    wanted = ('speech', 'chat') if kind not in KINDS else (kind,)
    found, seen = [], set()
    for one in wanted:
        queries = []
        if one == 'chat':
            queries.append({'filter': 'mlx', 'pipeline_tag': 'text-generation'})
        else:
            # speech models come under two labels: Hugging Face's own, and mlx-audio's tag
            queries.append({'filter': 'mlx', 'pipeline_tag': 'automatic-speech-recognition'})
            queries.append({'filter': 'speech-to-text', 'library': 'mlx-audio'})
        for query in queries:
            query.update({'sort': 'downloads', 'direction': '-1', 'limit': str(max(10, min(int(limit), 100)))})
            if text:
                query['search'] = text
            for info in _get_json(hub + '/api/models?' + urllib.parse.urlencode(query)) or []:
                entry = _entry(info) if isinstance(info, dict) else None
                if entry and entry['kind'] == one and entry['id'] not in seen:
                    seen.add(entry['id'])
                    found.append(entry)
    found.sort(key=lambda entry: -entry['downloads'])
    return found[:max(1, int(limit))]


def model_info(repo: str, hub: str = HUB) -> dict:
    """One model with its files: {id, repo, name, owner, kind, downloads, gated, bytes, files: [(name, bytes)]}."""
    info = _get_json(hub + '/api/models/' + urllib.parse.quote(str(repo), safe='/') + '?blobs=true')
    if not isinstance(info, dict):
        raise HubError('failed', 'unreadable answer')
    entry = _entry(info) or {'id': repo, 'repo': repo, 'name': repo.split('/')[-1], 'owner': repo.split('/')[0],
                             'kind': '', 'downloads': int(info.get('downloads') or 0), 'likes': 0,
                             'gated': bool(info.get('gated')) and info.get('gated') != 'false', 'updated': ''}
    files = [(str(item.get('rfilename') or ''), int(item.get('size') or 0)) for item in info.get('siblings') or []
             if isinstance(item, dict)]
    files = [(name, size) for name, size in files if name and not _SKIP_FILE.search(name)]
    entry['files'] = files
    entry['bytes'] = sum(size for _name, size in files)
    return entry


def has_model_files(files) -> bool:
    """Can a model with these files [(name, bytes)] be run here at all? It needs its weights and a
    config.json at the top (a model in another format, or with its files in sub-folders, has not)."""
    names = [name for name, _size in files or []]
    return 'config.json' in names and any(_WEIGHTS.search(name) and '/' not in name for name in names)


def _family_of(config: dict) -> str:
    """The kind of model a config.json describes ('whisper', 'qwen3_asr', 'qwen3' …; '' = not said)."""
    family = str(config.get('model_type', '') or '')
    if not family and {'n_mels', 'n_vocab', 'n_audio_state'} <= set(config):
        family = 'whisper'              # mlx-whisper's own layout does not name itself
    return family


def memory_needed_bytes(model_bytes: int) -> int:
    """About what a model takes while it runs: its files, and a fifth more for the work."""
    return int(int(model_bytes or 0) * 1.2)


class ModelStore:
    """The models on disk: <root>/models/<folder>/… with a broccoli_model.json saying what each is;
    downloads being made in <root>/downloads/<folder>/ (kept when one stops: the next start goes on)."""

    def __init__(self, root: str, hub: str = HUB, verify=None):
        self.root = str(root)
        self.hub = hub
        # verify(entry, folder): run once on a model whose files have all arrived, before it counts
        # as "here" — it raises HubError('cannot_run', why) when the model cannot be run
        self.verify = verify
        self._lock = threading.Lock()
        self._downloads = {}        # id → {'cancel', 'done', 'total', 'state', 'error', 'entry'}

    # ── what is here ──
    def model_dir(self, model_id: str) -> str:
        return os.path.join(self.root, 'models', folder_name(model_id))

    def manifest(self, model_id: str) -> dict:
        try:
            with open(os.path.join(self.model_dir(model_id), MANIFEST), encoding='utf-8') as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) and data.get('id') == model_id else {}

    def is_installed(self, model_id: str) -> bool:
        manifest = self.manifest(model_id)
        if not manifest:
            return False
        folder = self.model_dir(model_id)
        return all(os.path.exists(os.path.join(folder, name)) for name in manifest.get('files') or [])

    def entry(self, model_id: str) -> dict | None:
        """What is known of a model: a preset, or one that was downloaded; None = neither."""
        found = preset(model_id)
        if found is not None:
            return dict(found)
        manifest = self.manifest(model_id)
        return dict(manifest) if manifest else None

    def installed(self, kind: str = '') -> list:
        """The downloaded models (their manifests), presets first, then by name."""
        found = []
        folder = os.path.join(self.root, 'models')
        try:
            names = sorted(os.listdir(folder))
        except OSError:
            names = []
        for name in names:
            try:
                with open(os.path.join(folder, name, MANIFEST), encoding='utf-8') as handle:
                    manifest = json.load(handle)
            except (OSError, ValueError):
                continue
            if isinstance(manifest, dict) and manifest.get('id') and (not kind or manifest.get('kind') == kind) \
                    and self.is_installed(manifest['id']):
                found.append(manifest)
        order = {entry['id']: index for index, entry in enumerate(PRESETS)}
        found.sort(key=lambda item: (order.get(item['id'], len(order)), str(item.get('name', '')).lower()))
        return found

    def delete(self, model_id: str) -> None:
        self.cancel_download(model_id)
        shutil.rmtree(self.model_dir(model_id), ignore_errors=True)
        shutil.rmtree(self._staging(model_id), ignore_errors=True)

    # ── downloading ──
    def _staging(self, model_id: str) -> str:
        return os.path.join(self.root, 'downloads', folder_name(model_id))

    def download_state(self, model_id: str) -> dict:
        """{'state': 'idle' | 'downloading' | 'failed', 'done', 'total', 'error': a HubError code,
        'detail': the reason in the runtime's own words, 'checking': the files are here and the
        model is being run once}"""
        with self._lock:
            job = self._downloads.get(model_id)
            if job is None:
                return {'state': 'idle', 'done': 0, 'total': 0, 'error': '', 'detail': '', 'checking': False}
            return {key: job[key] for key in ('state', 'done', 'total', 'error', 'detail', 'checking')}

    def downloading(self) -> list:
        """The entries of the downloads going on or failed (for the list of the page)."""
        with self._lock:
            return [dict(job['entry'], state=job['state']) for job in self._downloads.values()]

    def cancel_download(self, model_id: str) -> None:
        with self._lock:
            job = self._downloads.get(model_id)
        if job is not None:
            job['cancel'].set()

    def forget_failed(self, model_id: str) -> None:
        with self._lock:
            job = self._downloads.get(model_id)
            if job is not None and job['state'] == 'failed':
                del self._downloads[model_id]

    def start_download(self, model_id: str, on_change=None, entry: dict | None = None) -> bool:
        """Starts (or goes on with) a download on a thread of its own; on_change(model_id) is called
        from that thread whenever download_state() has news. `entry`: what search() gave for a model
        that is not a preset ({id, repo, name, kind}). False = unknown, installed, or already going."""
        known = preset(model_id) or (entry if isinstance(entry, dict) and entry.get('id') == model_id else None)
        if known is None or not known.get('repo') or known.get('kind') not in KINDS or self.is_installed(model_id):
            return False
        with self._lock:
            job = self._downloads.get(model_id)
            if job is not None and job['state'] == 'downloading':
                return False
            job = self._downloads[model_id] = {'cancel': threading.Event(), 'done': 0, 'total': int(known.get('bytes') or 0),
                                               'state': 'downloading', 'error': '', 'detail': '', 'checking': False,
                                               'entry': dict(known)}
        tell = (lambda: on_change(model_id)) if on_change else (lambda: None)

        def work():
            try:
                self._download(dict(known), job, tell)
                with self._lock:
                    self._downloads.pop(model_id, None)
            except DownloadCancelled:
                with self._lock:
                    self._downloads.pop(model_id, None)     # what is there stays: the next start goes on from it
            except HubError as error:
                job['state'], job['error'], job['detail'] = 'failed', error.code, str(error.detail or '')[:400]
            except Exception as error:      # noqa: BLE001
                job['state'], job['error'], job['detail'] = 'failed', 'failed', str(error)[:400]
            job['checking'] = False
            tell()
        threading.Thread(target=work, name='model-download-' + folder_name(model_id), daemon=True).start()
        return True

    def _download(self, entry: dict, job: dict, tell) -> None:
        info = model_info(entry['repo'], hub=self.hub)
        if info.get('gated'):
            raise HubError('needs_sign_in', entry['repo'])
        files = info.get('files') or []
        if not has_model_files(files):
            raise HubError('not_mlx', entry['repo'])
        staging = self._staging(entry['id'])
        os.makedirs(staging, exist_ok=True)
        job['total'] = sum(size for _name, size in files)

        def have(name: str, size: int) -> int:
            path = os.path.join(staging, name)
            return min(os.path.getsize(path), size) if os.path.exists(path) else 0
        job['done'] = sum(have(name, size) for name, size in files)
        tell()
        last = [time.monotonic()]
        for name, size in files:
            self._fetch(entry['repo'], name, size, staging, job, tell, last)
        if job['cancel'].is_set():
            raise DownloadCancelled()
        try:
            with open(os.path.join(staging, 'config.json'), encoding='utf-8') as handle:
                config = json.load(handle)
        except (OSError, ValueError):
            config = {}
        family = _family_of(config if isinstance(config, dict) else {})
        names = [name for name, _size in files]
        if family == 'whisper' and 'preprocessor_config.json' not in names:
            # mlx-whisper's own layout: the processor's files come from OpenAI's model of the same vocabulary
            source = _WHISPER_PROCESSOR_SOURCE.get(int(config.get('n_vocab') or 0), '')
            extra = [(name, size) for name, size in (model_info(source, hub=self.hub).get('files') or [])
                     if name in _WHISPER_PROCESSOR_FILES and name not in names] if source else []
            job['total'] += sum(size for _name, size in extra)
            job['done'] += sum(have(name, size) for name, size in extra)
            for name, size in extra:
                self._fetch(source, name, size, staging, job, tell, last)
            names += [name for name, _size in extra]
        if job['cancel'].is_set():
            raise DownloadCancelled()
        known = dict(entry, family=family,
                     language=str(entry.get('language') or ('given' if 'whisper' in family.lower() else 'auto')))
        if self.verify is not None:
            job['checking'] = True
            tell()
            try:
                self.verify(dict(known), staging)        # HubError('cannot_run', why) = not counted as here
            finally:
                job['checking'] = False
            if job['cancel'].is_set():
                raise DownloadCancelled()
        manifest = {'id': entry['id'], 'repo': entry['repo'], 'name': str(entry.get('name') or entry['repo'].split('/')[-1]),
                    'kind': entry['kind'], 'language': known['language'],
                    'family': family, 'bytes': job['total'], 'files': names,
                    'owner': entry['repo'].split('/')[0], 'downloaded': time.strftime('%Y-%m-%d')}
        with open(os.path.join(staging, MANIFEST), 'w', encoding='utf-8') as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=1)
        target = self.model_dir(entry['id'])
        shutil.rmtree(target, ignore_errors=True)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.replace(staging, target)

    def _fetch(self, repo: str, name: str, size: int, staging: str, job: dict, tell, last: list) -> None:
        """One file of a model into the staging folder, going on from what is there already."""
        if job['cancel'].is_set():
            raise DownloadCancelled()
        path = os.path.join(staging, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        got = os.path.getsize(path) if os.path.exists(path) else 0
        if got > size:                  # not this file (another version of the model): from the start
            os.remove(path)
            job['done'] -= size
            got = 0
        if got == size and size:
            return
        request = urllib.request.Request(
            self.hub + '/' + repo + '/resolve/main/' + urllib.parse.quote(name, safe='/'),
            headers={'User-Agent': USER_AGENT})
        if got:
            request.add_header('Range', f'bytes={got}-')
        try:
            response = urllib.request.urlopen(request, timeout=60)
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise HubError('needs_sign_in', repo)
            if error.code == 416:       # what is there already is the whole file
                return
            raise HubError('failed', f'{name}: {error}')
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            raise HubError('offline', str(error))
        resumed = response.status == 206
        if got and not resumed:         # the whole file is sent again
            job['done'] -= got
            got = 0
        with response, open(path, 'ab' if resumed else 'wb') as out:
            while True:
                if job['cancel'].is_set():
                    raise DownloadCancelled()
                try:
                    block = response.read(256 * 1024)
                except (OSError, TimeoutError) as error:
                    raise HubError('offline', str(error))
                if not block:
                    break
                out.write(block)
                job['done'] += len(block)
                if time.monotonic() - last[0] >= 0.3:
                    last[0] = time.monotonic()
                    tell()
        if size and os.path.getsize(path) != size:
            raise HubError('failed', f'{name}: the download ended early. Start it again to go on.')
