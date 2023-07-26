import enum
import subprocess
import sys
import threading
from pathlib import Path
from typing import Optional

import whisper
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QFileDialog, QVBoxLayout, QWidget, QTextEdit, QHBoxLayout, QComboBox


class OutputType(enum.Enum):
    TEXT_FILE = 1
    SRT_FILE = 2


class Subtitle:
    def __init__(self, text: str, start: float = 0.0, end: float = 0.0):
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
        if SpeechToText._initialized:
            return
        SpeechToText._initialized = True

        self._log_func: callable = print
        self._model = whisper.load_model("large")
        self._initial_prompt = {
            "en": "This is a sentence.",
            "vi": "Đây là một câu.",
            "kr": "이것은 문장입니다.",
        }

    def set_log_func(self, log_func: callable):
        self._log_func = log_func

    def process_audio(self, audio_file: Path, output_dir: Path, out_type: OutputType):
        stem_name = audio_file.stem
        duration = self.get_duration(audio_file)
        lang = self.detect_lang(audio_file)
        if lang not in self._initial_prompt:
            lang = "en"
        result = self._model.transcribe(str(audio_file), initial_prompt=self._initial_prompt.get(lang), language=lang, fp16=False)
        segments = result.get("segments")
        subtitles = []
        for segm in segments:
            end = segm.get("end")
            if end > duration:
                continue
            start = segm.get("start")
            text = segm.get("text")
            subtitles.append(Subtitle(text, start, end))

        if out_type == OutputType.TEXT_FILE:
            out_file = output_dir.joinpath(f"{stem_name}.txt")
            with open(out_file, "w", encoding="utf-8") as f:
                for sub in subtitles:
                    f.write(sub.text)
        elif out_type == OutputType.SRT_FILE:
            out_file = output_dir.joinpath(f"{stem_name}.srt")
            with open(out_file, "w", encoding="utf-8") as f:
                for idx, sub in enumerate(subtitles, start=1):
                    f.write(f"{idx}\n")
                    f.write(f"{Subtitle.parse_time(sub.start)} --> {Subtitle.parse_time(sub.end)}\n")
                    f.write(f"{sub.text.strip()}\n\n")
        else:
            self._log_func(f"Error: can not found output type {out_type}")

    def detect_lang(self, audio_path: Path) -> str:
        audio = whisper.load_audio(str(audio_path))
        audio = whisper.pad_or_trim(audio)
        mel = whisper.log_mel_spectrogram(audio).to(self._model.device)
        _, probs = self._model.detect_language(mel)
        lang = max(probs, key=probs.get)
        return lang

    def get_duration(self, audio_file: Path) -> float:
        try:
            cmd = ['ffmpeg', '-i', str(audio_file)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            duration_str = result.stderr.split("Duration: ")[1].split(",")[0].strip()
            duration = sum(float(x) * 60 ** i for i, x in enumerate(reversed(duration_str.split(":"))))
            return duration
        except Exception as e:
            self._log_func(f"Error: {e}")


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
        row_3_layout = QHBoxLayout()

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

        self.output_type_cbx = QComboBox()
        self.output_type_cbx.setFixedSize(75, 30)
        self.output_type_cbx.addItem("File text", userData=OutputType.TEXT_FILE)
        self.output_type_cbx.addItem("SRT text", userData=OutputType.SRT_FILE)
        self.output_type_cbx.activated.connect(self.on_output_type_combobox_activated)
        row_2_layout.addWidget(self.output_type_cbx)

        self.process_btn = QPushButton("Process")
        self.process_btn.clicked.connect(self.process_btn_on_clicked)
        row_2_layout.addWidget(self.process_btn)

        self.log_txt = QTextEdit()
        self.log_txt.setReadOnly(True)
        row_3_layout.addWidget(self.log_txt)

        layout.addLayout(row_0_layout)
        layout.addLayout(row_1_layout)
        layout.addLayout(row_2_layout)
        layout.addLayout(row_3_layout)

        central_widget.setLayout(layout)

        self.speech_to_text: Optional[SpeechToText] = None

    def process_btn_on_clicked(self):
        input_dir = Path(self.input_path_txt.toPlainText())
        output_dir = Path(self.output_path_txt.toPlainText())
        if not input_dir.exists() or not output_dir.exists():
            self.write_log(f"Folder input or output  not existed")
            return
        output_type = self.output_type_cbx.currentData()
        self.process_btn.setEnabled(False)
        t = threading.Thread(target=self.thread_process_internal, args=(input_dir, output_dir, output_type))
        t.start()

    def thread_process_internal(self, input_dir: Path, output_dir: Path, output_type: OutputType):
        audio_extensions = {'.mp3', '.wav', '.flac', '.ogg', '.aac', '.m4a', '.webm'}
        self.write_log(
            f"Start process:\n"
            f"      input folder    : {input_dir}\n"
            f"      output folder   : {output_dir}\n"
            f"      output type     : {output_type}"
        )
        if self.speech_to_text is None:
            self.speech_to_text = SpeechToText()
            self.speech_to_text.set_log_func(self.write_log)
        for file_path in input_dir.glob("*"):
            if file_path.is_file() and file_path.suffix.lower() in audio_extensions:
                self.write_log(f"Process: {file_path} beginning")
                self.speech_to_text.process_audio(file_path, output_dir, output_type)
                self.write_log(f"Process: {file_path} done")
        self.process_btn.setEnabled(True)

    def open_input_folder(self):
        options = QFileDialog.Options()
        options |= QFileDialog.ReadOnly
        options |= QFileDialog.DontUseNativeDialog
        options |= QFileDialog.DontUseCustomDirectoryIcons
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.Directory)
        file_dialog.setOptions(options)
        if file_dialog.exec():
            selected = file_dialog.selectedFiles()[0]
            self.input_path_txt.setText(selected)
            self.output_path_txt.setText(selected)

    def open_output_folder(self):
        options = QFileDialog.Options()
        options |= QFileDialog.ReadOnly
        options |= QFileDialog.DontUseNativeDialog
        options |= QFileDialog.DontUseCustomDirectoryIcons
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.Directory)
        file_dialog.setOptions(options)
        if file_dialog.exec():
            selected = file_dialog.selectedFiles()[0]
            self.output_path_txt.setText(selected)

    def on_output_type_combobox_activated(self, idx):
        self.write_log(f"Set output type to {self.output_type_cbx.itemData(idx)}")

    def write_log(self, text: str):
        self.log_txt.append(text)
        self.log_txt.append("\n")
        QApplication.processEvents()


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
