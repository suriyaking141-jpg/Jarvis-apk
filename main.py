import datetime
import json
import time
import urllib.request
from urllib.error import HTTPError

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

API_KEY = os.getenv("GEMINI_API_KEY", "")
  # Unga actual API key-ah inga vachukonga
MODEL_NAME = "gemini-3.5-flash-lite"


def ask_gemini(prompt: str, history: list[str]) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{MODEL_NAME}:generateContent?key={API_KEY}"
    )
    recent = "\n".join(history[-6:])
    full_prompt = (
        "You are Jarvis, a friendly, practical, and direct AI assistant. "
        "Reply ONLY in natural Tanglish (Tamil written in English letters, keeping tech words like API, file, save, run, APK in English). "
        "Be warm, concise, and step-by-step when helping, with zero lecturing.\n"
        f"Recent chat:\n{recent}\nUser: {prompt}"
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": full_prompt}
                ]
            }
        ]
    }

    for attempt in range(3):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except HTTPError as e:
            if e.code == 503 and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise


class JarvisUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=12, spacing=10, **kwargs)
        self.chat_log = []

        self.history = Label(
            text="Jarvis Ready! Time / Commands / Questions kelunga.\n",
            size_hint_y=None,
            halign="left",
            valign="top",
        )
        self.history.bind(texture_size=self._update_height)

        scroll = ScrollView(size_hint=(1, 0.85))
        scroll.add_widget(self.history)
        self.add_widget(scroll)

        row = BoxLayout(size_hint_y=None, height=55, spacing=8)
        self.input_box = TextInput(hint_text="Type command or question...", multiline=False)
        send_btn = Button(text="Send", size_hint_x=0.3)
        send_btn.bind(on_press=self.handle_send)

        row.add_widget(self.input_box)
        row.add_widget(send_btn)
        self.add_widget(row)

    def _update_height(self, instance, value):
        instance.height = value[1]
        instance.text_size = (self.width - 24, None)

    def handle_send(self, _instance):
        query = self.input_box.text.strip()
        if not query:
            return
        self.input_box.text = ""
        self.history.text += f"\nYou: {query}"

        q = query.lower()
        if "time" in q:
            now = datetime.datetime.now().strftime("%I:%M %p")
            reply = f"Ippo time {now}"
        else:
            try:
                reply = ask_gemini(query, self.chat_log)
                self.chat_log.append(f"You: {query}")
                self.chat_log.append(f"Jarvis: {reply}")
            except Exception as e:
                reply = f"Error: {e}"

        self.history.text += f"\nJarvis: {reply}\n"


class JarvisApp(App):
    def build(self):
        self.title = "Jarvis"
        return JarvisUI()


if __name__ == "__main__":
    JarvisApp().run()
