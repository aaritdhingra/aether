import socket
import requests
from urllib.parse import quote
import re


class Internet:
    """Internet utilities — connectivity check, web search, weather."""

    @staticmethod
    def is_online(timeout=2):
        try:
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
            return True
        except:
            return False

    # ---------- WEATHER ----------
    @staticmethod
    def get_weather(city):
        """Free weather from wttr.in — no API key needed."""
        try:
            url = f"https://wttr.in/{quote(city)}?format=j1"
            r = requests.get(url, timeout=10, headers={'User-Agent': 'curl/8'})
            if r.status_code == 200:
                data = r.json()
                current = data['current_condition'][0]
                area = data['nearest_area'][0]
                city_name = area['areaName'][0]['value']
                country = area['country'][0]['value']
                temp_c = current['temp_C']
                feels_c = current['FeelsLikeC']
                desc = current['weatherDesc'][0]['value']
                humidity = current['humidity']
                wind = current['windspeedKmph']
                return (
                    f"Weather in {city_name}, {country}: {desc}. "
                    f"Temperature {temp_c}°C (feels like {feels_c}°C). "
                    f"Humidity {humidity}%, wind {wind} km/h."
                )
            return None
        except Exception as e:
            print(f"[Weather] Failed: {e}")
            return None

    # ---------- DUCKDUCKGO INSTANT ANSWER ----------
    @staticmethod
    def ddg_instant(query):
        """DuckDuckGo Instant Answer API (free, no key)."""
        try:
            url = f"https://api.duckduckgo.com/?q={quote(query)}&format=json&no_html=1&skip_disambig=1"
            r = requests.get(url, timeout=8, headers={'User-Agent': 'Mozilla/5.0'})
            if r.status_code == 200:
                data = r.json()
                # Try abstract first
                if data.get('AbstractText'):
                    return data['AbstractText']
                if data.get('Answer'):
                    return data['Answer']
                if data.get('Definition'):
                    return data['Definition']
                # Related topics
                if data.get('RelatedTopics'):
                    topics = []
                    for t in data['RelatedTopics'][:3]:
                        if isinstance(t, dict) and t.get('Text'):
                            topics.append(t['Text'])
                    if topics:
                        return ' | '.join(topics)
            return None
        except Exception as e:
            print(f"[DDG] Failed: {e}")
            return None

    # ---------- HTML SEARCH (fallback) ----------
    @staticmethod
    def search_web(query, num_results=3):
        try:
            url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            r = requests.get(url, headers=headers, timeout=8)
            if r.status_code != 200:
                return []
            results = []
            pattern = re.compile(
                r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
                re.DOTALL
            )
            for match in pattern.finditer(r.text):
                title = re.sub(r'<.*?>', '', match.group(2)).strip()
                snippet = re.sub(r'<.*?>', '', match.group(3)).strip()
                if title and snippet:
                    results.append({'title': title, 'snippet': snippet})
                if len(results) >= num_results:
                    break
            return results
        except Exception as e:
            print(f"[Search] Failed: {e}")
            return []

    # ---------- SMART ANSWER (auto chooses best source) ----------
    @staticmethod
    def smart_answer(query):
        """Try multiple sources for best result."""
        q_lower = query.lower()

        # Weather detection
        weather_match = re.search(r'weather\s+(?:in|of|at|for)?\s*([a-zA-Z\s]+)', q_lower)
        if not weather_match:
            weather_match = re.search(r'([a-zA-Z\s]+)\s+weather', q_lower)
        if weather_match:
            city = weather_match.group(1).strip()
            # Clean common words
            for w in ['the', 'today', 'now', 'currently', 'tell', 'me']:
                city = re.sub(rf'\b{w}\b', '', city).strip()
            if city:
                w = Internet.get_weather(city)
                if w:
                    return w

        # Try DDG instant
        ddg = Internet.ddg_instant(query)
        if ddg:
            return ddg

        # Fallback: HTML search
        results = Internet.search_web(query, num_results=3)
        if results:
            summary = ""
            for i, r in enumerate(results, 1):
                summary += f"{i}. {r['title']}: {r['snippet']}\n"
            return summary.strip()

        return None