__version__ = "1.0.0"

import threading
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

from modules.security_engine import (
    dns_lookup,
    inspect_website,
    save_report,
)

Window.clearcolor = (0.025, 0.04, 0.08, 1)


class CyberApp(App):

    def build(self):
        self.title = "Cyber Workstation"

        root = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(10)
        )

        header = Label(
            text="[b]CYBER WORKSTATION[/b]\n[color=00D9FF]MOBILE SECURITY COMMAND CENTRE[/color]",
            markup=True,
            font_size="21sp",
            size_hint_y=None,
            height=dp(85)
        )
        root.add_widget(header)

        self.status = Label(
            text="SYSTEM READY | ANDROID EDITION",
            color=(0.2, 1, 0.65, 1),
            size_hint_y=None,
            height=dp(30)
        )
        root.add_widget(self.status)

        self.target = TextInput(
            hint_text="Enter a domain or HTTPS website",
            multiline=False,
            size_hint_y=None,
            height=dp(52),
            font_size="16sp"
        )
        root.add_widget(self.target)

        self.result = TextInput(
            text="Welcome to Cyber Workstation.\n\n"
                 "Choose DNS Intelligence or Website Security "
                 "to begin an assessment.",
            readonly=True,
            multiline=True,
            font_size="13sp",
            background_color=(0.06, 0.09, 0.15, 1),
            foreground_color=(0.8, 0.9, 1, 1)
        )
        root.add_widget(self.result)

        buttons = [
            ("DNS INTELLIGENCE", self.run_dns),
            ("WEBSITE SECURITY", self.run_website),
            ("CLEAR RESULTS", self.clear_results),
        ]

        for caption, callback in buttons:
            button = Button(
                text=caption,
                size_hint_y=None,
                height=dp(48),
                background_normal="",
                background_color=(0.0, 0.35, 0.55, 1),
                color=(1, 1, 1, 1),
                font_size="14sp"
            )
            button.bind(on_release=callback)
            root.add_widget(button)

        self.footer = Label(
            text="AUTHORIZED SECURITY TESTING ONLY",
            size_hint_y=None,
            height=dp(28),
            font_size="10sp",
            color=(0.4, 0.65, 0.8, 1)
        )
        root.add_widget(self.footer)

        return root

    def run_dns(self, instance):
        self.run_task(dns_lookup)

    def run_website(self, instance):
        self.run_task(inspect_website)

    def run_task(self, function):
        target = self.target.text.strip()

        if not target:
            self.status.text = "Enter a target first."
            return

        self.status.text = "ASSESSMENT RUNNING..."
        self.result.text = "Please wait. Inspecting target..."

        def worker():
            try:
                report = function(target)
                destination = save_report(
                    report,
                    Path(self.user_data_dir) / "reports"
                )
                output = report + "\n\nSaved report:\n" + destination
                Clock.schedule_once(
                    lambda dt: self.show_result(output), 0
                )
            except Exception as error:
                message = f"Assessment error:\n{error}"
                Clock.schedule_once(
                    lambda dt: self.show_result(message), 0
                )

        threading.Thread(target=worker, daemon=True).start()

    def show_result(self, output):
        self.result.text = output
        self.status.text = "ASSESSMENT FINISHED"

    def clear_results(self, instance):
        self.result.text = "Results cleared."
        self.status.text = "SYSTEM READY"


if __name__ == "__main__":
    CyberApp().run()
