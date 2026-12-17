import os
import wave
import math
import struct
import random
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.clock import Clock

# Light Green Background
Window.clearcolor = (0.56, 0.93, 0.56, 1)


def create_beep_wav(filename, freq=600, duration=0.08):
    """Android par bina external file ke beep sound banane ke liye WAV file banata hai."""
    if os.path.exists(filename):
        return
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    with wave.open(filename, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for i in range(n_samples):
            val = int(16000.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
            wav_file.writeframes(struct.pack("<h", val))


class TicTacToeApp(App):
    def build(self):
        self.player = "X"
        self.vs_ai = True
        self.sound_on = True
        self.over = False
        self.busy = False
        self.btns = [[None] * 3 for _ in range(3)]

        # Sound files generate aur load karein
        create_beep_wav("tap.wav", freq=650, duration=0.07)
        create_beep_wav("win.wav", freq=950, duration=0.25)
        self.tap_sound = SoundLoader.load("tap.wav")
        self.win_sound = SoundLoader.load("win.wav")

        root = BoxLayout(orientation="vertical", padding=20, spacing=15)

        # Top Header
        top = BoxLayout(size_hint_y=0.12, spacing=10)
        self.lbl = Label(
            text="Your Turn (X)",
            font_size="22sp",
            bold=True,
            color=(0, 0.3, 0, 1),
        )
        top.add_widget(self.lbl)

        settings_btn = Button(
            text="Settings",
            size_hint_x=0.4,
            font_size="18sp",
            bold=True,
            background_normal="",
            background_color=(1, 1, 1, 1),
            color=(0, 0.3, 0, 1),
        )
        settings_btn.bind(on_release=self.open_settings)
        top.add_widget(settings_btn)
        root.add_widget(top)

        # Mode Switcher Button
        self.mode_btn = Button(
            text="Mode: vs Computer (Tap to Switch)",
            size_hint_y=0.1,
            font_size="16sp",
            bold=True,
            background_normal="",
            background_color=(0.91, 0.97, 0.91, 1),
            color=(0, 0.3, 0, 1),
        )
        self.mode_btn.bind(on_release=self.switch_mode)
        root.add_widget(self.mode_btn)

        # 3x3 Game Board
        grid = GridLayout(cols=3, spacing=8, padding=8, size_hint_y=0.65)
        for r in range(3):
            for c in range(3):
                b = Button(
                    text="",
                    font_size="48sp",
                    bold=True,
                    background_normal="",
                    background_color=(0.91, 0.97, 0.91, 1),
                    color=(0, 0, 0, 1),
                )
                b.bind(on_release=lambda btn, r=r, c=c: self.click(r, c))
                grid.add_widget(b)
                self.btns[r][c] = b
        root.add_widget(grid)

        # Bottom Restart Button
        restart_btn = Button(
            text="Restart Match",
            size_hint_y=0.12,
            font_size="20sp",
            bold=True,
            background_normal="",
            background_color=(0, 0.39, 0, 1),
            color=(1, 1, 1, 1),
        )
        restart_btn.bind(on_release=self.reset)
        root.add_widget(restart_btn)

        return root

    def play_sound(self, is_win=False):
        if not self.sound_on:
            return
        snd = self.win_sound if is_win else self.tap_sound
        if snd:
            snd.stop()
            snd.play()

    def switch_mode(self, *args):
        self.vs_ai = not self.vs_ai
        self.mode_btn.text = (
            "Mode: vs Computer (Tap to Switch)"
            if self.vs_ai
            else "Mode: vs Friend (Tap to Switch)"
        )
        self.reset()

    def open_settings(self, *args):
        box = BoxLayout(orientation="vertical", padding=15, spacing=12)
        popup = Popup(title="Game Settings", content=box, size_hint=(0.82, 0.52))

        snd_b = Button(
            text=f"Sound: {'ON' if self.sound_on else 'OFF'}",
            font_size="18sp",
            bold=True,
        )

        def toggle_snd(instance):
            self.sound_on = not self.sound_on
            instance.text = f"Sound: {'ON' if self.sound_on else 'OFF'}"
            if self.sound_on:
                self.play_sound(False)

        snd_b.bind(on_release=toggle_snd)
        box.add_widget(snd_b)

        mode_b = Button(text="Switch Mode", font_size="18sp", bold=True)
        mode_b.bind(on_release=lambda x: (self.switch_mode(), popup.dismiss()))
        box.add_widget(mode_b)

        resume_b = Button(
            text="Resume",
            font_size="18sp",
            bold=True,
            background_normal="",
            background_color=(0.18, 0.55, 0.34, 1),
        )
        resume_b.bind(on_release=popup.dismiss)
        box.add_widget(resume_b)

        restart_b = Button(
            text="Restart Game",
            font_size="18sp",
            bold=True,
            background_normal="",
            background_color=(0.85, 0.33, 0.31, 1),
        )
        restart_b.bind(on_release=lambda x: (self.reset(), popup.dismiss()))
        box.add_widget(restart_b)

        popup.open()

    def click(self, r, c):
        if self.over or self.busy or self.btns[r][c].text != "":
            return
        self.move(r, c, self.player)
        if not self.over and self.vs_ai and self.player == "O":
            self.busy = True
            self.lbl.text = "Computer Thinking..."
            Clock.schedule_once(self.ai_turn, 0.35)

    def move(self, r, c, p):
        b = self.btns[r][c]
        b.text = p
        b.color = (0.85, 0.33, 0.31, 1) if p == "X" else (0.01, 0.46, 0.85, 1)
        self.play_sound(False)

        if self.won(p):
            self.over = True
            msg = (
                "You Won!"
                if (self.vs_ai and p == "X")
                else ("You Lost!" if self.vs_ai else f"Player {p} Won!")
            )
            self.lbl.text = msg
            self.play_sound(True)
            self.show_end_popup(msg)
        elif all(self.btns[i][j].text != "" for i in range(3) for j in range(3)):
            self.over = True
            self.lbl.text = "Match Draw!"
            self.play_sound(True)
            self.show_end_popup("Match Draw!")
        else:
            self.player = "O" if p == "X" else "X"
            self.lbl.text = (
                ("Your Turn (X)" if self.player == "X" else "Computer's Turn (O)")
                if self.vs_ai
                else f"Player {self.player}'s Turn"
            )

    def show_end_popup(self, msg):
        box = BoxLayout(orientation="vertical", padding=15, spacing=15)
        box.add_widget(Label(text=msg, font_size="24sp", bold=True))
        btn = Button(
            text="Restart Match",
            font_size="20sp",
            bold=True,
            size_hint_y=0.5,
            background_normal="",
            background_color=(0, 0.39, 0, 1),
        )
        popup = Popup(
            title="MATCH OVER", content=box, size_hint=(0.8, 0.38), auto_dismiss=False
        )
        btn.bind(on_release=lambda x: (popup.dismiss(), self.reset()))
        box.add_widget(btn)
        popup.open()

    def ai_turn(self, dt):
        try:
            if not self.over:
                empty = [
                    (r, c)
                    for r in range(3)
                    for c in range(3)
                    if self.btns[r][c].text == ""
                ]
                pick = None
                for target in ("O", "X"):
                    for r, c in empty:
                        self.btns[r][c].text = target
                        if self.won(target):
                            pick = (r, c)
                        self.btns[r][c].text = ""
                        if pick:
                            break
                    if pick:
                        break
                if not pick:
                    pick = (1, 1) if (1, 1) in empty else random.choice(empty)
                self.move(pick[0], pick[1], "O")
        finally:
            self.busy = False

    def won(self, p):
        b = self.btns
        for i in range(3):
            if b[i][0].text == b[i][1].text == b[i][2].text == p:
                return True
            if b[0][i].text == b[1][i].text == b[2][i].text == p:
                return True
        return (b[0][0].text == b[1][1].text == b[2][2].text == p) or (
            b[0][2].text == b[1][1].text == b[2][0].text == p
        )

    def reset(self, *args):
        self.player, self.over, self.busy = "X", False, False
        self.lbl.text = "Your Turn (X)" if self.vs_ai else "Player X's Turn"
        for r in range(3):
            for c in range(3):
                self.btns[r][c].text = ""
        self.play_sound(False)


if __name__ == "__main__":
    TicTacToeApp().run()