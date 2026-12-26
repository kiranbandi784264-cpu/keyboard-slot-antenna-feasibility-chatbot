#!/usr/bin/env python3
"""Zero-install browser chatbot for spec_dialogue.py using Python's built-in http.server."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from spec_dialogue import QUESTIONS, confirm_text, final, next_question

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, interactive-widget=resizes-content">
<title>Keyboard Slot Antenna Feasibility Chatbot</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100dvh; overflow: hidden;
    font-family: system-ui, -apple-system, sans-serif;
    background: #0f172a; color: #e2e8f0;
    display: flex; justify-content: center;
  }
  .app {
    width: 100%; max-width: 720px; display: flex; flex-direction: column;
    height: 100dvh; overflow: hidden; background: #1e293b;
    border-left: 1px solid #334155; border-right: 1px solid #334155;
  }
  header {
    flex-shrink: 0;
    padding: 10px 14px; border-bottom: 1px solid #334155;
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    background: #0f172a;
  }
  header h1 { margin: 0; font-size: 14px; font-weight: 600; line-height: 1.2; }
  header button {
    flex-shrink: 0;
    background: #334155; color: #e2e8f0; border: none; border-radius: 6px;
    padding: 6px 10px; cursor: pointer; font-size: 12px;
  }
  header button:hover { background: #475569; }
  #chat {
    flex: 1; min-height: 0; overflow-y: auto; padding: 12px 14px;
    display: flex; flex-direction: column; gap: 10px;
  }
  .msg {
    max-width: 86%; padding: 9px 12px; border-radius: 12px; line-height: 1.4;
    font-size: 14px; white-space: pre-wrap; word-break: break-word;
  }
  .bot { align-self: flex-start; background: #334155; color: #f8fafc; border-bottom-left-radius: 4px; }
  .user { align-self: flex-end; background: #2563eb; color: #ffffff; border-bottom-right-radius: 4px; }
  form {
    flex-shrink: 0;
    display: flex; gap: 8px; padding: 10px 12px; border-top: 1px solid #334155; background: #0f172a;
  }
  input {
    flex: 1; min-width: 0; padding: 9px 12px; border-radius: 8px; border: 1px solid #475569;
    background: #1e293b; color: #f8fafc; font-size: 16px; outline: none;
  }
  input:focus { border-color: #3b82f6; }
  button[type="submit"] {
    flex-shrink: 0;
    background: #2563eb; color: #fff; border: none; border-radius: 8px;
    padding: 0 14px; font-size: 14px; font-weight: 500; cursor: pointer;
  }
  button[type="submit"]:hover { background: #1d4ed8; }
  .options {
    flex-shrink: 0;
    display: flex; flex-wrap: wrap; gap: 6px; padding: 0 12px 8px 12px; background: #1e293b;
  }
  .opt-btn {
    background: #334155; color: #e2e8f0; border: 1px solid #475569; border-radius: 16px;
    padding: 5px 12px; font-size: 12px; cursor: pointer;
  }
  .opt-btn:hover { background: #475569; border-color: #60a5fa; }
</style>
</head>
<body>
<div class="app">
  <header>
    <h1>Keyboard Slot Antenna Feasibility Chatbot</h1>
    <button type="button" onclick="resetChat()">New Spec</button>
  </header>
  <div id="chat"></div>
  <div id="options" class="options"></div>
  <form id="form">
    <input id="input" type="text" placeholder="Type your answer..." autocomplete="off" autofocus />
    <button type="submit">Send</button>
  </form>
</div>
<script>
let state = { spec: {}, awaitingConfirm: false, done: false };
const chat = document.getElementById('chat');
const optionsDiv = document.getElementById('options');
const input = document.getElementById('input');

function addMsg(text, who) {
  const div = document.createElement('div');
  div.className = 'msg ' + who;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

function renderOptions(opts) {
  optionsDiv.innerHTML = '';
  (opts || []).forEach(opt => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'opt-btn';
    btn.textContent = opt.label;
    btn.onclick = () => {
      addMsg(opt.value, 'user');
      sendToServer(opt.value);
    };
    optionsDiv.appendChild(btn);
  });
}

async function sendToServer(message) {
  const res = await fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, state })
  });
  const data = await res.json();
  state = data.state;
  addMsg(data.reply, 'bot');
  renderOptions(data.options);
}

function resetChat() {
  chat.innerHTML = '';
  state = { spec: {}, awaitingConfirm: false, done: false };
  sendToServer('');
  input.focus();
}

document.getElementById('form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  addMsg(text, 'user');
  input.value = '';
  await sendToServer(text);
});

resetChat();
</script>
</body>
</html>
"""


HINTS = {
    "freq_ghz": (
        "Realistic: 2.45 GHz (Bluetooth/Wi-Fi ISM).",
        [{"label": "2.45 GHz (BLE/Wi-Fi)", "value": "2.45"}, {"label": "2.4 GHz", "value": "2.4"}],
    ),
    "need_bw": (
        "Realistic: 83.5 MHz (full 2.4–2.4835 GHz BLE band) or 40–100 MHz.",
        [{"label": "83.5 MHz (Full BLE)", "value": "83.5"}, {"label": "40 MHz", "value": "40"}, {"label": "100 MHz", "value": "100"}],
    ),
    "max_depth": (
        "Realistic: 5–15 mm (5 mm usually fails, 7.5–10 mm is typical).",
        [{"label": "5 mm", "value": "5"}, {"label": "7.5 mm", "value": "7.5"}, {"label": "10 mm", "value": "10"}, {"label": "12 mm", "value": "12"}],
    ),
    "max_slot": (
        "Realistic: 68–80 mm for 2.45 GHz half-wave slot.",
        [{"label": "68 mm", "value": "68"}, {"label": "72 mm", "value": "72"}, {"label": "77 mm", "value": "77"}, {"label": "80 mm", "value": "80"}],
    ),
    "min_eff": (
        "Realistic: 30–60% (or skip).",
        [{"label": "40%", "value": "40"}, {"label": "50%", "value": "50"}, {"label": "Skip", "value": "skip"}],
    ),
    "s11_db": (
        "Realistic: -10 dB (standard) or -6 dB (relaxed, or skip).",
        [{"label": "-10 dB", "value": "-10"}, {"label": "-6 dB", "value": "-6"}, {"label": "Skip", "value": "skip"}],
    ),
}


def format_question(spec):
    for k, q in QUESTIONS:
        if k not in spec:
            hint, opts = HINTS.get(k, ("", []))
            return (f"{q}\n({hint})" if hint else q), opts
    return None, []


def parse_value(key, text):
    cleaned = text.strip().lower()
    if key in ("min_eff", "s11_db") and cleaned in ("skip", "-", ""):
        return "-"
    num_str = "".join(c for c in text if c in "0123456789.-")
    return float(num_str)


def handle_chat(message, state):
    spec = state.get("spec", {})
    awaiting_confirm = state.get("awaitingConfirm", False)
    done = state.get("done", False)
    msg = message.strip()

    if done:
        spec = {}
        awaiting_confirm = False
        done = False
        if msg.lower() in ("", "new", "reset", "restart"):
            q, opts = format_question(spec)
            return q, {"spec": spec, "awaitingConfirm": False, "done": False}, opts

    if not msg and not spec and not awaiting_confirm:
        q, opts = format_question(spec)
        return q, {"spec": spec, "awaitingConfirm": False, "done": False}, opts

    if awaiting_confirm:
        low = msg.lower()
        if low in ("y", "yes", "correct", "ok", "confirm"):
            verdict = final(spec, confirmed=True)
            return (
                f"{verdict}\n\n(Type anything or click 'New Spec' to check another design.)",
                {"spec": spec, "awaitingConfirm": False, "done": True},
                [{"label": "New Spec", "value": "new"}],
            )
        if low in ("n", "no", "cancel", "reset"):
            spec = {}
            q, opts = format_question(spec)
            return (
                f"Okay, let's start over.\n{q}",
                {"spec": spec, "awaitingConfirm": False, "done": False},
                opts,
            )
        return (
            "Please reply 'yes' to confirm or 'no' to start over.",
            {"spec": spec, "awaitingConfirm": True, "done": False},
            [{"label": "Yes, confirm", "value": "yes"}, {"label": "No, start over", "value": "no"}],
        )

    # Find the current unanswered question
    current_key = None
    for k, _ in QUESTIONS:
        if k not in spec:
            current_key = k
            break

    if current_key is not None:
        try:
            spec[current_key] = parse_value(current_key, msg)
        except ValueError:
            q, opts = format_question(spec)
            return (
                f"Please enter a valid number (or 'skip' for optional fields).\n{q}",
                {"spec": spec, "awaitingConfirm": False, "done": False},
                opts,
            )

    q, opts = format_question(spec)
    if q is not None:
        return q, {"spec": spec, "awaitingConfirm": False, "done": False}, opts

    return (
        f"{confirm_text(spec)} (yes/no)",
        {"spec": spec, "awaitingConfirm": True, "done": False},
        [{"label": "Yes, confirm", "value": "yes"}, {"label": "No, start over", "value": "no"}],
    )


class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/chat":
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            reply, new_state, options = handle_chat(payload.get("message", ""), payload.get("state", {}))
            body = json.dumps({"reply": reply, "state": new_state, "options": options}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), ChatHandler)
    print("Antenna Spec Chatbot running at http://127.0.0.1:8000")
    server.serve_forever()
