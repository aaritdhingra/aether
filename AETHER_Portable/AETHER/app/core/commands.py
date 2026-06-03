"""Slash commands handler for AETHER."""

import json
import random
import subprocess
import threading
import time
from datetime import datetime


class Commands:
    def __init__(self, brain, log_widget):
        self.brain = brain
        self.log = log_widget
        self.commands = {
            '/help':    self.cmd_help,
            '/clear':   self.cmd_clear,
            '/reset':   self.cmd_reset,
            '/history': self.cmd_history,
            '/time':    self.cmd_time,
            '/date':    self.cmd_date,
            '/online':  self.cmd_online,
            '/model':   self.cmd_model,
            '/about':   self.cmd_about,
            '/admin':   self.cmd_admin_info,
            '/say':     self.cmd_say,
            '/weather': self.cmd_weather,
            '/open':    self.cmd_open,
            '/roll':    self.cmd_roll,
            '/coin':    self.cmd_coin,
            '/timer':   self.cmd_timer,
            '/joke':    self.cmd_joke,
            '/specs':   self.cmd_specs,
            '/mics':    self.cmd_mics,
        }

        self.descriptions = {
            '/help':    'Show this list',
            '/clear':   'Clear the conversation log',
            '/reset':   'Reset AETHER memory',
            '/history': 'Show last 5 messages',
            '/time':    'Show current time',
            '/date':    "Show today's date",
            '/online':  'Check internet status',
            '/model':   'Show active AI model',
            '/about':   'About AETHER',
            '/admin':   'Show admin mode status',
            '/say':     'Make AETHER repeat your text',
            '/weather': 'Get weather. Usage: /weather <city>',
            '/open':    'Open an app. Usage: /open <name>',
            '/roll':    'Roll a dice. /roll or /roll 100',
            '/coin':    'Toss a coin',
            '/timer':   'Set timer in seconds. /timer 60',
            '/joke':    'Tell a random joke',
            '/specs':   'Show full system specs',
            '/mics':    'List available microphones',
        }

    def is_command(self, text):
        return text.strip().startswith('/')

    def handle(self, text):
        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        handler = self.commands.get(cmd)
        if handler:
            return handler(arg)
        return f"Unknown command: {cmd}. Type /help for the list."

    # ============== COMMAND HANDLERS ==============

    def cmd_help(self, arg):
        lines = ["Available commands:"]
        for cmd, desc in self.descriptions.items():
            lines.append(f"  {cmd:<10} — {desc}")
        lines.append("")
        lines.append("Special: ?admin <password>  — toggle admin mode")
        return "\n".join(lines)

    def cmd_clear(self, arg):
        self.log.clear_log()
        return "Conversation log cleared."

    def cmd_reset(self, arg):
        self.brain.clear_history()
        try:
            with open(self.brain.conversations_file, 'w', encoding='utf-8') as f:
                json.dump([], f)
        except:
            pass
        return "AETHER memory reset. Fresh start, sir!"

    def cmd_history(self, arg):
        try:
            with open(self.brain.conversations_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if not data:
                return "No history yet."
            recent = data[-5:]
            lines = ["Last 5 messages:"]
            for m in recent:
                role = m.get('role', '?').upper()
                content = m.get('content', '')[:80]
                lines.append(f"  [{role}] {content}")
            return "\n".join(lines)
        except Exception as e:
            return f"Could not read history: {e}"

    def cmd_time(self, arg):
        return f"Current time: {datetime.now().strftime('%I:%M:%S %p')}"

    def cmd_date(self, arg):
        return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}"

    def cmd_online(self, arg):
        from core.internet import Internet
        return "✅ Online" if Internet.is_online() else "❌ Offline"

    def cmd_model(self, arg):
        return f"Active model: {self.brain.model}"

    def cmd_about(self, arg):
        return (
            "AETHER — Your local AI partner.\n"
            "Powered by Ollama. Built with PyQt6.\n"
            "Speak any language, get English replies."
        )

    def cmd_admin_info(self, arg):
        from core.filters import is_admin
        status = "🔓 ON" if is_admin() else "🔒 OFF"
        return (
            f"Admin Mode: {status}\n"
            f"To enable: type  ?admin <password>\n"
            f"To disable: type  ?admin off\n"
            f"(Auto-resets when app restarts)"
        )

    def cmd_say(self, arg):
        if not arg:
            return "Usage: /say <your text>"
        return f"AETHER says: {arg}"

    def cmd_weather(self, arg):
        if not arg:
            return "Usage: /weather <city>\nExample: /weather mumbai"
        from core.internet import Internet
        if not Internet.is_online():
            return "❌ No internet. Can't fetch weather."
        result = Internet.get_weather(arg)
        if result:
            return result
        return f"Could not find weather for '{arg}'"

    def cmd_open(self, arg):
        if not arg:
            return ("Usage: /open <app>\n"
                    "Examples: /open notepad, /open chrome, /open calc")
        app = arg.lower().strip()
        apps = {
            'notepad': 'notepad.exe', 'calc': 'calc.exe',
            'calculator': 'calc.exe', 'paint': 'mspaint.exe',
            'mspaint': 'mspaint.exe', 'chrome': 'chrome.exe',
            'browser': 'chrome.exe', 'edge': 'msedge.exe',
            'firefox': 'firefox.exe', 'cmd': 'cmd.exe',
            'terminal': 'cmd.exe', 'powershell': 'powershell.exe',
            'explorer': 'explorer.exe', 'files': 'explorer.exe',
            'task': 'taskmgr.exe', 'taskmgr': 'taskmgr.exe',
            'settings': 'ms-settings:', 'word': 'winword.exe',
            'excel': 'excel.exe', 'vscode': 'code',
            'code': 'code', 'spotify': 'spotify.exe',
        }
        cmd = apps.get(app, app)
        try:
            subprocess.Popen(cmd, shell=True)
            return f"✅ Opening {app}..."
        except Exception as e:
            return f"❌ Failed to open {app}: {e}"

    def cmd_roll(self, arg):
        try:
            max_val = int(arg) if arg else 6
            if max_val < 1:
                return "Give me a positive number, sir."
            result = random.randint(1, max_val)
            return f"🎲 Rolled: {result} (out of {max_val})"
        except ValueError:
            return "Usage: /roll  or  /roll <max_number>"

    def cmd_coin(self, arg):
        return f"🪙 {random.choice(['Heads', 'Tails'])}"

    def cmd_timer(self, arg):
        try:
            seconds = int(arg)
            if seconds < 1:
                return "Give me a positive number of seconds."
        except (ValueError, TypeError):
            return "Usage: /timer <seconds>\nExample: /timer 60"

        def alert():
            time.sleep(seconds)
            try:
                self.log.add_entry("SYS", f"⏰ Timer done! ({seconds}s elapsed)")
            except:
                pass

        threading.Thread(target=alert, daemon=True).start()

        if seconds >= 60:
            mins = seconds // 60
            secs = seconds % 60
            return f"⏰ Timer set for {mins}m {secs}s."
        return f"⏰ Timer set for {seconds} seconds."

    def cmd_joke(self, arg):
        jokes = [
            "Why don't programmers like nature? Too many bugs!",
            "Why did the developer go broke? He used up all his cache.",
            "There are 10 types of people: those who understand binary and those who don't.",
            "I would tell you a UDP joke, but you might not get it.",
            "Why do Python devs wear glasses? Because they can't C.",
            "How many programmers does it take to change a light bulb? None — that's a hardware problem.",
            "A SQL query walks into a bar, walks up to two tables and asks: 'Can I join you?'",
            "Debugging: being the detective in a crime movie where you are also the murderer.",
            "Why was the JavaScript developer sad? Because he didn't 'null' how to express his feelings.",
        ]
        return f"😂 {random.choice(jokes)}"

    def cmd_specs(self, arg):
        import platform
        try:
            import psutil
        except ImportError:
            return "psutil not installed."

        lines = ["═══ SYSTEM SPECS ═══"]
        lines.append(f"OS:        {platform.system()} {platform.release()}")
        lines.append(f"Version:   {platform.version()[:50]}")
        lines.append(f"Machine:   {platform.machine()}")
        proc = platform.processor()
        if proc:
            lines.append(f"Processor: {proc[:60]}")

        mem = psutil.virtual_memory()
        lines.append(f"RAM:       {mem.total / (1024**3):.1f} GB total")
        lines.append(f"CPU Cores: {psutil.cpu_count(logical=False)} physical, "
                     f"{psutil.cpu_count()} logical")
        lines.append(f"CPU Use:   {psutil.cpu_percent(interval=0.3)}%")
        lines.append(f"RAM Use:   {mem.percent}%")

        try:
            bat = psutil.sensors_battery()
            if bat:
                charge = "charging ⚡" if bat.power_plugged else "on battery"
                lines.append(f"Battery:   {bat.percent}% ({charge})")
        except:
            pass

        try:
            disk = psutil.disk_usage('/')
            lines.append(f"Disk:      {disk.used/(1024**3):.0f} / "
                         f"{disk.total/(1024**3):.0f} GB ({disk.percent}%)")
        except:
            pass

        return "\n".join(lines)

    def cmd_mics(self, arg):
        """List all detected microphones."""
        try:
            from core.voice import Voice
            mics = Voice.list_microphones()
            if not mics:
                return "🔇 No microphones detected. Try plugging in headphones and run /mics again."

            lines = [f"🎙 {len(mics)} microphone(s) detected:"]
            for idx, name in mics:
                lines.append(f"  [{idx}] {name[:60]}")
            lines.append("")
            lines.append("To select: Settings → Voice → Microphone dropdown")
            lines.append("Or click 'Refresh Mics' button in settings.")
            return "\n".join(lines)
        except Exception as e:
            return f"Failed to list mics: {e}"