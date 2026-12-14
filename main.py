from pathlib import Path
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics.texture import Texture
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image as KivyImage
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.utils import platform
from PIL import Image

from core.processor import create_painting

Window.clearcolor = (0.10, 0.11, 0.13, 1)


class CraftpaintingApp(App):
    def build(self):
        self.title = "Craftpainting"
        self.source_image = None
        self.result_image = None
        self.status = None
        self.preview = None
        self.output_dir = self._get_output_dir()

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        header = Label(
            text="[b]Craftpainting[/b]\\nПеретворюй фото на піксельні картини",
            markup=True, size_hint_y=None, height=dp(62),
            font_size="20sp", halign="center", valign="middle"
        )
        root.add_widget(header)

        self.preview = KivyImage(
            allow_stretch=True, keep_ratio=True,
            size_hint=(1, 1)
        )
        root.add_widget(self.preview)

        self.status = Label(
            text="Відкрий фотографію, щоб почати.",
            size_hint_y=None, height=dp(42), font_size="13sp"
        )
        root.add_widget(self.status)

        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        open_btn = Button(text="Відкрити фото")
        open_btn.bind(on_release=self.open_image)
        row.add_widget(open_btn)

        self.width_spinner = Spinner(
            text="3 блоки", values=tuple(f"{n} блоків" for n in range(1, 65)),
            size_hint_x=0.5
        )
        row.add_widget(self.width_spinner)
        self.height_spinner = Spinner(
            text="2 блоки", values=tuple(f"{n} блоки" for n in range(1, 65)),
            size_hint_x=0.5
        )
        row.add_widget(self.height_spinner)
        root.add_widget(row)

        scale_row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        scale_row.add_widget(Label(text="Масштаб:", size_hint_x=None, width=dp(90)))
        self.scale_slider = Slider(min=1, max=12, value=4, step=1)
        scale_row.add_widget(self.scale_slider)
        self.scale_value = Label(text="4×", size_hint_x=None, width=dp(42))
        self.scale_slider.bind(value=self.update_scale_label)
        scale_row.add_widget(self.scale_value)
        root.add_widget(scale_row)

        gray_row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        gray_row.add_widget(Label(text="Чорно-біле"))
        self.gray_switch = Switch(active=False, size_hint_x=None, width=dp(60))
        gray_row.add_widget(self.gray_switch)
        root.add_widget(gray_row)

        actions = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        make_btn = Button(text="Створити картину")
        make_btn.bind(on_release=self.process_image)
        save_btn = Button(text="Зберегти PNG")
        save_btn.bind(on_release=self.save_image)
        actions.add_widget(make_btn)
        actions.add_widget(save_btn)
        root.add_widget(actions)

        return root

    def _get_output_dir(self):
        if platform == "android":
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Environment = autoclass("android.os.Environment")
                pictures = Environment.DIRECTORY_PICTURES
                folder = PythonActivity.mActivity.getExternalFilesDir(pictures)
                path = Path(str(folder.getAbsolutePath())) / "Craftpainting"
            except Exception:
                path = Path(self.user_data_dir) / "Craftpainting"
        else:
            path = Path(self.user_data_dir) / "Craftpainting"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def update_scale_label(self, _instance, value):
        self.scale_value.text = f"{int(value)}×"

    def open_image(self, *_):
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=self._on_file_selected,
                filters=[("Images", "*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp")]
            )
        except Exception as exc:
            self.show_message("Не вдалося відкрити вибір файлу", str(exc))

    def _on_file_selected(self, selection):
        if not selection:
            return
        try:
            image = Image.open(selection[0]).convert("RGB")
            self.source_image = image
            self.result_image = None
            self.show_image(image)
            self.status.text = f"Фото завантажено: {image.width} × {image.height}"
        except Exception as exc:
            Clock.schedule_once(lambda _dt: self.show_message("Помилка фото", str(exc)))

    def process_image(self, *_):
        if self.source_image is None:
            self.show_message("Немає фото", "Спочатку відкрий фотографію.")
            return

        width = int(self.width_spinner.text.split()[0])
        height = int(self.height_spinner.text.split()[0])
        scale = int(self.scale_slider.value)
        self.status.text = "Обробка..."
        Thread(
            target=self._process_worker,
            args=(width, height, scale, self.gray_switch.active),
            daemon=True
        ).start()

    def _process_worker(self, width, height, scale, grayscale):
        try:
            result = create_painting(
                self.source_image, width_blocks=width,
                height_blocks=height, repetitions=scale,
                grayscale=grayscale
            )
            Clock.schedule_once(lambda _dt: self._finish_processing(result))
        except Exception as exc:
            Clock.schedule_once(lambda _dt: self.show_message("Помилка обробки", str(exc)))

    def _finish_processing(self, result):
        self.result_image = result
        self.show_image(result)
        self.status.text = f"Готово: {result.width} × {result.height} px"

    def show_image(self, image):
        preview = image.copy()
        preview.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
        preview = preview.convert("RGBA")
        data = preview.tobytes()
        texture = Texture.create(size=preview.size, colorfmt="rgba")
        texture.blit_buffer(data, colorfmt="rgba", bufferfmt="ubyte")
        texture.flip_vertical()
        self.preview.texture = texture

    def save_image(self, *_):
        if self.result_image is None:
            self.show_message("Немає результату", "Спочатку створи картину.")
            return
        filename = self.output_dir / "craftpainting.png"
        try:
            self.result_image.save(filename, format="PNG")
            self.status.text = f"Збережено: {filename.name}"
            self.show_message(
                "Картину збережено",
                f"Файл збережено в папку Craftpainting у Pictures застосунку.\\n\\n{filename}"
            )
        except Exception as exc:
            self.show_message("Помилка збереження", str(exc))

    def show_message(self, title, message):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        content.add_widget(Label(text=message, halign="center"))
        close = Button(text="OK", size_hint_y=None, height=dp(44))
        content.add_widget(close)
        popup = Popup(title=title, content=content, size_hint=(0.88, 0.42))
        close.bind(on_release=popup.dismiss)
        popup.open()


if __name__ == "__main__":
    CraftpaintingApp().run()
