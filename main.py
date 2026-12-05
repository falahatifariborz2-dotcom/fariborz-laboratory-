# -*- coding: utf-8 -*-
from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.metrics import dp
from kivy.utils import platform
from kivy.properties import StringProperty

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    def fa(s):
        return get_display(arabic_reshaper.reshape(str(s)))
except Exception:
    def fa(s):
        return str(s)

KV = r'''
#:import dp kivy.metrics.dp
<CalcScreen>:
    name: 'calc'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(14)
        spacing: dp(10)
        canvas.before:
            Color:
                rgba: 0.96, 0.97, 0.98, 1
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: app.title_fa
            size_hint_y: None
            height: dp(48)
            font_size: '20sp'
            bold: True
            color: 0.10, 0.20, 0.30, 1
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(8)
            Button:
                text: app.moisture_tab
                on_release: root.show_mode('moisture')
                background_normal: ''
                background_color: (0.12,0.42,0.68,1) if root.mode == 'moisture' else (0.55,0.60,0.65,1)
            Button:
                text: app.ash_tab
                on_release: root.show_mode('ash')
                background_normal: ''
                background_color: (0.12,0.42,0.68,1) if root.mode == 'ash' else (0.55,0.60,0.65,1)
        Label:
            id: section_title
            text: root.section_title
            size_hint_y: None
            height: dp(36)
            font_size: '17sp'
            bold: True
            color: 0.12,0.18,0.24,1
        GridLayout:
            id: fields
            cols: 2
            spacing: dp(8)
            size_hint_y: None
            height: self.minimum_height
            row_default_height: dp(48)
            row_force_default: True
        Label:
            id: result
            text: root.result_text
            size_hint_y: None
            height: dp(64)
            font_size: '17sp'
            bold: True
            color: 0.05,0.38,0.20,1
            halign: 'center'
            valign: 'middle'
            text_size: self.size
        Label:
            id: error
            text: root.error_text
            size_hint_y: None
            height: dp(42)
            font_size: '13sp'
            color: 0.75,0.12,0.12,1
            halign: 'center'
            valign: 'middle'
            text_size: self.size
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(8)
            Button:
                text: app.calculate_text
                on_release: root.calculate()
                background_normal: ''
                background_color: 0.12,0.48,0.30,1
            Button:
                text: app.clear_text
                on_release: root.clear_fields()
                background_normal: ''
                background_color: 0.40,0.44,0.48,1
        Widget:
'''

from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

class CalcScreen(Screen):
    mode = StringProperty('moisture')
    section_title = StringProperty('')
    result_text = StringProperty('')
    error_text = StringProperty('')
    inputs = []

    def on_kv_post(self, *_):
        self.show_mode('moisture')

    def show_mode(self, mode):
        self.mode = mode
        self.error_text = ''
        self.result_text = ''
        grid = self.ids.fields
        grid.clear_widgets()
        labels = (['وزن خالی:', 'وزن نمونه:', 'وزن بعد:'] if mode == 'moisture'
                  else ['وزن خالی:', 'وزن نمونه:', 'وزن بعد عملیات:', 'ماده خشک:'])
        self.section_title = fa('محاسبه درصد رطوبت و ماده خشک' if mode == 'moisture' else 'محاسبه درصد خاکستر')
        self.inputs = []
        for label in labels:
            grid.add_widget(Label(text=fa(label), halign='right', valign='middle', color=(.12,.16,.2,1), font_size='15sp'))
            field = TextInput(multiline=False, halign='center', font_size='17sp', size_hint_y=None, height=dp(48), hint_text=fa('عدد را وارد کنید'))
            grid.add_widget(field)
            self.inputs.append(field)

    @staticmethod
    def number(field, label):
        raw = field.text.strip().replace(',', '.')
        if not raw:
            raise ValueError(f'لطفاً مقدار «{label}» را وارد کنید.')
        try:
            return float(raw)
        except ValueError:
            raise ValueError(f'مقدار «{label}» باید عددی باشد.')

    @staticmethod
    def fmt(x):
        return f'{x:.4f}'.rstrip('0').rstrip('.')

    def calculate(self):
        self.error_text = ''
        try:
            if self.mode == 'moisture':
                empty = self.number(self.inputs[0], 'وزن خالی')
                sample = self.number(self.inputs[1], 'وزن نمونه')
                after = self.number(self.inputs[2], 'وزن بعد')
                if sample <= 0:
                    raise ValueError('وزن نمونه باید بزرگ‌تر از صفر باشد.')
                moisture = ((empty + sample) - after) / sample * 100
                dry = 100 - moisture
                self.result_text = fa(f'درصد رطوبت: {self.fmt(moisture)} ٪\nدرصد ماده خشک: {self.fmt(dry)} ٪')
            else:
                empty = self.number(self.inputs[0], 'وزن خالی')
                sample = self.number(self.inputs[1], 'وزن نمونه')
                after = self.number(self.inputs[2], 'وزن بعد عملیات')
                dry = self.number(self.inputs[3], 'ماده خشک')
                if sample == 0:
                    raise ValueError('وزن نمونه نباید صفر باشد.')
                if dry == 0:
                    raise ValueError('ماده خشک نباید صفر باشد.')
                value = (((empty - after) / sample * 100) / dry) * 100
                self.result_text = fa(f'درصد خاکستر: {self.fmt(value)} ٪')
        except ValueError as ex:
            self.result_text = ''
            self.error_text = fa(str(ex))

    def clear_fields(self):
        for field in self.inputs:
            field.text = ''
        self.result_text = ''
        self.error_text = ''

class MoistureAndroidApp(App):
    title_fa = fa('نرم‌افزار آزمایشگاه')
    moisture_tab = fa('رطوبت و ماده خشک')
    ash_tab = fa('خاکستر')
    calculate_text = fa('محاسبه')
    clear_text = fa('پاک کردن')

    def build(self):
        Window.clearcolor = (0.96, 0.97, 0.98, 1)
        Builder.load_string(KV)
        return CalcScreen()

if __name__ == '__main__':
    MoistureAndroidApp().run()
