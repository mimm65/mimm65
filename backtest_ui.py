# -*- coding: utf-8 -*-
"""
backtest_ui.py
Kivy-based front-end to run backtester.py in background and display results.
Provides a small UI with:
- TextInput for archive file path
- Numeric inputs for window and baseline sims
- Run Backtest button (runs on background thread)
- Popup showing results when complete

Usage:
    python backtest_ui.py

This file depends on backtester.py in the same repository.
"""

import threading
import os
from datetime import datetime
from functools import partial

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.clock import Clock

from backtester import run_backtest, format_report

KV = '''
BoxLayout:
    orientation: 'vertical'
    padding: 8
    spacing: 8

    BoxLayout:
        size_hint_y: None
        height: '36dp'
        Label:
            text: 'Archive file:'
            size_hint_x: 0.25
        TextInput:
            id: path_input
            text: 'archivio_bari.txt'
            multiline: False

    BoxLayout:
        size_hint_y: None
        height: '36dp'
        Label:
            text: 'Window size:'
            size_hint_x: 0.25
        TextInput:
            id: window_input
            text: '20'
            multiline: False

    BoxLayout:
        size_hint_y: None
        height: '36dp'
        Label:
            text: 'Baseline sims:'
            size_hint_x: 0.25
        TextInput:
            id: baseline_input
            text: '200'
            multiline: False

    BoxLayout:
        size_hint_y: None
        height: '42dp'
        spacing: 8
        Button:
            text: 'Run Backtest'
            on_release: app.on_run_backtest()
        Button:
            text: 'Cancel'
            on_release: app.stop()

    Label:
        id: status_lbl
        text: 'Ready'
        size_hint_y: None
        height: '24dp'
'''

class BacktestKivyApp(App):
    def build(self):
        self.ui = Builder.load_string(KV)
        return self.ui

    def on_run_backtest(self):
        path = self.ui.ids.path_input.text.strip()
        try:
            window = int(self.ui.ids.window_input.text.strip())
        except Exception:
            window = 20
        try:
            baseline = int(self.ui.ids.baseline_input.text.strip())
        except Exception:
            baseline = 200

        if not os.path.exists(path):
            self.show_popup('File non trovato', f'Il file {path} non esiste.')
            return

        self.ui.ids.status_lbl.text = 'Running backtest...'
        self.ui.disabled = True

        # run in background thread
        thread = threading.Thread(target=self._run_thread, args=(path, window, baseline), daemon=True)
        thread.start()

    def _run_thread(self, path, window, baseline):
        try:
            report = run_backtest(load_history(path:=path), window, baseline)
            text = format_report(report)
            # schedule UI update
            Clock.schedule_once(partial(self._on_done, text, report), 0)
        except Exception as e:
            Clock.schedule_once(partial(self._on_error, str(e)), 0)

    def _on_done(self, text, report, dt):
        self.ui.disabled = False
        self.ui.ids.status_lbl.text = 'Backtest completed'
        # save report file
        fname = f'backtest_ui_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(text)
        self.show_popup('Backtest Results', text)

    def _on_error(self, err_msg, dt):
        self.ui.disabled = False
        self.ui.ids.status_lbl.text = 'Error'
        self.show_popup('Error running backtest', err_msg)

    def show_popup(self, title, text):
        box = BoxLayout(orientation='vertical', padding=8)
        lbl = Label(text=text)
        box.add_widget(lbl)
        btn = Button(text='OK', size_hint_y=None, height='40dp')
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.9, 0.8))
        btn.bind(on_release=popup.dismiss)
        popup.open()

# Helper to reuse backtester.load_archive without circular import
from backtester import load_archive as load_history

if __name__ == '__main__':
    BacktestKivyApp().run()
