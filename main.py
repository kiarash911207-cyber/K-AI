
import os
import base64
import threading
import requests
from datetime import datetime

from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.filechooser import FileChooserListView

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"

KV = """
BoxLayout:
    orientation: "vertical"
    padding: 15
    spacing: 10

    canvas.before:
        Color:
            rgba: 0.97, 0.97, 0.98, 1
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: "K-AI"
        font_size: "32sp"
        bold: True
        color: 0.1, 0.15, 0.3, 1
        size_hint_y: None
        height: "48dp"

    Label:
        text: "AI IMAGE GENERATOR"
        font_size: "13sp"
        color: 0.4, 0.4, 0.45, 1
        size_hint_y: None
        height: "25dp"

    TextInput:
        id: account
        hint_text: "Cloudflare Account ID"
        multiline: False
        size_hint_y: None
        height: "45dp"

    TextInput:
        id: token
        hint_text: "Cloudflare API Token"
        password: True
        multiline: False
        size_hint_y: None
        height: "45dp"

    TextInput:
        id: prompt
        hint_text: "Describe the image you want..."
        multiline: True
        size_hint_y: None
        height: "100dp"

    Button:
        text: "Choose Image (Optional)"
        size_hint_y: None
        height: "45dp"
        on_release: app.choose_image()

    Label:
        id: selected
        text: "No image selected"
        size_hint_y: None
        height: "25dp"
        color: 0.3, 0.3, 0.3, 1

    Button:
        text: "GENERATE IMAGE"
        size_hint_y: None
        height: "52dp"
        background_color: 0.2, 0.35, 0.9, 1
        on_release: app.generate()

    Label:
        id: status
        text: "Ready"
        size_hint_y: None
        height: "35dp"
        color: 0.1, 0.3, 0.2, 1

    Image:
        id: result
        source: ""
        allow_stretch: True
        keep_ratio: True
"""


class KAI(App):

    selected_image = None

    def build(self):
        self.title = "K-AI"
        return Builder.load_string(KV)

    def choose_image(self):
        chooser = FileChooserListView(
            filters=["*.png", "*.jpg", "*.jpeg", "*.webp"]
        )

        layout = BoxLayout(orientation="vertical")
        layout.add_widget(chooser)

        popup = Popup(
            title="Choose an image",
            content=layout,
            size_hint=(0.95, 0.85)
        )

        def select_file(instance, selection, touch):
            if selection:
                self.selected_image = selection[0]
                self.root.ids.selected.text = "Image selected"
                popup.dismiss()

        chooser.bind(on_submit=select_file)
        popup.open()

    def generate(self):
        account = self.root.ids.account.text.strip()
        token = self.root.ids.token.text.strip()
        prompt = self.root.ids.prompt.text.strip()

        if not account or not token:
            self.root.ids.status.text = "Enter account ID and token"
            return

        if not prompt:
            self.root.ids.status.text = "Enter an image description"
            return

        self.root.ids.status.text = "Generating image..."

        threading.Thread(
            target=self.create_image,
            args=(account, token, prompt, self.selected_image),
            daemon=True
        ).start()

    def create_image(self, account, token, prompt, image_path):
        try:
            url = (
                "https://api.cloudflare.com/client/v4/accounts/"
                + account
                + "/ai/run/"
                + MODEL
            )

            headers = {
                "Authorization": "Bearer " + token
            }

            data = {
                "prompt": prompt,
                "width": "1024",
                "height": "768"
            }

            files = {
                key: (None, value)
                for key, value in data.items()
            }

            if image_path:
                with open(image_path, "rb") as image_file:
                    files["input_image_0"] = (
                        os.path.basename(image_path),
                        image_file,
                        "image/jpeg"
                    )

                    response = requests.post(
                        url,
                        headers=headers,
                        data=None,
                        files=files,
                        timeout=180
                    )
            else:
                response = requests.post(
                    url,
                    headers=headers,
                    data=None,
                    files=files,
                    timeout=180
                )

            response.raise_for_status()

            result = response.json()

            if "result" not in result or "image" not in result["result"]:
                raise Exception("Image was not returned by the server.")

            image_bytes = base64.b64decode(
                result["result"]["image"]
            )

            folder = "/storage/emulated/0/Pictures/K-AI"
            os.makedirs(folder, exist_ok=True)

            filename = datetime.now().strftime(
                "KAI_%Y%m%d_%H%M%S.jpg"
            )

            filepath = os.path.join(folder, filename)

            with open(filepath, "wb") as output:
                output.write(image_bytes)

            Clock.schedule_once(
                lambda dt: self.show_result(filepath)
            )

        except Exception as error:
            message = str(error)

            Clock.schedule_once(
                lambda dt: self.show_error(message)
            )

    def show_result(self, filepath):
        self.root.ids.result.source = filepath
        self.root.ids.result.reload()
        self.root.ids.status.text = "Image created and saved!"

    def show_error(self, message):
        self.root.ids.status.text = "Error: " + message[:150]


if __name__ == "__main__":
    KAI().run()
