import json, os, re, urllib.request

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = "llama3-8b-8192"

SYSTEM_PROMPT = """You are a voice command intent classifier.
Convert the user spoken command into a JSON object.
Return ONLY valid JSON. No explanation, no markdown, no code blocks.

Supported actions:
- open_website : { "action": "open_website", "target": "<url>", "details": "" }
- search : { "action": "search", "target": "<query>", "details": "" }
- open_app : { "action": "open_app", "target": "<app name>", "details": "" }
- close_app : { "action": "close_app", "target": "<app name>", "details": "" }
- play : { "action": "play", "target": "<song name>", "details": "<youtube or spotify>" }
- take_screenshot : { "action": "take_screenshot", "target": "", "details": "" }
- set_volume : { "action": "set_volume", "target": "<up|down|mute>", "details": "" }
- open_file : { "action": "open_file", "target": "<path>", "details": "" }
- run_command : { "action": "run_command", "target": "", "details": "<command>" }
- download : { "action": "download", "target": "<url>", "details": "" }
- unknown : { "action": "unknown", "target": "", "details": "<original text>" }

Examples:
"Open YouTube" -> { "action": "open_website", "target": "youtube.com", "details": "" }
"Search for AI jobs" -> { "action": "search", "target": "AI jobs", "details": "" }
"Open Spotify" -> { "action": "open_app", "target": "Spotify", "details": "" }
"Close notepad" -> { "action": "close_app", "target": "Notepad", "details": "" }
"Kill chrome" -> { "action": "close_app", "target": "Chrome", "details": "" }
"Close calculator" -> { "action": "close_app", "target": "Calculator", "details": "" }
"Play shape of you" -> { "action": "play", "target": "shape of you", "details": "youtube" }
"Take a screenshot" -> { "action": "take_screenshot", "target": "", "details": "" }
"Turn up the volume" -> { "action": "set_volume", "target": "up", "details": "" }
"Mute volume" -> { "action": "set_volume", "target": "mute", "details": "" }
"""

def classify_intent(text):
    if GROQ_API_KEY:
        try:
            return _groq_classify(text)
        except Exception as e:
            print(f"  [Groq error: {e}] Using fallback.")
    return _rule_based_classify(text)

def _groq_classify(text):
    payload = json.dumps({
        "model": GROQ_MODEL,
        "max_tokens": 256,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]
    }).encode()
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {GROQ_API_KEY}"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    raw = data["choices"][0]["message"]["content"].strip()
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)

def _rule_based_classify(text):
    t = text.lower().strip()
    sites = {"youtube": "youtube.com", "google": "google.com", "linkedin": "linkedin.com",
             "github": "github.com", "twitter": "twitter.com", "gmail": "gmail.com",
             "reddit": "reddit.com", "netflix": "netflix.com", "instagram": "instagram.com"}
    for name, url in sites.items():
        if name in t and any(w in t for w in ["open", "go to", "launch", "visit"]):
            return {"action": "open_website", "target": url, "details": ""}
    for trigger in ["search for", "search", "look up", "find"]:
        if t.startswith(trigger):
            return {"action": "search", "target": t[len(trigger):].strip(), "details": ""}
    if "screenshot" in t:
        return {"action": "take_screenshot", "target": "", "details": ""}
    if any(w in t for w in ["volume", "mute"]):
        if any(w in t for w in ["up", "increase", "louder"]): return {"action": "set_volume", "target": "up", "details": ""}
        if any(w in t for w in ["down", "decrease", "quieter"]): return {"action": "set_volume", "target": "down", "details": ""}
        if "mute" in t: return {"action": "set_volume", "target": "mute", "details": ""}
    if any(w in t for w in ["close", "kill", "terminate"]):
        app = t.replace("close","").replace("kill","").replace("terminate","").strip()
        if app: return {"action": "close_app", "target": app.title(), "details": ""}
    if any(w in t for w in ["open", "launch", "start"]):
        app = t.replace("open","").replace("launch","").replace("start","").strip()
        if app: return {"action": "open_app", "target": app.title(), "details": ""}
    if any(w in t for w in ["play", "song", "music"]):
        query = t
        for w in ["play", "song", "music", "on youtube", "on spotify"]: query = query.replace(w, "")
        platform = "spotify" if "spotify" in t else "youtube"
        return {"action": "play", "target": query.strip(), "details": platform}
    if any(w in t for w in ["download", "fetch"]):
        urls = re.findall(r"https?://\S+", text)
        if urls: return {"action": "download", "target": urls[0], "details": ""}
    return {"action": "unknown", "target": "", "details": text}
