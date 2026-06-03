from PyQt6.QtCore import QObject, pyqtSignal
import time


class BrainWorker(QObject):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, brain, user_input):
        super().__init__()
        self.brain = brain
        self.user_input = user_input

    def run(self):
        try:
            reply = self.brain.think(self.user_input)
            self.finished.emit(reply)
        except Exception as e:
            self.error.emit(str(e))


class VoiceListenWorker(QObject):
    heard = pyqtSignal(str)
    no_speech = pyqtSignal()
    error = pyqtSignal(str)
    stopped = pyqtSignal()

    def __init__(self, voice):
        super().__init__()
        self.voice = voice
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        try:
            text = self.voice.listen(timeout=6, phrase_limit=12)
            if self._cancelled:
                self.stopped.emit()
                return
            if text:
                self.heard.emit(text)
            else:
                self.no_speech.emit()
        except Exception as e:
            if not self._cancelled:
                self.error.emit(str(e))
        finally:
            self.stopped.emit()


class VoiceSpeakWorker(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, voice, text):
        super().__init__()
        self.voice = voice
        self.text = text

    def run(self):
        try:
            self.voice.speak(self.text)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))


class WakeWordWorker(QObject):
    """Continuously listens for wake word — instant stop."""
    wake_detected = pyqtSignal()
    error = pyqtSignal(str)
    stopped = pyqtSignal()

    def __init__(self, voice, wake_words):
        super().__init__()
        self.voice = voice
        self.wake_words = wake_words
        self._running = True

    def _should_stop(self):
        return not self._running

    def run(self):
        try:
            while self._running:
                try:
                    detected = self.voice.listen_for_wake_word(
                        self.wake_words,
                        stop_check=self._should_stop
                    )
                    if not self._running:
                        break
                    if detected:
                        self.wake_detected.emit()
                        # Short pause after detection
                        for _ in range(15):
                            if not self._running:
                                break
                            time.sleep(0.1)
                except Exception as e:
                    if self._running:
                        print(f"[WakeWord] Error: {e}")
                        for _ in range(10):
                            if not self._running:
                                break
                            time.sleep(0.1)
        finally:
            self.stopped.emit()

    def stop(self):
        self._running = False