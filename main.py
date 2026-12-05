__version__ = "1.0.0"

from time import perf_counter
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout

KV = """
<MainUI>:
    orientation: "vertical"
    padding: "20dp"
    spacing: "12dp"
    Label:
        text: "৬-ডিজিট Password Simulator"
        font_size: "22sp"
        bold: True
        size_hint_y: None
        height: "48dp"
    Label:
        text: "শুধু স্থানীয় ডেমো—কোনো বাইরের অ্যাপ বা ডিভাইসে চেষ্টা পাঠায় না।"
        text_size: self.width, None
        halign: "center"
        size_hint_y: None
        height: "48dp"
    TextInput:
        id: target
        hint_text: "ডেমোর জন্য ৬টি সংখ্যা লিখুন"
        multiline: False
        input_filter: "int"
        max_text_length: 6
        font_size: "22sp"
        size_hint_y: None
        height: "52dp"
    Label:
        text: root.current_guess
        font_size: "34sp"
        bold: True
        size_hint_y: None
        height: "58dp"
    ProgressBar:
        max: 100
        value: root.progress
        size_hint_y: None
        height: "18dp"
    Label:
        text: "অগ্রগতি: " + str(round(root.progress, 2)) + "%"
        size_hint_y: None
        height: "28dp"
    Label:
        text: "চেষ্টা: " + format(root.tries, ",")
        size_hint_y: None
        height: "28dp"
    Label:
        text: "সময়: " + root.elapsed_text
        size_hint_y: None
        height: "28dp"
    BoxLayout:
        size_hint_y: None
        height: "52dp"
        spacing: "8dp"
        Button:
            text: "Start"
            on_release: root.start_demo()
        Button:
            text: "Stop"
            on_release: root.stop_demo()
        Button:
            text: "Reset"
            on_release: root.reset_demo()
    Label:
        text: root.status
        text_size: self.width, None
        halign: "center"
        valign: "middle"
"""

class MainUI(BoxLayout):
    current_guess = StringProperty("------")
    progress = NumericProperty(0)
    tries = NumericProperty(0)
    elapsed_text = StringProperty("0.0 সেকেন্ড")
    status = StringProperty("একটি কাল্পনিক ৬-ডিজিট নম্বর দিয়ে Start চাপুন।")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._event = None
        self._next = 0
        self._target = ""
        self._started = 0.0
        self._running = False

    def start_demo(self):
        if self._running:
            return
        target = self.ids.target.text.strip()
        if len(target) != 6 or not target.isdigit():
            self.status = "অনুগ্রহ করে ঠিক ৬টি সংখ্যা লিখুন।"
            return
        self._target = target
        self._next = 0
        self.tries = 0
        self.progress = 0
        self.current_guess = "000000"
        self._started = perf_counter()
        self._running = True
        self.ids.target.disabled = True
        self.status = "সিমুলেশন চলছে…"
        self._event = Clock.schedule_interval(self._tick, 0.02)

    def _tick(self, dt):
        if not self._running:
            return False
        end = min(self._next + 300, 1_000_000)
        for number in range(self._next, end):
            guess = f"{number:06d}"
            self.tries += 1
            self.current_guess = guess
            if guess == self._target:
                self.progress = self.tries / 1_000_000 * 100
                self._update_elapsed()
                self._finish("মিল পাওয়া গেছে! ডেমো নিজে থেকেই থেমেছে।")
                return False
        self._next = end
        self.progress = self.tries / 1_000_000 * 100
        self._update_elapsed()
        if self._next >= 1_000_000:
            self._finish("সব সম্ভাবনা পরীক্ষা হয়েছে; কোনো মিল পাওয়া যায়নি।")
            return False
        return True

    def _update_elapsed(self):
        self.elapsed_text = f"{perf_counter() - self._started:.1f} সেকেন্ড"

    def _finish(self, message):
        self._running = False
        if self._event is not None:
            self._event.cancel()
            self._event = None
        self.ids.target.disabled = False
        self.status = message

    def stop_demo(self):
        if self._running:
            self._update_elapsed()
            self._finish("সিমুলেশন বন্ধ করা হয়েছে।")

    def reset_demo(self):
        self.stop_demo()
        self._next = 0
        self.tries = 0
        self.progress = 0
        self.current_guess = "------"
        self.elapsed_text = "0.0 সেকেন্ড"
        self.ids.target.text = ""
        self.status = "রিসেট হয়েছে। নতুন ডেমো নম্বর লিখুন।"

class PasswordSimulatorApp(App):
    def build(self):
        Builder.load_string(KV)
        return MainUI()

if __name__ == "__main__":
    PasswordSimulatorApp().run()
