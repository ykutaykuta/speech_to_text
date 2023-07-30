import subprocess
import sys
import threading
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton, QFileDialog, QVBoxLayout, QWidget, QTextEdit, QHBoxLayout, QLabel, QFrame
from faster_whisper import WhisperModel

from social import social_factory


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
        self._model = WhisperModel("large-v2", device="cpu", compute_type="float32")

    def set_log_func(self, log_func: callable):
        self._log_func = log_func

    def process_audio(self, audio_file: Path, output_dir: Path):
        stem_name = audio_file.stem
        duration = self.get_duration(audio_file)
        segments, info = self._model.transcribe(str(audio_file), vad_filter=True)
        self._log_func(f"Detect language: {info.language}")
        subtitles = []
        for segm in segments:
            end = segm.end
            if end > duration:
                continue
            start = segm.start
            text = segm.text
            subtitles.append(Subtitle(text, start, end))

        out_file = output_dir.joinpath(f"{stem_name}.txt")
        with open(out_file, "w", encoding="utf-8") as f:
            for sub in subtitles:
                f.write(sub.text)
        out_file = output_dir.joinpath(f"{stem_name}.srt")
        with open(out_file, "w", encoding="utf-8") as f:
            for idx, sub in enumerate(subtitles, start=1):
                f.write(f"{idx}\n")
                f.write(f"{Subtitle.parse_time(sub.start)} --> {Subtitle.parse_time(sub.end)}\n")
                f.write(f"{sub.text.strip()}\n\n")

    def get_duration(self, audio_file: Path) -> float:
        try:
            cmd = f'ffmpeg -i "{str(audio_file)}"'
            result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            print(result.stderr)
            print(result.stdout)
            duration_str = result.stderr.split("Duration: ")[1].split(",")[0].strip()
            duration = sum(float(x) * 60 ** i for i, x in enumerate(reversed(duration_str.split(":"))))
            return duration
        except Exception as e:
            self._log_func(f"Error: {e}")
            return 0.0


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Audio tool")
        self.setGeometry(100, 100, 1280, 720)
        self.setMaximumSize(1280, 720)
        self.setMinimumSize(1280, 720)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        main_lay = QHBoxLayout()
        main_download_lay = QVBoxLayout()
        main_process_lay = QVBoxLayout()

        download_title = QLabel("Download zone")
        download_title.setStyleSheet("font-size: 24px;")
        download_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.social = {
            "youtube": MainWindow.init_social_zone("assets/images/youtube-50.png"),
            "tiktok": MainWindow.init_social_zone("assets/images/tiktok-50.png"),
            "facebook": MainWindow.init_social_zone("assets/images/facebook-50.png")
        }
        self.download_btn = QPushButton("Download")
        self.download_btn.clicked.connect(self.download_btn_on_clicked)
        main_download_lay.addWidget(download_title)
        for key in self.social.keys():
            main_download_lay.addLayout(self.social.get(key).get("layout"))
            separator_social = QFrame(frameShape=QFrame.Shape.HLine)
            separator_social.setFrameShadow(QFrame.Shadow.Plain)
            separator_social.setLineWidth(1)
            main_download_lay.addWidget(separator_social)
        main_download_lay.addWidget(self.download_btn)

        process_title = QLabel("Audio to text")
        process_title.setStyleSheet("font-size: 24px;")
        process_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        txt_w, txt_h = 500, 50
        self.process_input_folder_txt = QTextEdit()
        self.process_input_folder_txt.setFixedSize(txt_w, txt_h)
        self.process_input_folder_txt.setReadOnly(True)
        self.process_input_folder_btn = QPushButton("Open folder")
        self.process_input_folder_btn.clicked.connect(self.process_input_folder_btn_on_clicked)
        self.process_output_folder_txt = QTextEdit()
        self.process_output_folder_txt.setFixedSize(txt_w, txt_h)
        self.process_output_folder_txt.setReadOnly(True)
        self.process_output_folder_btn = QPushButton("Open folder")
        self.process_output_folder_btn.clicked.connect(self.process_output_folder_btn_on_clicked)
        self.process_btn = QPushButton("Process")
        self.process_btn.clicked.connect(self.process_btn_on_clicked)
        input_lay = QHBoxLayout()
        input_lay.addWidget(self.process_input_folder_txt)
        input_lay.addWidget(self.process_input_folder_btn)
        output_lay = QHBoxLayout()
        output_lay.addWidget(self.process_output_folder_txt)
        output_lay.addWidget(self.process_output_folder_btn)
        main_process_lay.addWidget(process_title)
        main_process_lay.addLayout(input_lay)
        main_process_lay.addLayout(output_lay)
        main_process_lay.addWidget(self.process_btn)
        main_process_lay.addStretch()

        self.log_txt = QTextEdit()
        self.log_txt.setReadOnly(True)
        separator = QFrame(frameShape=QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Plain)
        separator.setLineWidth(1)
        main_lay.addLayout(main_download_lay)
        main_lay.addWidget(separator)
        main_lay.addLayout(main_process_lay)
        layout.addLayout(main_lay)
        layout.addWidget(self.log_txt)
        central_widget.setLayout(layout)

        self.speech_to_text: Optional[SpeechToText] = None

    def process_btn_on_clicked(self):
        input_dir = Path(self.process_input_folder_txt.toPlainText())
        output_dir = Path(self.process_output_folder_txt.toPlainText())
        if not input_dir.exists() or not output_dir.exists():
            self.write_log(f"Folder input or output  not existed")
            return
        self.process_btn.setEnabled(False)
        t = threading.Thread(target=self.thread_process_internal, args=(input_dir, output_dir))
        t.start()

    def thread_process_internal(self, input_dir: Path, output_dir: Path):
        audio_extensions = {'.mp3', '.wav', '.flac', '.ogg', '.aac', '.m4a', '.webm'}
        self.write_log(f"Start process:\n"
                       f"      input folder    : {input_dir}\n"
                       f"      output folder   : {output_dir}")
        if self.speech_to_text is None:
            self.speech_to_text = SpeechToText()
            self.speech_to_text.set_log_func(self.write_log)
        for file_path in input_dir.glob("*"):
            if file_path.is_file() and file_path.suffix.lower() in audio_extensions:
                self.write_log(f"Process: {file_path} beginning")
                self.speech_to_text.process_audio(file_path, output_dir)
                self.write_log(f"Process: {file_path} done")
        self.process_btn.setEnabled(True)

    def process_input_folder_btn_on_clicked(self):
        inp_folder = MainWindow.open_folder()
        if inp_folder is not None:
            self.process_input_folder_txt.setText(inp_folder)
            self.process_output_folder_txt.setText(inp_folder)

    def process_output_folder_btn_on_clicked(self):
        out_folder = MainWindow.open_folder()
        if out_folder is not None:
            self.process_output_folder_txt.setText(out_folder)

    @staticmethod
    def open_folder() -> Optional[str]:
        options = QFileDialog.Option.ReadOnly | QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.DontUseCustomDirectoryIcons
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.Directory)
        file_dialog.setOptions(options)
        if file_dialog.exec():
            return file_dialog.selectedFiles()[0]

    @staticmethod
    def open_text_file() -> Optional[str]:
        options = QFileDialog.Option.ReadOnly | QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.DontUseCustomDirectoryIcons
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        file_dialog.setOptions(options)
        file_dialog.setMimeTypeFilters(["text/plain"])
        if file_dialog.exec():
            return file_dialog.selectedFiles()[0]

    @staticmethod
    def create_edit_text(w: int, h: int, readonly: bool = True) -> QTextEdit:
        txt = QTextEdit()
        txt.setFixedSize(w, h)
        txt.setReadOnly(readonly)
        return txt

    @staticmethod
    def init_social_zone(icon_path: str) -> dict:
        txt_w, txt_h = 500, 50
        label = QLabel()
        label.setPixmap(QPixmap(icon_path))

        input_txt = QTextEdit()
        input_txt.setFixedSize(txt_w, txt_h)
        input_txt.setReadOnly(True)
        output_txt = QTextEdit()
        output_txt.setFixedSize(txt_w, txt_h)
        output_txt.setReadOnly(True)

        def input_btn_on_clicked():
            selected = MainWindow.open_text_file()
            if selected is not None:
                path = Path(selected).resolve()
                input_txt.setText(str(path))
                output_txt.setText(str(path.parent))

        def output_btn_on_clicked():
            selected = MainWindow.open_folder()
            if selected is not None:
                path = Path(selected).resolve()
                output_txt.setText(str(path))

        input_btn = QPushButton("Open file")
        input_btn.clicked.connect(input_btn_on_clicked)
        output_btn = QPushButton("Open folder")
        output_btn.clicked.connect(output_btn_on_clicked)

        layout = QHBoxLayout()
        v_layout = QVBoxLayout()
        input_lay = QHBoxLayout()
        output_lay = QHBoxLayout()
        input_lay.addWidget(input_txt)
        input_lay.addWidget(input_btn)
        output_lay.addWidget(output_txt)
        output_lay.addWidget(output_btn)
        v_layout.addLayout(input_lay)
        v_layout.addLayout(output_lay)
        layout.addWidget(label)
        layout.addLayout(v_layout)

        return {
            "input_txt": input_txt,
            "output_txt": output_txt,
            "input_btn": input_btn,
            "output_btn": output_btn,
            "layout": layout
        }

    def download_btn_on_clicked(self):
        self.download_btn.setEnabled(False)
        t = threading.Thread(target=self.thread_download_internal)
        t.start()

    def thread_download_internal(self):
        for key in self.social.keys():
            obj = self.social.get(key)
            input_txt: QTextEdit = obj.get("input_txt")
            output_txt: QTextEdit = obj.get("output_txt")
            in_file = input_txt.toPlainText().strip()
            out_folder = output_txt.toPlainText().strip()
            if len(in_file) == 0 or len(out_folder) == 0:
                continue
            if not Path(in_file).exists() or not Path(out_folder).exists():
                continue
            social = social_factory(key, in_file, out_folder)
            social.download()
        self.download_btn.setEnabled(True)

    def write_log(self, text: str):
        self.log_txt.append(text)
        QApplication.processEvents()


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
