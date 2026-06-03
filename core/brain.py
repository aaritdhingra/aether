import ollama
import json
import os
import re
from datetime import datetime
import platform

from core.internet import Internet
from core.filters import is_blocked, get_block_message
from core.settings import load_settings, get_personality_prompt


class Brain:
    def __init__(self, model="qwen2.5:3b"):
        self.model = model
        _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.conversations_file = os.path.join(_root, "data", "conversations.json")
        self.memory_file = os.path.join(_root, "data", "memory.json")

        self.online = Internet.is_online()
        self.available_models = self._detect_models()

        # Load personality from settings
        self._load_personality()

        self.history = [self.system_prompt]
        self._load_conversations()

    def _load_personality(self):
        """Load personality prompt based on current settings."""
        settings = load_settings()
        mode = settings.get('personality_mode', 'formal')
        title = settings.get('user_title', 'sir')

        prompt_content = get_personality_prompt(mode, title)
        self.system_prompt = {
            'role': 'system',
            'content': prompt_content
        }
        self.current_mode = mode

    def reload_personality(self):
        """Reload personality (call when settings change)."""
        old_mode = getattr(self, 'current_mode', 'formal')
        self._load_personality()
        # Replace system prompt in history
        if self.history and self.history[0].get('role') == 'system':
            self.history[0] = self.system_prompt
        else:
            self.history.insert(0, self.system_prompt)
        print(f"[Brain] Personality reloaded: {old_mode} -> {self.current_mode}")

    def _detect_models(self):
        try:
            result = ollama.list()
            models = []
            for m in result.get('models', []):
                name = m.get('name', '') or m.get('model', '')
                if name:
                    models.append(name)
            return models if models else [self.model]
        except:
            return [self.model]

    def refresh_models(self):
        self.available_models = self._detect_models()
        return self.available_models

    def set_model(self, model_name):
        if model_name and model_name != self.model:
            self.model = model_name
            print(f"[Brain] Switched to model: {model_name}")
            try:
                from core.memory import log_neural
                log_neural('tools', f"Model -> {model_name[:25]}")
            except:
                pass

    def _pick_best_model(self, query):
        if not self.available_models or len(self.available_models) <= 1:
            return self.model

        q = query.lower()
        q_len = len(q.split())

        heavy_triggers = [
            'code', 'function', 'algorithm', 'debug', 'explain',
            'write a', 'create a', 'analyze', 'compare', 'difference',
            'how does', 'why does', 'step by step', 'detailed',
        ]
        is_heavy = any(t in q for t in heavy_triggers) or q_len > 15

        if is_heavy:
            preferences = [
                'llama3.1:8b', 'llama3:8b', 'qwen2.5:7b', 'qwen2.5:14b',
                'mistral:7b', 'gemma2:9b', 'llama3.2:3b', 'qwen2.5:3b'
            ]
        else:
            preferences = [
                'qwen2.5:3b', 'llama3.2:3b', 'gemma2:2b',
                'phi3:mini', 'llama3.2:1b'
            ]

        for pref in preferences:
            for avail in self.available_models:
                if pref in avail.lower():
                    return avail

        return self.model

    def get_model_suggestions(self):
        suggestions = [
            {'name': 'qwen2.5:3b', 'size': '1.9 GB', 'desc': 'Fast & smart (default)', 'command': 'ollama pull qwen2.5:3b'},
            {'name': 'llama3.2:3b', 'size': '2.0 GB', 'desc': "Meta's latest, great for chat", 'command': 'ollama pull llama3.2:3b'},
            {'name': 'qwen2.5:7b', 'size': '4.7 GB', 'desc': 'Bigger brain, better reasoning', 'command': 'ollama pull qwen2.5:7b'},
            {'name': 'llama3.1:8b', 'size': '4.9 GB', 'desc': 'Powerful for code & analysis', 'command': 'ollama pull llama3.1:8b'},
            {'name': 'gemma2:2b', 'size': '1.6 GB', 'desc': 'Tiny & ultra fast', 'command': 'ollama pull gemma2:2b'},
            {'name': 'phi3:mini', 'size': '2.3 GB', 'desc': "Microsoft's compact model", 'command': 'ollama pull phi3:mini'},
            {'name': 'mistral:7b', 'size': '4.1 GB', 'desc': 'Excellent reasoning & code', 'command': 'ollama pull mistral:7b'},
        ]
        installed_lower = [m.lower() for m in self.available_models]
        return [s for s in suggestions if s['name'].lower() not in installed_lower]

    def refresh_online_status(self):
        self.online = Internet.is_online()
        return self.online

    def _get_tools_context(self, user_query):
        q = user_query.lower()
        context_parts = []

        if any(w in q for w in ['time', 'clock', 'hour', 'minute', "o'clock"]):
            now = datetime.now()
            context_parts.append(f"Current time: {now.strftime('%I:%M %p')} ({now.strftime('%H:%M')} in 24h)")

        if any(w in q for w in ['date', 'day', 'today', 'tomorrow', 'yesterday', 'month', 'year', 'weekday']):
            now = datetime.now()
            context_parts.append(f"Today's date: {now.strftime('%A, %B %d, %Y')}")

        if any(w in q for w in ['system', 'os', 'computer', 'laptop', 'pc', 'machine', 'platform']):
            context_parts.append(f"OS: {platform.system()} {platform.release()}")
            context_parts.append(f"Machine: {platform.machine()}")

        if any(w in q for w in ['my name', 'who am i', 'username']):
            try:
                context_parts.append(f"Username: {os.getlogin()}")
            except:
                pass

        if any(w in q for w in ['cpu', 'ram', 'memory', 'usage', 'performance', 'battery']):
            try:
                import psutil
                cpu = psutil.cpu_percent(interval=0.3)
                mem = psutil.virtual_memory()
                context_parts.append(f"CPU usage: {cpu}%")
                context_parts.append(f"RAM: {mem.used / (1024**3):.1f} GB / {mem.total / (1024**3):.1f} GB ({mem.percent}%)")
                try:
                    bat = psutil.sensors_battery()
                    if bat:
                        context_parts.append(f"Battery: {bat.percent}% ({'charging' if bat.power_plugged else 'on battery'})")
                except:
                    pass
            except:
                pass

        if any(w in q for w in ['who are you', 'what are you', 'your name', 'about yourself']):
            context_parts.append(f"You are AETHER, a local AI assistant running on Ollama ({self.model}).")

        if any(w in q for w in ['remember', 'know about me', 'about me', 'who am i', 'my name']):
            try:
                from core.memory import load_memory
                mem = load_memory()
                if mem:
                    facts = []
                    for k, v in mem.items():
                        val = v.get('value', '') if isinstance(v, dict) else str(v)
                        facts.append(f"{k}: {val}")
                    context_parts.append("What you know about the user:\n" + "\n".join(facts))
            except:
                pass

        if context_parts:
            return "[SYSTEM INFO]\n" + "\n".join(context_parts) + "\n[END SYSTEM INFO]\n\n"
        return ""

    def _needs_web_search(self, query):
        q = query.lower()
        web_triggers = [
            'search', 'google', 'find', 'lookup', 'who is', 'what is the latest',
            'news', 'current', 'recent', 'weather', 'temperature', 'stock',
            'price of', 'how much is', 'when did', 'when was', 'where is',
            'latest', 'meaning of', 'define',
        ]
        return any(t in q for t in web_triggers)

    def _get_web_context(self, query):
        if not self.online:
            return "[OFFLINE] No internet connection.\n\n"
        summary = Internet.smart_answer(query) if hasattr(Internet, 'smart_answer') else None
        if not summary and hasattr(Internet, 'quick_answer'):
            summary = Internet.quick_answer(query)
        if summary:
            return f"[WEB RESULTS]\n{summary}\n[END WEB RESULTS]\n\n"
        return ""

    def _translate_to_english(self, text):
        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            "You are a smart language normalizer.\n\n"
                            "TASK: Convert input into clean natural English.\n\n"
                            "Handle: Hindi, Hinglish, slang, repeated letters, typos, short forms.\n\n"
                            "RULES:\n"
                            "1. Output ONLY the clean English sentence.\n"
                            "2. NO quotes, NO labels, NO explanations.\n"
                            "3. If input is already clean English, return as-is.\n"
                            "4. Preserve casual tone and exact meaning.\n\n"
                            "EXAMPLES:\n"
                            "kaisaaaa hai birotherrrr -> how are you brother\n"
                            "heyyyy wassup -> hey what's up\n"
                            "abhi kya time hua hai -> what time is it right now\n"
                            "aaj ka date kya hai -> what is today's date\n"
                            "mujhe news batao -> tell me the news\n"
                            "hello there -> hello there\n\n"
                            "Now normalize the user's next message. Output only the result."
                        )
                    },
                    {'role': 'user', 'content': text}
                ],
                options={'temperature': 0.2, 'num_predict': 120, 'top_p': 0.9}
            )
            translated = response['message']['content'].strip()
            translated = translated.strip('"\'`').strip()
            for prefix in ['Output:', 'Translation:', 'English:', 'Cleaned:', 'Result:', '->', '->']:
                if translated.lower().startswith(prefix.lower()):
                    translated = translated[len(prefix):].strip().strip('"\'`')
            if '\n' in translated:
                translated = translated.split('\n')[0].strip()

            try:
                from core.memory import log_neural
                if translated.lower().strip() != text.lower().strip():
                    log_neural('translate', f"{text[:25]} -> {translated[:25]}")
            except:
                pass

            return translated if translated else text
        except Exception as e:
            print(f"[Translator] Failed: {e}")
            return text

    def _extract_memory(self, user_input):
        try:
            from core.memory import remember
            text = user_input.lower()

            m = re.search(r"(?:my name is|i am|i'm|im|mera naam|main hu)\s+([a-zA-Z]+)", text)
            if m:
                remember("name", m.group(1).capitalize())

            m = re.search(r"(?:i live in|i'm from|i am from|main rehta hu)\s+([a-zA-Z\s]+)", text)
            if m:
                remember("location", m.group(1).strip().title()[:30])

            m = re.search(r"(?:i like|i love|mujhe pasand)\s+([a-zA-Z\s]+)", text)
            if m:
                remember("likes", m.group(1).strip()[:30])

            m = re.search(r"(?:remember that|remember|yaad rakh|yaad rakhna)\s+(.+)", text)
            if m:
                remember(f"note_{len(text) % 100}", m.group(1).strip()[:50])

            m = re.search(r"my\s+([a-zA-Z]+)\s+is\s+([a-zA-Z0-9\s]+)", text)
            if m:
                key = m.group(1).strip()
                value = m.group(2).strip()[:30]
                if key not in ['name']:
                    remember(key, value)
        except Exception as e:
            print(f"[Memory extract] {e}")

    def _load_conversations(self):
        if not os.path.exists(self.conversations_file):
            return
        for encoding in ['utf-8', 'utf-8-sig', 'utf-16', 'latin-1']:
            try:
                with open(self.conversations_file, 'r', encoding=encoding) as f:
                    content = f.read().strip()
                    if not content:
                        return
                    data = json.loads(content)
                    if isinstance(data, list) and len(data) > 0:
                        recent = data[-10:]
                        for msg in recent:
                            if 'role' in msg and 'content' in msg:
                                self.history.append({
                                    'role': msg['role'],
                                    'content': msg['content']
                                })
                    return
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
            except Exception as e:
                print(f"[Brain] Load failed: {e}")
                return
        print("[Brain] Corrupt file, resetting...")
        try:
            with open(self.conversations_file, 'w', encoding='utf-8') as f:
                json.dump([], f)
        except:
            pass

    def _save_message(self, role, content, original=None):
        try:
            data = []
            if os.path.exists(self.conversations_file):
                for encoding in ['utf-8', 'utf-8-sig', 'utf-16']:
                    try:
                        with open(self.conversations_file, 'r', encoding=encoding) as f:
                            content_str = f.read().strip()
                            if content_str:
                                data = json.loads(content_str)
                                if not isinstance(data, list):
                                    data = []
                        break
                    except:
                        continue

            entry = {
                'role': role,
                'content': content,
                'time': datetime.now().isoformat()
            }
            if original and original != content:
                entry['original'] = original

            data.append(entry)
            if len(data) > 200:
                data = data[-200:]

            with open(self.conversations_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Brain] Save failed: {e}")

    def think(self, user_input, auto_pick_model=True):
        original_input = user_input

        try:
            from core.memory import log_neural
            log_neural('think', f"Processing: {user_input[:35]}")
        except:
            pass

        english_input = self._translate_to_english(user_input)
        print(f"[Translator] '{original_input}' -> '{english_input}'")

        if is_blocked(english_input) or is_blocked(original_input):
            print("[Filter] Blocked topic.")
            try:
                from core.memory import log_neural
                log_neural('filter', f"Blocked: {english_input[:30]}")
            except:
                pass
            block_msg = get_block_message()
            self._save_message('user', english_input, original=original_input)
            self._save_message('assistant', block_msg)
            return block_msg

        if auto_pick_model and len(self.available_models) > 1:
            best = self._pick_best_model(english_input)
            if best != self.model:
                print(f"[Brain] Auto-switching: {self.model} -> {best}")
                self.model = best
                try:
                    from core.memory import log_neural
                    log_neural('tools', f"Using {best[:25]}")
                except:
                    pass

        tools_context = self._get_tools_context(english_input)
        if tools_context:
            print("[Tools] Injected.")
            try:
                from core.memory import log_neural
                log_neural('tools', "Fetching system data")
            except:
                pass

        web_context = ""
        if self._needs_web_search(english_input):
            self.refresh_online_status()
            if self.online:
                web_context = self._get_web_context(english_input)
                print("[Web] Search done.")
                try:
                    from core.memory import log_neural
                    log_neural('tools', "Web search performed")
                except:
                    pass
            else:
                web_context = "[OFFLINE] Internet not available.\n\n"

        final_input = tools_context + web_context + english_input
        self.history.append({'role': 'user', 'content': final_input})
        self._save_message('user', english_input, original=original_input)

        try:
            response = ollama.chat(
                model=self.model,
                messages=self.history,
                options={'temperature': 0.8, 'num_predict': 200, 'top_p': 0.9}
            )
            reply = response['message']['content'].strip()

            if is_blocked(reply):
                reply = get_block_message()

            self.history.append({'role': 'assistant', 'content': reply})
            self._save_message('assistant', reply)

            self._extract_memory(original_input)

            if len(self.history) > 22:
                self.history = [self.system_prompt] + self.history[-20:]

            return reply
        except Exception as e:
            return f"Brain error: {str(e)[:120]}"

    def clear_history(self):
        self.history = [self.system_prompt]