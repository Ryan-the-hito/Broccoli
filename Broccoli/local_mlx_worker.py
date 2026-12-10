#!/usr/bin/env python3
"""The process that runs MLX models for Broccoli — 2026-12-05.

Broccoli itself never imports MLX: a model is run here, in a process of its own, started with the
Python of the MLX runtime (mlx_runtime/env, or the packaged worker). So a long recognition or a
chat answer can never hold up Broccoli's window, and the runtime's libraries (their own versions of
transformers, numpy …) cannot collide with Broccoli's.

    local_mlx_worker.py --role speech --port P --parent PID
        speech-to-text, the voice detector (Silero VAD) and the noise remover (DeepFilterNet):
        a small HTTP service on 127.0.0.1, sound as float32 at 16 kHz in the request bodies
        (/recognize, /warm, /try, /unload, /vad/…, /denoise/…, /close)
    local_mlx_worker.py --role chat --port P --parent PID
        mlx-lm's own OpenAI-shaped server (a model is loaded when a request names its folder)

The key every request must carry (Authorization: Bearer …) comes in BROCCOLI_LOCAL_KEY, never on
the command line. The process ends by itself when the parent (Broccoli) is gone.
"""
import argparse
import inspect
import json
import os
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SAMPLE_RATE = 16000
VAD_WINDOW = 512
VAD_THRESHOLD = 0.5
DENOISE_RATE = 48000
KEY = os.environ.get('BROCCOLI_LOCAL_KEY', '')


def watch_parent(parent: int):
    """Ends this process when Broccoli is gone (a model here can hold gigabytes)."""
    def loop():
        while True:
            time.sleep(2.0)
            try:
                os.kill(parent, 0)
            except OSError:
                os._exit(0)
            if os.getppid() == 1:
                os._exit(0)
    if parent > 0:
        threading.Thread(target=loop, name='parent-watch', daemon=True).start()


# ── chat: mlx-lm's server, behind the key ─────────────────────────────────────────────────────
def run_chat(port: int):
    import mlx_lm.server as server

    def guarded(method):
        def inner(self):
            given = str(self.headers.get('Authorization', '') or '')
            if not (KEY and given.startswith('Bearer ') and secrets.compare_digest(given[7:].strip(), KEY)):
                self.send_response(401)
                self.send_header('Content-Length', '0')
                self.end_headers()
                return None
            return method(self)
        return inner

    server.APIHandler.do_POST = guarded(server.APIHandler.do_POST)
    server.APIHandler.do_GET = guarded(server.APIHandler.do_GET)
    sys.argv = ['mlx_lm.server', '--host', '127.0.0.1', '--port', str(int(port)), '--log-level', 'WARNING']
    server.main()


# ── speech ────────────────────────────────────────────────────────────────────────────────────
class Speech:
    """The speech models, the voice detector and the noise remover. Everything that touches MLX is
    done under one lock (MLX is not made for several threads at once)."""

    def __init__(self, idle_seconds: float):
        self.idle_seconds = float(idle_seconds)
        self.lock = threading.RLock()
        self.models = {}            # folder → [model, kind, last used, the form of sound it takes]
        self.vad_models = {}        # folder → the voice detector's model
        self.denoise_models = {}    # folder → the noise remover's
        self.sessions = {}          # id → a voice-detector or noise-remover session
        self.next_id = 0
        threading.Thread(target=self._drop_idle, name='idle-models', daemon=True).start()

    # ── speech-to-text ──
    def _model(self, folder: str):
        item = self.models.get(folder)
        if item is None:
            if not os.path.isdir(folder):
                raise LookupError('no such model folder: ' + folder)
            from mlx_audio.stt import load
            model = load(folder)
            kind = ''
            try:
                with open(os.path.join(folder, 'config.json'), encoding='utf-8') as handle:
                    kind = str(json.load(handle).get('model_type', '') or '')
            except (OSError, ValueError):
                pass
            item = self.models[folder] = [model, kind.lower(), time.monotonic(), '']
        item[2] = time.monotonic()
        return item[0], item[1]

    def recognize(self, folder: str, samples, language: str = '') -> str:
        import numpy as np
        with self.lock:
            model, kind = self._model(folder)
            accepted = inspect.signature(model.generate).parameters
            options = {}
            language = str(language or '').lower().split('-')[0]
            if 'whisper' in kind:
                # Whisper is told the language (it guesses badly from a few words); the others hear it
                if language and 'language' in accepted:
                    options['language'] = language
            if 'use_itn' in accepted:
                options['use_itn'] = True       # SenseVoice: with punctuation and numbers as written
            if 'verbose' in accepted:
                options['verbose'] = False
            out = self._generate(folder, model, np.asarray(samples, dtype='float32'), options)
            if isinstance(out, (list, tuple)):
                out = out[0] if out else None
            text = getattr(out, 'text', out if isinstance(out, str) else '')
            return str(text or '').strip()

    def _generate(self, folder: str, model, samples, options: dict):
        """The families of speech models do not agree on the form of the sound they take: most take
        plain numbers, some only the runtime's own arrays (Parakeet), a few only a sound file. The
        forms are tried in that order the first time; the one that worked is remembered with the
        model. (When none works, the first form's error is the one told: it is the usual form.)"""
        import mlx.core as mx
        item = self.models[folder]
        forms = [item[3]] if item[3] else ['numbers', 'array', 'file']
        first_error = None
        for form in forms:
            path = ''
            try:
                if form == 'numbers':
                    sound = samples
                elif form == 'array':
                    sound = mx.array(samples)
                else:
                    path = _wave_file(samples)
                    sound = path
                out = model.generate(sound, **options)
                item[3] = form
                return out
            except Exception as error:      # noqa: BLE001
                first_error = first_error or error
            finally:
                if path:
                    try:
                        os.remove(path)
                    except OSError:
                        pass
        raise first_error

    def try_model(self, folder: str, language: str = '') -> None:
        """A model that has just been downloaded: loaded and run once on a second of near-silence,
        then let go. Anything that goes wrong is raised (the download is then not counted as done)."""
        import numpy as np
        quiet = (np.random.default_rng(1).standard_normal(SAMPLE_RATE) * 0.0005).astype('float32')
        try:
            self.recognize(folder, quiet, language)
        finally:
            self.unload(folder)

    def warm(self, folder: str) -> None:
        """Loads the model and runs it once on silence: the first real sentence is not kept waiting."""
        import numpy as np
        try:
            self.recognize(folder, np.zeros(SAMPLE_RATE, dtype='float32'))
        except LookupError:
            raise
        except Exception:
            pass

    def unload(self, folder: str = '') -> None:
        with self.lock:
            for key in [key for key in self.models if not folder or key == folder]:
                del self.models[key]
            self._free()

    def _free(self):
        try:
            import mlx.core as mx
            mx.clear_cache()
        except Exception:
            pass

    def _drop_idle(self):
        while True:
            time.sleep(30.0)
            now = time.monotonic()
            with self.lock:
                old = [key for key, item in self.models.items() if now - item[2] > self.idle_seconds]
                for key in old:
                    del self.models[key]
                for key in [key for key, item in self.sessions.items() if now - item['used'] > 3600]:
                    del self.sessions[key]
                if old:
                    self._free()

    def loaded(self) -> list:
        with self.lock:
            return sorted(self.models)

    # ── the voice detector ──
    def _vad(self, folder: str):
        if folder not in self.vad_models:
            if not os.path.isdir(folder):
                raise LookupError('no such model folder: ' + folder)
            from mlx_audio.vad import load
            self.vad_models[folder] = load(folder)
        return self.vad_models[folder]

    def _new(self, session: dict) -> int:
        self.next_id += 1
        session['used'] = time.monotonic()
        self.sessions[self.next_id] = session
        return self.next_id

    def _session(self, ident: int, kind: str) -> dict:
        session = self.sessions.get(int(ident))
        if session is None or session.get('kind') != kind:
            raise LookupError('no such session')
        session['used'] = time.monotonic()
        return session

    def vad_open(self, min_silence: float, folder: str) -> int:
        import numpy as np
        with self.lock:
            return self._new({'kind': 'vad', 'model': self._vad(folder), 'state': None, 'pending': np.zeros(0, dtype='float32'),
                              'triggered': False, 'start': 0, 'end': 0, 'at': 0,
                              'min_silence': int(float(min_silence) * SAMPLE_RATE),
                              'min_speech': int(0.1 * SAMPLE_RATE)})

    def vad_feed(self, ident: int, samples) -> bool:
        """The next sound of a listening → is someone speaking now? (The rule the former detector
        had: speech begins once the model has been sure for 0.1 s, and ends once it has been unsure
        for `min_silence`.)"""
        import numpy as np
        with self.lock:
            session = self._session(ident, 'vad')
            model = session['model']
            pending = np.concatenate([session['pending'], np.asarray(samples, dtype='float32')])
            while len(pending) >= VAD_WINDOW:
                probability, session['state'] = model.feed(pending[:VAD_WINDOW], session['state'], sample_rate=SAMPLE_RATE)
                pending = pending[VAD_WINDOW:]
                self._vad_step(session, float(np.asarray(probability).reshape(-1)[0]))
            session['pending'] = pending
            return bool(session['triggered'])

    @staticmethod
    def _vad_step(session: dict, probability: float) -> None:
        session['at'] += VAD_WINDOW
        at = session['at']
        if probability > VAD_THRESHOLD:
            session['end'] = 0
            if not session['start']:
                session['start'] = at
            if not session['triggered'] and at - session['start'] >= session['min_speech']:
                session['triggered'] = True
        elif probability < VAD_THRESHOLD - 0.15:
            if session['triggered']:
                if not session['end']:
                    session['end'] = at
                if at - session['end'] >= session['min_silence']:
                    session['triggered'] = False
                    session['start'] = session['end'] = 0
            else:
                session['start'] = 0

    def vad_cut(self, samples, min_silence: float, folder: str) -> list:
        """A whole recording → [[start, end]] in samples: where there is a voice."""
        import numpy as np
        with self.lock:
            found = self._vad(folder).get_speech_timestamps(
                np.asarray(samples, dtype='float32'), sample_rate=SAMPLE_RATE, threshold=VAD_THRESHOLD,
                min_speech_duration_ms=100, min_silence_duration_ms=int(float(min_silence) * 1000), speech_pad_ms=0)
            return [[int(item['start']), int(item['end'])] for item in found]

    # ── the noise remover (it works at 48 kHz: the sound is brought up to it and back) ──
    def _denoiser(self, folder: str):
        if folder not in self.denoise_models:
            if not os.path.isdir(folder):
                raise LookupError('no such model folder: ' + folder)
            from mlx_audio.sts.models.deepfilternet.model import DeepFilterNetModel
            self.denoise_models[folder] = DeepFilterNetModel.from_pretrained(folder, subfolder=None)
        return self.denoise_models[folder]

    def denoise_open(self, folder: str) -> int:
        with self.lock:
            return self._new({'kind': 'denoise', 'streamer': self._denoiser(folder).create_streamer(),
                              'last': 0.0, 'tail': None})

    def denoise_feed(self, ident: int, samples, last: bool = False):
        import numpy as np
        with self.lock:
            session = self._session(ident, 'denoise')
            samples = np.asarray(samples, dtype='float32')
            up = _up3(samples, session)
            out = session['streamer'].process_chunk(up, is_last=bool(last))
            return _down3(np.asarray(out, dtype='float32'), session)

    def denoise_whole(self, samples, folder: str):
        import numpy as np
        from scipy.signal import resample_poly
        with self.lock:
            samples = np.asarray(samples, dtype='float32')
            if not len(samples):
                return samples
            # through the streamer, a second at a time: its all-at-once way took 30 s for 6 s of
            # sound on the Mac this was measured on (2026-12-05), the streamer 1.5 s
            up = resample_poly(samples, 3, 1).astype('float32')
            streamer = self._denoiser(folder).create_streamer()
            pieces = [streamer.process_chunk(up[start:start + DENOISE_RATE]) for start in range(0, len(up), DENOISE_RATE)]
            pieces.append(streamer.flush())
            clean = np.concatenate([np.asarray(piece, dtype='float32') for piece in pieces if len(piece)]) \
                if any(len(piece) for piece in pieces) else np.zeros(0, dtype='float32')
            back = resample_poly(clean, 1, 3).astype('float32') if len(clean) else clean
            if len(back) < len(samples):
                back = np.concatenate([back, np.zeros(len(samples) - len(back), dtype='float32')])
            return back[:len(samples)]

    def close(self, ident: int) -> None:
        with self.lock:
            self.sessions.pop(int(ident), None)


def _wave_file(samples) -> str:
    """The sound as a 16-bit WAVE file at 16 kHz in the temporary folder (for the models that only read files)."""
    import tempfile
    import wave

    import numpy as np
    handle, path = tempfile.mkstemp(prefix='broccoli_mlx_', suffix='.wav')
    os.close(handle)
    with wave.open(path, 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes((np.clip(np.asarray(samples, dtype='float32'), -1, 1) * 32767).astype('<i2').tobytes())
    return path


def _up3(samples, session: dict):
    """16 kHz → 48 kHz for a piece of a stream: straight lines between the samples (the last sample
    of the piece before is remembered, so the pieces join without a step)."""
    import numpy as np
    if not len(samples):
        return samples
    points = np.concatenate([[session['last']], samples]).astype('float32')
    session['last'] = float(samples[-1])
    steps = np.arange(1, 4, dtype='float32') / 3.0
    return (points[:-1, None] + (points[1:, None] - points[:-1, None]) * steps[None, :]).reshape(-1)


def _down3(samples, session: dict):
    """48 kHz → 16 kHz for a piece of a stream: the mean of every three samples."""
    import numpy as np
    if session['tail'] is not None and len(session['tail']):
        samples = np.concatenate([session['tail'], samples])
    usable = len(samples) - len(samples) % 3
    session['tail'] = samples[usable:]
    return samples[:usable].reshape(-1, 3).mean(axis=1).astype('float32') if usable else np.zeros(0, dtype='float32')


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'BroccoliMLX'

    def log_message(self, format, *args):
        pass

    def _send(self, status: int, body: bytes, kind: str = 'application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, data: dict):
        self._send(status, json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _sound(self, samples):
        import numpy as np
        self._send(200, np.asarray(samples, dtype='<f4').tobytes(), 'application/octet-stream')

    def _allowed(self) -> bool:
        given = str(self.headers.get('Authorization', '') or '')
        if KEY and given.startswith('Bearer ') and secrets.compare_digest(given[7:].strip(), KEY):
            return True
        self._json(401, {'error': 'wrong key'})
        return False

    def _samples(self):
        import numpy as np
        try:
            length = int(self.headers.get('Content-Length', '0') or 0)
        except ValueError:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b''
        return np.frombuffer(raw[:len(raw) - len(raw) % 4], dtype='<f4')

    def _query(self) -> dict:
        from urllib.parse import parse_qs, urlsplit
        return {key: values[-1] for key, values in parse_qs(urlsplit(self.path).query).items()}

    def do_GET(self):
        if not self._allowed():
            return
        if self.path.split('?', 1)[0] == '/health':
            self._json(200, {'ok': True, 'pid': os.getpid(), 'loaded': self.server.speech.loaded()})
        else:
            self._json(404, {'error': 'no such address'})

    def do_POST(self):
        if not self._allowed():
            return
        speech = self.server.speech
        route = self.path.split('?', 1)[0]
        query = self._query()
        samples = self._samples()
        try:
            if route == '/recognize':
                started = time.monotonic()
                text = speech.recognize(query.get('model', ''), samples, query.get('language', ''))
                self._json(200, {'text': text, 'seconds': round(time.monotonic() - started, 3)})
            elif route == '/warm':
                speech.warm(query.get('model', ''))
                self._json(200, {'ok': True})
            elif route == '/try':
                speech.try_model(query.get('model', ''), query.get('language', ''))
                self._json(200, {'ok': True})
            elif route == '/unload':
                speech.unload(query.get('model', ''))
                self._json(200, {'ok': True})
            elif route == '/vad/open':
                self._json(200, {'id': speech.vad_open(float(query.get('min_silence', 0.1) or 0.1), query.get('model', ''))})
            elif route == '/vad/feed':
                self._json(200, {'speaking': speech.vad_feed(int(query.get('id', 0)), samples)})
            elif route == '/vad/cut':
                self._json(200, {'pieces': speech.vad_cut(samples, float(query.get('min_silence', 0.6) or 0.6), query.get('model', ''))})
            elif route == '/denoise/open':
                self._json(200, {'id': speech.denoise_open(query.get('model', ''))})
            elif route == '/denoise/feed':
                self._sound(speech.denoise_feed(int(query.get('id', 0)), samples, query.get('last') == '1'))
            elif route == '/denoise/whole':
                self._sound(speech.denoise_whole(samples, query.get('model', '')))
            elif route == '/close':
                speech.close(int(query.get('id', 0)))
                self._json(200, {'ok': True})
            else:
                self._json(404, {'error': 'no such address'})
        except LookupError as error:
            self._json(404, {'error': str(error)})
        except Exception as error:     # noqa: BLE001 — the asker gets the reason, the process goes on
            self._json(500, {'error': '%s: %s' % (type(error).__name__, str(error)[:400])})


def run_speech(port: int, idle_seconds: float):
    server = ThreadingHTTPServer(('127.0.0.1', int(port)), Handler)
    server.daemon_threads = True
    server.speech = Speech(idle_seconds)
    server.serve_forever()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--role', choices=('speech', 'chat'), required=True)
    parser.add_argument('--port', type=int, required=True)
    parser.add_argument('--parent', type=int, default=0)
    parser.add_argument('--idle', type=float, default=600.0)
    args = parser.parse_args()
    if not KEY:
        print('BROCCOLI_LOCAL_KEY is not set', file=sys.stderr)
        sys.exit(2)
    watch_parent(args.parent)
    if args.role == 'chat':
        run_chat(args.port)
    else:
        run_speech(args.port, args.idle)


if __name__ == '__main__':
    main()
