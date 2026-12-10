"""The speech models Broccoli runs on this Mac — 2026-11-16, on MLX since 2026-12-05.

Plan: editor_handoff/PLAN_20261116_语音输入与本地模型.md (steps 4 and 6)

The speech models are MLX models (local_hub.py: the presets, and any speech model found by search);
they run in the MLX worker process (local_mlx.py), never inside Broccoli. Until 2026-12-05 they were
another format run by another library (sherpa-onnx) inside Broccoli; Ryan: "把现在的这个入口和架构去掉，
再重新加一个 MLX 版" — the voice detector and the noise remover moved over with them.

  SPEECH_MODELS    the preset speech models (the ids they always had)
  SpeechEngine     turns sound into text with a downloaded model; transcribes sound files
  SoundTreatment   what is done to the sound first: louder, noise taken out, where there is a voice
  LocalDictation   one listening: sound comes in as it is spoken, is cut into sentences at the
                   pauses, each sentence is recognized when it ends ("final") and, while it is
                   still being spoken, about once a second ("partial": text that may still change)

No Qt and nothing of Broccoli's main file in here. Everything slow runs on threads of its own, and
the models themselves in another process.
"""
from __future__ import annotations

import logging
import math
import os
import queue
import subprocess
import tempfile
import threading
import time

import local_hub
import local_mlx
from local_hub import DownloadCancelled, ModelStore  # noqa: F401  (the store of every local model)

SAMPLE_RATE = 16000
_LOG = logging.getLogger(__name__)

# The speech models the Local models page always lists, in its order (local_hub.PRESETS).
SPEECH_MODELS = tuple(entry for entry in local_hub.PRESETS if entry['kind'] == 'speech')
_BY_ID = {entry['id']: entry for entry in SPEECH_MODELS}
WHISPER_LANGUAGES = {'zh', 'en', 'ja', 'ko', 'fr', 'de', 'es', 'it', 'pt', 'ru', 'yue'}


def speech_model(model_id: str, store: ModelStore | None = None) -> dict | None:
    """A speech model by its id: a preset, or (with the store) one that was found and downloaded."""
    found = _BY_ID.get(str(model_id or ''))
    if found is None and store is not None:
        entry = store.entry(model_id)
        found = entry if entry and entry.get('kind') == 'speech' else None
    return found


def runtime_available() -> bool:
    """Can a downloaded model run on this Mac? (Apple silicon, and this copy has the MLX runtime.)"""
    return local_mlx.runtime_available()


_WORKER = {'object': None, 'lock': threading.Lock()}


def shared_worker():
    """The one MLX speech process of this Broccoli (speech-to-text, the voice detector, the noise
    remover); None when this copy has no MLX runtime. It is started when something first asks it."""
    if not local_mlx.runtime_available():
        return None
    with _WORKER['lock']:
        if _WORKER['object'] is None:
            _WORKER['object'] = local_mlx.SpeechWorker()
        return _WORKER['object']


def stop_shared_worker() -> None:
    """Broccoli is closing: the speech process ends with it (it would also notice by itself)."""
    with _WORKER['lock']:
        worker = _WORKER['object']
    if worker is not None:
        worker.stop()


def _wave_data(path: str) -> bytes:
    """The samples of a WAVE file. (Read by hand: for some sources afconvert writes the "extensible"
    kind of header, which Python's wave module refuses — the samples are what was asked for all the same.)"""
    with open(path, 'rb') as handle:
        data = handle.read()
    if data[:4] != b'RIFF' or data[8:12] != b'WAVE':
        raise ValueError('unreadable sound file')
    at = 12
    while at + 8 <= len(data):
        name, size = data[at:at + 4], int.from_bytes(data[at + 4:at + 8], 'little')
        if name == b'data':
            body = data[at + 8:at + 8 + size]
            return body[:len(body) - len(body) % 2]
        at += 8 + size + (size & 1)
    raise ValueError('unreadable sound file')


def read_sound_file(path: str):
    """Any sound file macOS can read → float32 samples at 16 kHz, one channel."""
    import numpy as np
    handle, converted = tempfile.mkstemp(prefix='broccoli_speech_', suffix='.wav')
    os.close(handle)
    try:
        done = subprocess.run(['/usr/bin/afconvert', '-f', 'WAVE', '-d', f'LEI16@{SAMPLE_RATE}', '-c', '1', path, converted],
                              capture_output=True)
        if done.returncode != 0:
            raise ValueError('unreadable sound file')
        return np.frombuffer(_wave_data(converted), dtype='<i2').astype('float32') / 32768.0
    finally:
        try:
            os.remove(converted)
        except OSError:
            pass


class SpeechEngine:
    """Sound → text with a downloaded speech model. The model lives in the MLX worker, which loads
    it when it is first needed and lets it go after ten idle minutes (a model takes a few seconds
    to load and one to three GB of memory)."""

    def __init__(self, store: ModelStore, worker=None):
        self.store = store
        # how the sound is treated before it is recognized (SoundTreatment below): a function that
        # gives {'detector', 'gain', 'denoise'} when a listening starts, and the folder with the two
        # small models (the voice detector's and the noise remover's). None = nothing is treated.
        self.sound_options = None
        self.sound_models = ''
        self._worker = worker

    @property
    def worker(self):
        worker = self._worker if self._worker is not None else shared_worker()
        if worker is None:
            raise local_mlx.RuntimeMissing(local_mlx.runtime_problem() or 'not_installed')
        return worker

    def _folder(self, model_id: str) -> tuple:
        entry = speech_model(model_id, self.store)
        if entry is None or not self.store.is_installed(model_id):
            raise LookupError(f'speech model not installed: {model_id}')
        return self.store.model_dir(model_id), entry

    def unload(self, model_id: str = '') -> None:
        try:
            self.worker.unload(self.store.model_dir(model_id) if model_id else '')
        except Exception:
            pass

    def warm(self, model_id: str) -> None:
        """Loads the model now (a listening is about to start), so the first sentence does not wait."""
        folder, _entry = self._folder(model_id)
        self.worker.warm(folder)

    def recognize(self, model_id: str, samples, language: str = '') -> str:
        folder, entry = self._folder(model_id)
        language = str(language or '').lower().split('-')[0]
        told = (language if language in WHISPER_LANGUAGES else 'en') if entry.get('language') == 'given' else ''
        return str(self.worker.recognize(folder, samples, told) or '').strip()

    def transcribe_file(self, model_id: str, path: str, language: str = '') -> str:
        """A whole sound file: cut at the pauses (the models are made for sentences, not hours),
        each piece recognized, the texts joined."""
        samples = read_sound_file(path)
        pieces = []
        treatment = SoundTreatment.of(self)
        samples = treatment.whole(samples)
        for start, end in treatment.cut(samples):
            text = self.recognize(model_id, samples[start:end], language)
            if text:
                pieces.append(text)
        return join_sentences(pieces)


def join_sentences(pieces) -> str:
    out = ''
    for piece in pieces:
        piece = str(piece or '').strip()
        if not piece:
            continue
        if out and out[-1].isascii() and piece[0].isascii() and not out[-1].isspace():
            out += ' '              # Latin text: a space between sentences; Chinese / Japanese: none
        out += piece
    return out


# ── cutting sound into sentences at the pauses ───────────────────────────────────────────────
FRAME_SECONDS = 0.03
FRAME = int(SAMPLE_RATE * FRAME_SECONDS)


def _frame_loudness(samples):
    import numpy as np
    count = len(samples) // FRAME
    if count <= 0:
        return np.zeros(0, dtype='float32')
    frames = samples[:count * FRAME].reshape(count, FRAME)
    return np.sqrt(np.mean(frames * frames, axis=1))


class PauseDetector:
    """Says, frame by frame, whether someone is speaking. The quiet level is learned as it goes
    (a fan, a noisy room), so "loud" means clearly above this room's quiet."""

    def __init__(self):
        self.floor = 0.002

    def is_speech(self, loudness: float) -> bool:
        threshold = max(0.006, self.floor * 3.0)
        if loudness < threshold:
            self.floor = self.floor * 0.95 + loudness * 0.05     # quiet: follow it
        else:
            self.floor = self.floor * 0.999 + loudness * 0.001   # speech: drift up very slowly
        return loudness >= threshold


def cut_at_pauses(samples, pause_seconds: float = 0.6, max_seconds: float = 25.0) -> list:
    """[(start, end)] in samples: the stretches of speech, with a little quiet kept around them."""
    detector = PauseDetector()
    loud = [detector.is_speech(float(value)) for value in _frame_loudness(samples)]
    pieces, start, quiet = [], None, 0
    need = int(math.ceil(pause_seconds / FRAME_SECONDS))
    longest = int(max_seconds / FRAME_SECONDS)
    for index, on in enumerate(loud):
        if on:
            start = index if start is None else start
            quiet = 0
        elif start is not None:
            quiet += 1
        if start is not None and (quiet >= need or index - start >= longest):
            pieces.append((start, index - quiet + 1))
            start, quiet = None, 0
    if start is not None:
        pieces.append((start, len(loud) - quiet))
    pad = int(0.2 / FRAME_SECONDS)
    return [(max(0, (a - pad) * FRAME), min(len(samples), (b + pad) * FRAME))
            for a, b in pieces if (b - a) * FRAME_SECONDS >= 0.25]


# ── treating the sound before it is recognized (2026-11-21; on MLX since 2026-12-05) ─────────
# Measured on 2026-11-21 on 90 s of a voice across a large room (loudness about 0.011): the loudness
# threshold above (PauseDetector) took 5.8 s of it for speech, and nothing at all once the sound
# was a third as loud — the models themselves still wrote the whole talk at a tenth of the
# loudness. So three things, each with its own switch in Settings → Voice input (Ryan: "三样是不是
# 都可以做成开关"), and only for the downloaded models (Apple's recognizer listens by itself):
#   detector  a small model says where there is a voice (Silero VAD) instead of "louder than X"
#   gain      quiet sound is made louder (never more than 30 times, never quieter)
#   denoise   keys, fans and the like are taken out (DeepFilterNet) before anything else hears it
# Order: gain → denoise → detector → the speech model. The noise remover is only any good WITH the
# detector (it turns pauses into pure silence, which the loudness threshold cuts to crumbs), and
# the detector alone hears no voice at all when quiet speech has loud keys over it.
# The two small models run in the MLX worker like the speech models; their files ship with Broccoli.
SOUND_DEFAULTS = {'detector': True, 'gain': True, 'denoise': False}
VAD_MODEL_FOLDER = 'silero-vad'             # MIT (snakers4/silero-vad; MLX files: mlx-community/silero-vad), 2 MB
DENOISE_MODEL_FOLDER = 'deepfilternet'      # MIT / Apache-2.0 (Rikorose/DeepFilterNet 3; mlx-community/DeepFilterNet-mlx), 9 MB
GAIN_TARGET = 0.08                          # the loudness that loud frames are brought to
GAIN_MAX = 30.0


def loudness_of(samples) -> float:
    import numpy as np
    return float(np.sqrt(np.mean(samples * samples))) if len(samples) else 0.0


class SoundTreatment:
    """What one listening (or one file) does to its sound. Anything that cannot be set up (a model
    file missing, no MLX runtime) is simply left out — the listening goes on without it."""

    def __init__(self, options=None, models_dir: str = '', worker=None):
        options = options if isinstance(options, dict) else {}
        self.gain = bool(options.get('gain'))
        self.denoise = bool(options.get('denoise'))
        self.detector = bool(options.get('detector'))
        self._models_dir = str(models_dir or '')
        self._worker = worker
        self._loud = 0.02               # the loudness of the loud frames lately (gain = target / this)
        self._factor = 1.0
        self._pauses = PauseDetector()
        self._vad = None                # the voice detector's session in the worker
        self._online = None             # the noise remover's
        if self.detector:
            try:
                self._vad = self._worker.vad_open(0.1, self._need(VAD_MODEL_FOLDER))
            except Exception as error:
                _LOG.warning('The voice detector could not be set up: %s', error)
                self.detector = False
        if self.denoise:
            try:
                self._online = self._worker.denoise_open(self._need(DENOISE_MODEL_FOLDER))
            except Exception as error:
                _LOG.warning('The noise remover could not be set up: %s', error)
                self.denoise = False

    @classmethod
    def of(cls, engine) -> 'SoundTreatment':
        """The treatment an engine asks for now (its `sound_options()`); none for an engine that
        does not say (the stand-ins of the tests, an engine nobody configured)."""
        asks = getattr(engine, 'sound_options', None)
        try:
            options = asks() if callable(asks) else None
        except Exception:
            options = None
        try:
            worker = getattr(engine, 'worker', None)
        except Exception:               # (no MLX runtime on this Mac)
            worker = None
        return cls(options, getattr(engine, 'sound_models', ''), worker if worker is not None else shared_worker())

    def describe(self) -> dict:
        return {'detector': self.detector, 'gain': self.gain, 'denoise': self.denoise}

    @property
    def lead_frames(self) -> int:
        """How many frames before the first "speech" frame belong to the sentence: the detector
        needs a moment longer than the loudness threshold to be sure."""
        return 10 if self.detector else 7

    def _need(self, folder: str) -> str:
        """The folder of one of the two small models; OSError when it (or the runtime) is not there."""
        if self._worker is None:
            raise OSError('no MLX runtime')
        path = os.path.join(self._models_dir, folder)
        if not os.path.isfile(os.path.join(path, 'model.safetensors')):
            raise OSError('missing ' + path)
        return path

    def close(self) -> None:
        """The listening is over: the worker lets the two sessions go."""
        for ident in (self._vad, self._online):
            if ident is not None and self._worker is not None:
                try:
                    self._worker.close(ident)
                except Exception:
                    pass
        self._vad = self._online = None

    # ── as the sound comes (a listening) ──
    def clean(self, samples):
        """The next piece of sound, treated. With the noise remover on, what comes back may be a
        little shorter or longer than what went in (it works in its own frames); finish() gives
        the rest."""
        import numpy as np
        samples = np.asarray(samples, dtype='float32')
        if self.gain and len(samples):
            samples = self._louder(samples)
        if self._online is not None and len(samples):
            try:
                samples = np.asarray(self._worker.denoise_feed(self._online, samples), dtype='float32')
            except Exception as error:
                _LOG.warning('The noise remover stopped: %s', error)
                self._online, self.denoise = None, False
        return samples

    def finish(self):
        import numpy as np
        if self._online is None:
            return np.zeros(0, dtype='float32')
        try:
            return np.asarray(self._worker.denoise_feed(self._online, np.zeros(0, dtype='float32'), last=True), dtype='float32')
        except Exception:
            return np.zeros(0, dtype='float32')

    def _louder(self, samples):
        import numpy as np
        # the loud frames lately: up at once, down with a half-life of 0.7 s (by the length of the
        # sound, whatever the size of the pieces it comes in)
        values = _frame_loudness(samples)
        if len(values):
            fall = 0.5 ** (len(samples) / len(values) / SAMPLE_RATE / 0.7)
            for value in values:
                self._loud = max(float(value), self._loud * fall)
        else:
            self._loud = max(loudness_of(samples), self._loud * 0.5 ** (len(samples) / SAMPLE_RATE / 0.7))
        self._loud = max(self._loud, GAIN_TARGET / GAIN_MAX)
        wanted = max(1.0, min(GAIN_MAX, GAIN_TARGET / self._loud))
        ramp = np.linspace(self._factor, wanted, len(samples), dtype='float32')     # (no step: no click)
        self._factor = wanted
        return np.clip(samples * ramp, -1.0, 1.0)

    def is_speech(self, frame) -> bool:
        """Is someone speaking in this frame of (treated) sound?"""
        import numpy as np
        if self._vad is not None:
            try:
                return bool(self._worker.vad_feed(self._vad, frame))
            except Exception as error:
                # the worker is gone: the rest of this listening goes by loudness
                _LOG.warning('The voice detector stopped: %s', error)
                self._vad, self.detector = None, False
        return self._pauses.is_speech(float(np.sqrt(np.mean(frame * frame))) if len(frame) else 0.0)

    # ── a whole recording at once (a file) ──
    def whole(self, samples):
        import numpy as np
        samples = np.asarray(samples, dtype='float32')
        if not len(samples):
            return samples
        if self.gain:
            loudness = _frame_loudness(samples)
            if len(loudness):
                loud = float(np.percentile(loudness, 95))
                peak = float(np.abs(samples).max())
                factor = max(1.0, min(GAIN_MAX, GAIN_TARGET / max(loud, 1e-6), 0.98 / max(peak, 1e-6)))
                samples = samples * np.float32(factor)
        if self.denoise:
            try:
                samples = np.asarray(self._worker.denoise_whole(samples, self._need(DENOISE_MODEL_FOLDER)), dtype='float32')
            except Exception as error:
                _LOG.warning('The noise remover failed on a file: %s', error)
        return samples

    def cut(self, samples, max_seconds: float = 25.0) -> list:
        """[(start, end)] in samples: the stretches of speech."""
        if not self.detector:
            return cut_at_pauses(samples, max_seconds=max_seconds)
        try:
            pad, longest, pieces = int(0.2 * SAMPLE_RATE), int(max_seconds * SAMPLE_RATE), []
            for start, end in self._worker.vad_cut(samples, 0.6, self._need(VAD_MODEL_FOLDER)):
                if end - start < int(0.25 * SAMPLE_RATE):
                    continue
                for at in range(start, end, longest):       # (no piece longer than the models are made for)
                    pieces.append((max(0, at - pad), min(len(samples), min(at + longest, end) + pad)))
            return pieces
        except Exception as error:
            _LOG.warning('The voice detector failed on a file: %s', error)
            return cut_at_pauses(samples, max_seconds=max_seconds)


class LocalDictation:
    """One listening with a downloaded model.

    `sound()` yields 16-bit little-endian sound at 16 kHz as it is spoken (bytes of any length;
    ending = the listening is over). The callbacks come from this object's own threads:
        on_partial(text)   the sentence being spoken, as far as it is heard — may still change
        on_final(text)     a finished sentence — will not change
        on_level(0–1)      loudness, about 15 a second
        on_done()          always last, once

    A sentence ends at a pause of `pause_seconds`. While one is being spoken, what there is of it
    is recognized again every `partial_seconds` (None = only finished sentences are reported).

    keep_heard: the sound of every finished sentence is kept, so that a switch() to another model or
    language hears all of it again and reports the whole text anew:
        on_rewrite(text)   every finished sentence so far, as the new model / language hears them
    """

    def __init__(self, engine: SpeechEngine, model_id: str, language: str, sound,
                 on_partial=None, on_final=None, on_level=None, on_done=None, on_error=None, on_tone=None,
                 pause_seconds: float = 0.7, partial_seconds: float | None = 1.0, max_seconds: float = 25.0,
                 keep_heard: bool = False, on_rewrite=None):
        self._engine = engine
        self._model_id = model_id
        self._language = language
        self._sound = sound
        self._keep_heard = bool(keep_heard)
        self._heard = []            # (keep_heard) the sound of each finished sentence, in order
        self._redo_seq = 0          # the latest switch that asked for everything to be heard again
        self._on_rewrite = on_rewrite or (lambda text: None)
        self._on_partial = on_partial or (lambda text: None)
        self._on_final = on_final or (lambda text: None)
        self._on_level = on_level or (lambda value: None)
        self._on_tone = on_tone or (lambda value: None)     # how high the voice is, 0–1, with each loudness
        self._on_done = on_done or (lambda: None)
        self._on_error = on_error or (lambda code, detail: None)
        self._pause_frames = int(math.ceil(pause_seconds / FRAME_SECONDS))
        self._partial_seconds = partial_seconds
        self._max_frames = int(max_seconds / FRAME_SECONDS)
        self._jobs = queue.Queue()
        self._cancelled = threading.Event()
        self._last_final = ''
        self.sentences = 0          # finished sentences so far
        self.partials = 0           # partial texts reported so far
        self._listener = threading.Thread(target=self._listen, name='local-dictation-listen', daemon=True)
        self._worker = threading.Thread(target=self._recognize, name='local-dictation-recognize', daemon=True)

    def start(self):
        self._worker.start()
        self._listener.start()

    def cancel(self):
        """Stop at once: what is not final yet is dropped."""
        self._cancelled.set()

    def switch(self, model_id: str = '', language=None) -> bool:
        """Another model and / or language while it listens ('' / None = leave as it is). Used at once
        for what is recognized next; with keep_heard, every sentence already finished is heard again
        too and on_rewrite reports them anew (2026-11-22, Ryan: "我现在已经说了这么多了，难道我还要把这个
        东西重说一遍吗"). True = something changed."""
        changed = False
        if model_id and str(model_id) != self._model_id:
            self._model_id = str(model_id)
            changed = True
        if language is not None and str(language) != self._language:
            self._language = str(language)
            changed = True
        if changed and self._keep_heard:
            self._redo_seq += 1
            self._jobs.put(('redo', self._redo_seq))
        return changed

    def join(self, timeout=None):
        self._listener.join(timeout)
        self._worker.join(timeout)

    # ── the listening thread: sound in, sentences out ──
    def _listen(self):
        import numpy as np
        treatment = SoundTreatment.of(self._engine)
        self.treatment = treatment.describe()
        lead = treatment.lead_frames
        pending = b''
        carry = np.zeros(0, dtype='float32')    # treated sound that does not fill a frame yet
        before = []                 # the last quiet frames: kept so a sentence's first sound is not cut off
        sentence = []               # frames of the sentence being spoken
        quiet = 0
        last_partial = time.monotonic()
        last_level = 0.0

        def hear(treated):
            """Treated sound → whole frames → sentences."""
            nonlocal carry, before, sentence, quiet, last_partial
            carry = np.concatenate([carry, treated]) if len(carry) else treated
            count = len(carry) // FRAME
            for index in range(count):
                frame = carry[index * FRAME:(index + 1) * FRAME]
                now = time.monotonic()
                speaking = treatment.is_speech(frame)
                if not sentence:
                    if speaking:
                        sentence = before[-lead:] + [frame]       # with 0.2–0.3 s of what came before
                        quiet = 0
                        last_partial = now
                    else:
                        before.append(frame)
                        del before[:-12]
                    continue
                sentence.append(frame)
                quiet = 0 if speaking else quiet + 1
                if quiet >= self._pause_frames or len(sentence) >= self._max_frames:
                    # without the pause itself (0.2 s of it stays): a long quiet tail makes the
                    # models repeat the last syllables ("settingsttings", SenseVoice, 2026-11-16)
                    keep = len(sentence) - max(0, quiet - 7)
                    self._jobs.put(('final', np.concatenate(sentence[:keep])))
                    sentence, before, quiet = [], [], 0
                elif self._partial_seconds and now - last_partial >= self._partial_seconds and quiet < 5:
                    last_partial = now
                    self._jobs.put(('partial', np.concatenate(sentence)))
            carry = carry[count * FRAME:]
        try:
            for block in self._sound():
                if self._cancelled.is_set():
                    break
                pending += block
                usable = len(pending) - len(pending) % (FRAME * 2)
                if usable <= 0:
                    continue
                samples = np.frombuffer(pending[:usable], dtype='<i2').astype('float32') / 32768.0
                pending = pending[usable:]
                # what the user is shown (the bars, the line behind the circle) follows the sound as
                # the microphone gave it, not the treated one
                for index in range(0, len(samples), FRAME):
                    now = time.monotonic()
                    if now - last_level >= 0.066:
                        frame = samples[index:index + FRAME]
                        loudness = float(np.sqrt(np.mean(frame * frame)))
                        last_level = now
                        self._on_level(max(0.0, min(1.0, (20 * math.log10(max(loudness, 1e-6)) + 50) / 50)))
                        # about the pitch: zero crossings a second / 2; 90 Hz … 2000 Hz → 0 … 1 (by octave)
                        crossings = int(np.count_nonzero((frame[1:] >= 0) != (frame[:-1] >= 0)))
                        hertz = crossings * SAMPLE_RATE / (2.0 * max(1, len(frame)))
                        self._on_tone(max(0.0, min(1.0, math.log2(max(hertz, 90.0) / 90.0) / math.log2(2000.0 / 90.0))))
                hear(treatment.clean(samples))
            if not self._cancelled.is_set():
                hear(treatment.finish())
            if sentence and not self._cancelled.is_set() and len(sentence) * FRAME_SECONDS >= 0.25:
                self._jobs.put(('final', np.concatenate(sentence)))     # the last words when it stops
        except Exception as error:
            self._on_error('recognition_failed', str(error)[:300])
        treatment.close()
        self._jobs.put(('end', None))

    # ── the recognizing thread ──
    def _recognize(self):
        try:
            while True:
                kind, samples = self._jobs.get()
                if kind == 'end':
                    break
                if self._cancelled.is_set():
                    continue
                if kind == 'redo':
                    self._redo(samples)
                    continue
                if kind == 'final' and self._keep_heard:
                    self._heard.append(samples)
                if kind == 'partial':
                    # behind already (a newer partial or the sentence's end is waiting)? skip this one
                    if not self._jobs.empty():
                        continue
                try:
                    text = self._engine.recognize(self._model_id, samples, self._language)
                except Exception as error:
                    self._on_error('recognition_failed', str(error)[:300])
                    self._cancelled.set()
                    continue
                if self._cancelled.is_set():
                    continue
                if kind == 'partial':
                    if text:
                        self.partials += 1
                        self._on_partial(self._spaced(text))
                else:
                    if text:
                        self.sentences += 1
                        spaced = self._spaced(text)
                        self._last_final = text
                        self._on_final(spaced)
                    else:
                        self._on_partial('')        # a noise, not a sentence: take the grey text away
        finally:
            self._on_done()

    def _redo(self, seq: int):
        """(recognizing thread) Every finished sentence heard again with the model / language in use
        now; the whole text goes to on_rewrite. A newer switch makes this one give way."""
        if seq != self._redo_seq:
            return                          # another switch came after this one: that one redoes it
        texts, last = [], ''
        for samples in list(self._heard):
            if self._cancelled.is_set() or seq != self._redo_seq:
                return
            try:
                text = self._engine.recognize(self._model_id, samples, self._language)
            except Exception as error:
                self._on_error('recognition_failed', str(error)[:300])
                self._cancelled.set()
                return
            if text:
                texts.append(' ' + text if last and last[-1].isascii() and text[:1].isascii()
                             and not last[-1].isspace() else text)
                last = text
        if seq != self._redo_seq or self._cancelled.is_set():
            return
        self._last_final = last
        self._on_rewrite(''.join(texts))

    def _spaced(self, text: str) -> str:
        """Latin sentences get a space between them; Chinese / Japanese ones do not."""
        last = self._last_final
        if last and last[-1].isascii() and text[:1].isascii() and not last[-1].isspace():
            return ' ' + text
        return text
