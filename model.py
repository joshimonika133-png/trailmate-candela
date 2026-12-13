"""Demo phone-style helpline for trekking guides. Sample data only.

Run:  python model.py
Then open http://localhost:8000
No extra packages or API keys are needed.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Emergency is first so it always wins over the other topics.
TOPICS = [
    ("emergency",
     ["आपत", "मद्दत", "घाइते", "बिरामी", "बेहोस", "सास", "हराए", "emergency", "help", "injured"],
     "यो आपतकालीन अवस्था जस्तो छ। तुरुन्तै प्रहरीलाई १०० मा फोन गर्नुहोस्। "
     "यो डेमो हो, यसले तपाईंलाई कसैसँग जोड्दैन।"),
    ("landslide",
     ["पहिरो", "landslide"],
     "नमूना जानकारी: नमूना गाउँ नजिकको बाटोमा पहिरो गएको छ। यो वास्तविक खबर होइन।"),
    ("flood",
     ["बाढी", "खोला", "flood"],
     "नमूना जानकारी: नमूना खोलामा पानीको सतह बढेको छ। यो वास्तविक चेतावनी होइन।"),
    ("weather",
     ["मौसम", "हिउँ", "पानी पर", "weather", "rain", "snow"],
     "नमूना जानकारी: आज बिहान मौसम सफा र दिउँसो पानी पर्ने सम्भावना छ। "
     "यो वास्तविक पूर्वानुमान होइन।"),
]
UNKNOWN = "मसँग यसको जानकारी छैन। कृपया मौसम, पहिरो वा बाढीबारे सोध्नुहोस्।"


def answer(question):
    text = question.lower()
    for topic, words, reply in TOPICS:
        if any(word in text for word in words):
            return {"topic": topic, "reply": reply}
    return {"topic": "unknown", "reply": UNKNOWN}


PAGE = """<!doctype html>
<html lang="ne">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Guide Helpline Demo</title>
<style>
  body { font-family: sans-serif; max-width: 420px; margin: 20px auto; padding: 0 16px; }
  .warn { background: #fff3cd; color: #000; padding: 8px; border-radius: 6px; }
  button, input { font-size: 16px; padding: 10px; margin: 4px 0; }
  input { width: 100%; box-sizing: border-box; }
  #log p { padding: 8px; border-radius: 6px; background: #eee; color: #000; }
  #log p.emergency { background: #f8d7da; }
</style>
</head>
<body>
<h2>Guide Helpline</h2>
<p class="warn">Demo only. Sample data. Not for safety decisions.</p>
<button id="call">📞 Call</button>
<div id="phone" hidden>
  <button id="mic">🎤 Speak</button>
  <form id="form">
    <input id="q" placeholder="आज मौसम कस्तो छ?" autocomplete="off">
    <button>Send</button>
  </form>
  <div id="log" aria-live="polite"></div>
</div>
<script>
const $ = id => document.getElementById(id);

function show(text, cls) {
  const p = document.createElement("p");
  p.textContent = text;
  if (cls) p.className = cls;
  $("log").prepend(p);
}

function say(text) {
  if (!window.speechSynthesis) return;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = "ne-NP";
  speechSynthesis.cancel();
  speechSynthesis.speak(u);
}

async function ask(question) {
  if (!question.trim()) return;
  try {
    const res = await fetch("/ask", { method: "POST", body: JSON.stringify({ question }) });
    const data = await res.json();
    show("AI: " + data.reply, data.topic);
    show("You: " + question);
    say(data.reply);
  } catch (e) {
    show("Cannot reach the server. Is model.py still running?");
  }
}

$("call").onclick = () => {
  $("phone").hidden = false;
  $("call").hidden = true;
  const hello = "नमस्ते। मौसम, पहिरो वा बाढीबारे सोध्नुहोस्।";
  show("AI: " + hello);
  say(hello);
};

$("form").onsubmit = e => {
  e.preventDefault();
  ask($("q").value);
  $("q").value = "";
};

$("mic").onclick = () => {
  const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Rec) return show("Voice is not supported in this browser. Please type.");
  const rec = new Rec();
  rec.lang = "ne-NP";
  rec.onresult = e => ask(e.results[0][0].transcript);
  rec.onerror = () => show("Could not hear you. Please type.");
  speechSynthesis.cancel();
  rec.start();
};
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send(self, body, content_type):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(PAGE, "text/html")

    def do_POST(self):
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 10000)
            question = str(json.loads(self.rfile.read(length))["question"])
        except (ValueError, KeyError, TypeError):
            self.send_error(400)
            return
        self.send(json.dumps(answer(question), ensure_ascii=False), "application/json")


if __name__ == "__main__":
    print("Open http://localhost:8000  (press Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
