"""The MLX runtime, as Broccoli sees it — 2026-12-05.

MLX models (speech-to-text, chat, the voice detector, the noise remover) never run inside Broccoli:
they run in processes of their own (local_mlx_worker.py), started with the runtime's own Python, so
neither a long answer nor the runtime's libraries can get in the way of the window. This module
finds the runtime, starts those processes when something first needs them, talks to them, and ends
them — nothing else.

    runtime_command()   how the worker is started on this Mac ([] = this copy has no runtime)
    SpeechWorker        speech-to-text, voice detector, noise remover (one process, kept while in use)
    ChatServer          mlx-lm's OpenAI-shaped server (one process; ended after `idle_seconds` unused,
                        which gives the model's memory back)

No Qt and nothing of Broccoli's main file in here.
"""
from __future__ import annotations

import http.client
import json
import os
import platform
import secrets
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import quote

RUNTIME_FOLDER = 'mlx_runtime'
WORKER_SCRIPT = 'local_mlx_worker.py'
WORKER_EXECUTABLE = 'BroccoliLocalModels'       # the packaged worker: a small app of its own inside Broccoli's
# (2026-12-06, packaging: Contents/Helpers/BroccoliLocalModels.app — it is built from the MLX runtime's own
# Python, so its libraries (numpy, transformers …) live beside it and never mix with Broccoli's)
WORKER_APP = WORKER_EXECUTABLE + '.app'
HOST = '127.0.0.1'
START_SECONDS = 60.0
_HERE = os.path.dirname(os.path.abspath(__file__))


class RuntimeMissing(Exception):
    """This copy of Broccoli cannot run MLX models (see runtime_problem())."""


class WorkerError(Exception):
    """The worker answered with an error, or could not be reached."""

    def __init__(self, message: str, status: int = 0):
        super().__init__(message)
        self.status = int(status)


def is_apple_silicon() -> bool:
    return sys.platform == 'darwin' and platform.machine() == 'arm64'


def runtime_command() -> list:
    """The command that starts a worker (the role and the rest are added to it); [] = none here.
    BROCCOLI_MLX_PYTHON names a Python by hand; the packaged app has the worker as a program of
    its own (packaged_worker_path()); run from source it is mlx_runtime/env beside this file
    (mlx_runtime/build.sh makes it)."""
    if not is_apple_silicon():
        return []
    named = os.environ.get('BROCCOLI_MLX_PYTHON', '').strip()
    if named and os.path.isfile(named):
        return [named, os.path.join(_HERE, WORKER_SCRIPT)]
    if getattr(sys, 'frozen', False):
        packaged = packaged_worker_path()
        return [packaged] if os.path.isfile(packaged) else []
    python = os.path.join(_HERE, RUNTIME_FOLDER, 'env', 'bin', 'python')
    script = os.path.join(_HERE, WORKER_SCRIPT)
    return [python, script] if os.path.isfile(python) and os.path.isfile(script) else []


def packaged_worker_path(executable: str = '') -> str:
    """Where the packaged app keeps the worker: <Broccoli.app>/Contents/Helpers/BroccoliLocalModels.app/
    Contents/MacOS/BroccoliLocalModels (`executable`: Broccoli's own, Contents/MacOS/Broccoli)."""
    contents = os.path.dirname(os.path.dirname(os.path.abspath(executable or sys.executable)))
    return os.path.join(contents, 'Helpers', WORKER_APP, 'Contents', 'MacOS', WORKER_EXECUTABLE)


def runtime_available() -> bool:
    return bool(runtime_command())


def runtime_problem() -> str:
    """'' = MLX models can run here; 'not_apple_silicon' | 'not_installed'."""
    if not is_apple_silicon():
        return 'not_apple_silicon'
    return '' if runtime_command() else 'not_installed'


def physical_memory_bytes() -> int:
    try:
        return int(os.sysconf('SC_PAGE_SIZE')) * int(os.sysconf('SC_PHYS_PAGES'))
    except (ValueError, OSError, AttributeError):
        return 0


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((HOST, 0))
        return int(probe.getsockname()[1])


class _Process:
    """One worker process: started when first needed, found again when it died."""

    role = ''

    def __init__(self, extra_arguments=None, command=None):
        self._command = command                     # (tests) the command instead of runtime_command()
        self._extra = extra_arguments or (lambda: [])
        self._lock = threading.RLock()
        self._process = None
        self.port = 0
        self.key = ''
        self.used = time.monotonic()

    def alive(self) -> bool:
        process = self._process
        return process is not None and process.poll() is None

    def _reachable(self) -> bool:
        try:
            connection = http.client.HTTPConnection(HOST, self.port, timeout=3)
            connection.request('GET', self._probe_path(), headers={'Authorization': 'Bearer ' + self.key})
            answered = connection.getresponse().status < 500
            connection.close()
            return answered
        except (OSError, http.client.HTTPException):
            return False

    def _probe_path(self) -> str:
        return '/health'

    def ensure(self) -> None:
        """Running and answering when this returns; RuntimeMissing / WorkerError otherwise."""
        with self._lock:
            self.used = time.monotonic()
            if self.alive():
                return
            command = list(self._command or runtime_command())
            if not command:
                raise RuntimeMissing(runtime_problem() or 'not_installed')
            self.port, self.key = _free_port(), secrets.token_urlsafe(24)
            environment = dict(os.environ, BROCCOLI_LOCAL_KEY=self.key, HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                               TOKENIZERS_PARALLELISM='false')
            arguments = command + ['--role', self.role, '--port', str(self.port), '--parent', str(os.getpid())] \
                + [str(item) for item in self._extra()]
            self._process = subprocess.Popen(arguments, env=environment, stdin=subprocess.DEVNULL,
                                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            deadline = time.monotonic() + START_SECONDS
            while time.monotonic() < deadline:
                if self._process.poll() is not None:
                    self._process = None
                    raise WorkerError('The MLX runtime could not be started.')
                if self._reachable():
                    self._started()
                    return
                time.sleep(0.15)
            self.stop()
            raise WorkerError('The MLX runtime did not answer in time.')

    def _started(self) -> None:
        pass

    def stop(self) -> None:
        with self._lock:
            process, self._process = self._process, None
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


class SpeechWorker(_Process):
    """Speech-to-text, the voice detector and the noise remover. Sound goes over as float32 at
    16 kHz. Each thread keeps its own connection (a listening asks about 30 times a second)."""

    role = 'speech'

    def __init__(self, command=None):
        super().__init__(None, command)
        self._local = threading.local()

    def _call(self, route: str, query: dict | None = None, body: bytes = b'', timeout: float = 600.0):
        self.ensure()
        path = route + ('?' + '&'.join('%s=%s' % (key, quote(str(value), safe='')) for key, value in query.items())
                        if query else '')
        for attempt in (0, 1):
            connection = getattr(self._local, 'connection', None)
            if connection is None or getattr(self._local, 'port', 0) != self.port:
                connection = self._local.connection = http.client.HTTPConnection(HOST, self.port, timeout=timeout)
                self._local.port = self.port
            try:
                connection.request('POST', path, body=body, headers={
                    'Authorization': 'Bearer ' + self.key, 'Content-Length': str(len(body)),
                    'Content-Type': 'application/octet-stream'})
                response = connection.getresponse()
                data = response.read()
            except (OSError, http.client.HTTPException) as error:
                self._local.connection = None
                if attempt == 0:
                    self.ensure()       # it may have died: started again, asked once more
                    continue
                raise WorkerError('The MLX runtime could not be reached: %s' % error)
            if response.status == 404:
                raise LookupError(_error_text(data))
            if response.status != 200:
                raise WorkerError(_error_text(data), response.status)
            return data, str(response.getheader('Content-Type', '') or '')
        raise WorkerError('The MLX runtime could not be reached.')

    def _json(self, route: str, query: dict | None = None, body: bytes = b'', timeout: float = 600.0) -> dict:
        data, _kind = self._call(route, query, body, timeout)
        try:
            return json.loads(data.decode('utf-8'))
        except ValueError:
            raise WorkerError('The MLX runtime gave an unreadable answer.')

    @staticmethod
    def _bytes(samples) -> bytes:
        import numpy as np
        return np.asarray(samples, dtype='<f4').tobytes()

    @staticmethod
    def _sound(data: bytes):
        import numpy as np
        return np.frombuffer(data[:len(data) - len(data) % 4], dtype='<f4').astype('float32')

    # ── speech-to-text ──
    def recognize(self, folder: str, samples, language: str = '') -> str:
        return str(self._json('/recognize', {'model': folder, 'language': language or ''}, self._bytes(samples)).get('text', '') or '')

    def warm(self, folder: str) -> None:
        self._json('/warm', {'model': folder})

    def try_model(self, folder: str, language: str = '') -> None:
        """A model that has just been downloaded is loaded and run once (WorkerError = it cannot run)."""
        self._json('/try', {'model': folder, 'language': language or ''})

    def unload(self, folder: str = '') -> None:
        if self.alive():
            try:
                self._json('/unload', {'model': folder or ''}, timeout=30.0)
            except (WorkerError, LookupError):
                pass

    # ── the voice detector ──
    # (the folder of the small model — Broccoli ships it — goes with the request)
    def vad_open(self, min_silence: float, model: str) -> int:
        return int(self._json('/vad/open', {'min_silence': min_silence, 'model': model})['id'])

    def vad_feed(self, ident: int, samples) -> bool:
        return bool(self._json('/vad/feed', {'id': ident}, self._bytes(samples), timeout=30.0).get('speaking'))

    def vad_cut(self, samples, min_silence: float, model: str) -> list:
        return [(int(a), int(b)) for a, b in self._json('/vad/cut', {'min_silence': min_silence, 'model': model},
                                                        self._bytes(samples)).get('pieces') or []]

    # ── the noise remover ──
    def denoise_open(self, model: str) -> int:
        return int(self._json('/denoise/open', {'model': model})['id'])

    def denoise_feed(self, ident: int, samples, last: bool = False):
        data, _kind = self._call('/denoise/feed', {'id': ident, 'last': '1' if last else '0'}, self._bytes(samples), timeout=60.0)
        return self._sound(data)

    def denoise_whole(self, samples, model: str):
        data, _kind = self._call('/denoise/whole', {'model': model}, self._bytes(samples))
        return self._sound(data)

    def close(self, ident: int) -> None:
        if self.alive():
            try:
                self._json('/close', {'id': ident}, timeout=10.0)
            except (WorkerError, LookupError):
                pass


class ChatServer(_Process):
    """mlx-lm's server for the chat models. A request names the model by its folder; the server
    loads it then (one model at a time). Not asked for `idle_seconds`: the process is ended — a chat
    model holds several gigabytes for as long as it lives."""

    role = 'chat'

    def __init__(self, idle_seconds: float = 600.0, command=None):
        super().__init__(None, command)
        self.idle_seconds = float(idle_seconds)
        self._busy = 0
        self._watch = None

    def _probe_path(self) -> str:
        return '/v1/models'

    def _started(self) -> None:
        if self._watch is None or not self._watch.is_alive():
            self._watch = threading.Thread(target=self._end_when_idle, name='mlx-chat-idle', daemon=True)
            self._watch.start()

    def _end_when_idle(self):
        while self.alive():
            time.sleep(5.0)
            with self._lock:
                if self._busy <= 0 and time.monotonic() - self.used > self.idle_seconds:
                    self.stop()
                    return

    def open_request(self, body: bytes, timeout: float = 3600.0):
        """POST /v1/chat/completions → (connection, response); the caller reads the response and
        calls done(connection) when it has finished (or given up)."""
        self.ensure()
        with self._lock:
            self._busy += 1
        try:
            connection = http.client.HTTPConnection(HOST, self.port, timeout=timeout)
            connection.request('POST', '/v1/chat/completions', body=body, headers={
                'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json',
                'Content-Length': str(len(body))})
            return connection, connection.getresponse()
        except (OSError, http.client.HTTPException) as error:
            with self._lock:
                self._busy -= 1
            raise WorkerError('The MLX runtime could not be reached: %s' % error)

    def done(self, connection) -> None:
        try:
            connection.close()
        except Exception:
            pass
        with self._lock:
            self._busy = max(0, self._busy - 1)
            self.used = time.monotonic()

    def busy(self) -> bool:
        with self._lock:
            return self._busy > 0

    def try_model(self, folder: str, timeout: float = 900.0) -> bool:
        """A chat model that has just been downloaded is loaded and asked for one word (WorkerError
        = it cannot run). Not done while an answer is being written — the server holds one model at
        a time, and loading another would take the answer's away: False = not tried. Afterwards the
        process is ended when nothing else uses it (the model's memory is given back)."""
        if self.busy():
            return False
        body = json.dumps({'model': folder, 'messages': [{'role': 'user', 'content': 'Hi'}], 'max_tokens': 1}).encode('utf-8')
        connection, response = self.open_request(body, timeout=timeout)
        try:
            data = response.read()
            if response.status != 200:
                raise WorkerError(_error_text(data), response.status)
        except (OSError, http.client.HTTPException) as error:
            raise WorkerError('The MLX runtime gave no answer: %s' % error)
        finally:
            self.done(connection)
            if not self.busy():
                self.stop()
        return True


def _error_text(data: bytes) -> str:
    try:
        return str(json.loads(data.decode('utf-8')).get('error', '') or '')[:400] or 'The MLX runtime failed.'
    except (ValueError, AttributeError):
        return 'The MLX runtime failed.'
