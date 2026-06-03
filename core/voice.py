"""AETHER Voice — STT + TTS + Auto mic + Language support."""

import speech_recognition as sr
import pyttsx3
import threading


class Voice:
    def __init__(self, gender="male", language="english"):
        self._tts_lock = threading.Lock()
        self.is_speaking = False
        self.is_listening = False
        self._selected_voice_id = None
        self.gender = gender
        self.language = language
        self.mic_index = None
        self.mic_name = "Default"

        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.pause_threshold = 0.8
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
        except Exception as e:
            print(f"[Voice] STT init failed: {e}")
            self.recognizer = None

        self._auto_select_mic()

        try:
            temp_engine = pyttsx3.init()
            voices = temp_engine.getProperty('voices')
            self._select_voice(voices, gender, language)
            try:
                temp_engine.stop()
            except:
                pass
            del temp_engine
        except Exception as e:
            print(f"[Voice] TTS init failed: {e}")

    @staticmethod
    def list_microphones():
        try:
            return [(i, n) for i, n in enumerate(sr.Microphone.list_microphone_names())]
        except:
            return []

    @staticmethod
    def list_voices():
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            result = []
            for v in voices:
                result.append({
                    'id': v.id,
                    'name': v.name,
                })
            engine.stop()
            del engine
            return result
        except:
            return []

    def _auto_select_mic(self):
        try:
            mics = self.list_microphones()
            if not mics:
                self.mic_index = None
                self.mic_name = "System Default"
                return

            priority = ['headset', 'headphone', 'earphone', 'earbuds',
                       'airpods', 'wh-', 'wf-', 'bluetooth', 'realtek', 'usb']
            bad = ['output', 'speaker', 'stereo mix', 'wave']

            for kw in priority:
                for idx, name in mics:
                    nl = name.lower()
                    if kw in nl and not any(b in nl for b in bad):
                        self.mic_index = idx
                        self.mic_name = name[:40]
                        print(f"[Voice] Auto-mic [{idx}]: {name}")
                        return

            for idx, name in mics:
                nl = name.lower()
                if not any(b in nl for b in bad):
                    self.mic_index = idx
                    self.mic_name = name[:40]
                    print(f"[Voice] Fallback mic [{idx}]: {name}")
                    return

            self.mic_index = None
            self.mic_name = "System Default"
        except Exception as e:
            print(f"[Voice] Mic detect failed: {e}")
            self.mic_index = None

    def refresh_mic(self):
        self._auto_select_mic()
        return self.mic_name

    def _get_mic(self):
        if self.mic_index is not None:
            try:
                return sr.Microphone(device_index=self.mic_index)
            except:
                return sr.Microphone()
        return sr.Microphone()

    def _select_voice(self, voices, gender, language="english"):
        """Select TTS voice based on gender + language."""
        self._selected_voice_id = None

        # Language priority
        if language == "hindi":
            for v in voices:
                name = v.name.lower()
                if 'hindi' in name or 'heera' in name or 'kalpana' in name or 'ravi' in name:
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (Hindi): {v.name}")
                    return
            print("[Voice] No Hindi voice on system, falling back to English")

        elif language == "hinglish":
            for v in voices:
                name = v.name.lower()
                if 'india' in name or 'indian' in name or 'heera' in name or 'ravi' in name:
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (Hinglish/Indian): {v.name}")
                    return
            print("[Voice] No Indian voice on system, falling back to English")

        # Gender selection (English default)
        if gender == "female":
            for v in voices:
                if 'zira' in v.name.lower():
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (female): {v.name}")
                    return
            for v in voices:
                if any(fn in v.name.lower() for fn in ['hazel', 'susan', 'female', 'cortana', 'heera', 'kalpana']):
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (female fallback): {v.name}")
                    return
        else:
            for v in voices:
                if 'david' in v.name.lower():
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (male): {v.name}")
                    return
            for v in voices:
                if any(mn in v.name.lower() for mn in ['mark', 'james', 'ryan', 'george', 'ravi']):
                    self._selected_voice_id = v.id
                    print(f"[Voice] Selected (male fallback): {v.name}")
                    return
            for v in voices:
                if not any(fn in v.name.lower() for fn in ['zira', 'hazel', 'female']) and 'english' in v.name.lower():
                    self._selected_voice_id = v.id
                    return

        if not self._selected_voice_id and voices:
            self._selected_voice_id = voices[0].id
            print(f"[Voice] Fallback to first voice: {voices[0].name}")

    def set_gender(self, gender):
        self.gender = gender
        try:
            te = pyttsx3.init()
            self._select_voice(te.getProperty('voices'), gender, self.language)
            te.stop()
            del te
        except:
            pass

    def set_language(self, language):
        self.language = language
        try:
            te = pyttsx3.init()
            self._select_voice(te.getProperty('voices'), self.gender, language)
            te.stop()
            del te
            print(f"[Voice] Language changed to: {language}")
        except Exception as e:
            print(f"[Voice] Language change failed: {e}")

    def listen(self, timeout=5, phrase_limit=10):
        if not self.recognizer:
            return None
        self.is_listening = True
        try:
            with self._get_mic() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
                print(f"[Voice] Listening on: {self.mic_name}")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
            try:
                text = self.recognizer.recognize_google(audio, language='en-IN')
                print(f"[Voice] Heard: {text}")
                return text
            except sr.UnknownValueError:
                pass
            try:
                text = self.recognizer.recognize_google(audio, language='hi-IN')
                return self._devanagari_to_roman(text)
            except sr.UnknownValueError:
                return None
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"[Voice] Mic error: {e}")
            self._auto_select_mic()
            return None
        finally:
            self.is_listening = False

    def listen_for_wake_word(self, wake_words, stop_check=None):
        if not self.recognizer:
            return False
        try:
            with self._get_mic() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                if stop_check and stop_check():
                    return False
                try:
                    audio = self.recognizer.listen(source, timeout=1.5, phrase_time_limit=3)
                except sr.WaitTimeoutError:
                    return False
                if stop_check and stop_check():
                    return False

            heard_text = None
            try:
                heard_text = self.recognizer.recognize_google(audio, language='en-IN').lower()
            except:
                try:
                    heard_text = self.recognizer.recognize_google(audio, language='hi-IN').lower()
                except:
                    return False

            if not heard_text:
                return False

            print(f"[Wake] Heard: '{heard_text}'")

            expanded = set()
            for word in wake_words:
                w = word.lower().strip()
                expanded.add(w)
                if 'aether' in w:
                    base_alts = ['ether', 'either', 'eater', 'eather', 'heather',
                                 'aetha', 'etha', 'ather', 'ethel', 'eter', 'eth']
                    for alt in base_alts:
                        expanded.add(w.replace('aether', alt))

            for word in expanded:
                if word in heard_text:
                    print(f"[Wake] TRIGGERED by '{word}'")
                    try:
                        from core.memory import log_neural
                        log_neural('wake', f"'{heard_text[:25]}' -> wake")
                    except:
                        pass
                    return True

            heard_words = heard_text.split()
            for hw in heard_words:
                for word in expanded:
                    if len(hw) >= 4 and (word in hw or hw in word):
                        print(f"[Wake] FUZZY match '{hw}' ~ '{word}'")
                        try:
                            from core.memory import log_neural
                            log_neural('wake', f"'{hw}' ~ wake (fuzzy)")
                        except:
                            pass
                        return True

            return False
        except Exception as e:
            print(f"[Wake] Error: {e}")
            return False

    def _devanagari_to_roman(self, text):
        try:
            import unicodedata
            result = ""
            for ch in text:
                if ord(ch) < 128:
                    result += ch
                else:
                    name = unicodedata.name(ch, '')
                    if 'LETTER' in name:
                        parts = name.split()
                        for p in parts:
                            if len(p) <= 3 and p.isalpha():
                                result += p.lower()
                                break
                    else:
                        result += ch
            return result if result.strip() else text
        except:
            return text

    def speak(self, text):
        """Speak text — fresh engine each call (reliable on Windows)."""
        if not text:
            return

        with self._tts_lock:
            self.is_speaking = True
            engine = None
            try:
                print(f"[Voice] Speaking: {text[:60]}")
                engine = pyttsx3.init()

                # Adjust rate based on language
                if self.language == "hindi":
                    engine.setProperty('rate', 160)
                elif self.language == "hinglish":
                    engine.setProperty('rate', 170)
                else:
                    engine.setProperty('rate', 175)

                engine.setProperty('volume', 1.0)
                if self._selected_voice_id:
                    engine.setProperty('voice', self._selected_voice_id)
                engine.say(text)
                engine.runAndWait()
                print("[Voice] Done speaking")
            except RuntimeError as e:
                print(f"[Voice] RuntimeError: {e}")
            except Exception as e:
                print(f"[Voice] Speak error: {e}")
            finally:
                if engine is not None:
                    try:
                        engine.stop()
                    except:
                        pass
                    try:
                        del engine
                    except:
                        pass
                self.is_speaking = False

    def stop_speaking(self):
        self.is_speaking = False