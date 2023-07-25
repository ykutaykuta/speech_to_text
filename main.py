import enum
import sys
from typing import Optional
from pathlib import Path

import whisper
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QFileDialog, QVBoxLayout, QWidget, QTextEdit, QHBoxLayout, QComboBox


class OutputType(enum.Enum):
    TEXT_FILE = 1
    SRT_FILE = 2

class Subtitle:
    def __init__(self, text, start: float = 0.0, end: float = 0.0):
        self.text = text
        self.start = start
        self.end = end

    @staticmethod
    def parse_time(t: float) -> str:
        h = int(t // 3600)
        t -= h * 3600

        m = int(t // 60)
        t -= m * 60

        s = int(t)
        ms = int((t - s) * 1000)

        print(type(h), type(m), type(s), type(ms))
        ret = f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        return ret


class SpeechToText:
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        if SystemContext._initialized:
            return
        SystemContext._initialized = True

        self._model = whisper.load_model("large")
        self._initial_prompt = {
            "en": "This is a sentence.",
            "vi": "Đây là một câu.",
            "kr": "이것은 문장입니다.",
        }

    def process_audio(self, audio_file: Path, output_dir: Path, out_type: OutputType):
        stem_name = audio_file.stem
        lang = self.detect_lang(audio_file)
        if lang not in self._initial_prompt:
            lang = "en"
        result = self._model.transcribe(str(audio_path), initial_prompt=self._initial_prompt.get(lang), language=lang)
        if out_type == OutputType.TEXT_FILE:
            out_file = output_dir.joinpath(f"{stem_name}.txt")
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(result.get("text"))

    def detect_lang(self, audio_path: Path) -> str:
        audio = whisper.load_audio(str(audio_path))
        audio = whisper.pad_or_trim(audio)
        mel = whisper.log_mel_spectrogram(audio).to(self._model.device)
        _, probs = model.detect_language(mel)
        lang = max(probs, key=probs.get)
        return lang


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Audio tool")
        self.setGeometry(100, 100, 400, 300)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        row_0_layout = QHBoxLayout()
        row_1_layout = QHBoxLayout()
        row_2_layout = QHBoxLayout()

        self.input_path_txt = QTextEdit()
        self.input_path_txt.setFixedSize(325, 50)
        self.input_path_txt.setReadOnly(True)
        row_0_layout.addWidget(self.input_path_txt)

        self.input_path_btn = QPushButton("Select Input Folder")
        self.input_path_btn.clicked.connect(self.open_input_folder)
        row_0_layout.addWidget(self.input_path_btn)

        self.output_path_txt = QTextEdit()
        self.output_path_txt.setFixedSize(325, 50)
        self.output_path_txt.setReadOnly(True)
        row_1_layout.addWidget(self.output_path_txt)

        self.output_path_btn = QPushButton("Select Output Folder")
        self.output_path_btn.clicked.connect(self.open_output_folder)
        row_1_layout.addWidget(self.output_path_btn)

        self.output_type = OutputType.TEXT_FILE
        self.output_type_cbx = QComboBox()
        self.output_type_cbx.setFixedSize(75, 30)
        self.output_type_cbx.addItem("File text", userData=OutputType.TEXT_FILE)
        self.output_type_cbx.addItem("SRT text", userData=OutputType.SRT_FILE)
        self.output_type_cbx.activated.connect(self.on_output_type_combobox_activated)

        self.log_txt = QTextEdit()
        self.log_txt.setReadOnly(True)
        row_2_layout.addWidget(self.log_txt)

        layout.addLayout(row_0_layout)
        layout.addLayout(row_1_layout)
        layout.addWidget(self.output_type_cbx)
        layout.addLayout(row_2_layout)

        central_widget.setLayout(layout)

    def open_input_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", "", QFileDialog.ShowDirsOnly)
        if folder:
            self.input_path_txt.setText(folder)
            self.output_path_txt.setText(folder)

    def open_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", "", QFileDialog.ShowDirsOnly)
        if folder:
            self.output_path_txt.setText(folder)

    def on_output_type_combobox_activated(self, idx):
        self.output_type = self.output_type_cbx.itemData(idx)
        print(self.output_type)

    def write_log(self, text: str):
        self.log_txt.append(text)
        self.log_txt.append("\n")


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    exit(main())
