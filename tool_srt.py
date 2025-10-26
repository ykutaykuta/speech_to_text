import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

from PyQt6.QtCore import Qt, QObject, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QTextEdit, QTreeWidgetItem, QLabel,
                             QComboBox, QMessageBox, QGridLayout)
from faster_whisper import WhisperModel

from custom_widgets import YTreeWidget, dialog_open_folder, dialog_open_file, create_qtreewidgetitem, av_get_duration, WorkerThread, ProgressDialog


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


class SpeechToText(QObject):
    progress_changed = pyqtSignal(int)

    def __init__(self, model_path: str, device: str, nb_threads: int, log_func: Callable, parent=None):
        super().__init__(parent)
        self.nb_threads = nb_threads
        self.model_path = model_path
        self.device = device
        self._log_func = log_func
        self._model = WhisperModel(model_size_or_path=self.model_path, device=self.device, cpu_threads=self.nb_threads)
        self._abort = False
        self._progress = 0

    def update_progress(self, val):
        if val != self._progress:
            self._progress = val
            self.progress_changed.emit(self._progress)

    def set_abort(self, val):
        self._abort = val

    def process_audio(self, audio_file: Path, output_dir: Path, lang: Optional[str]) -> bool:
        stem_name = audio_file.stem
        duration = av_get_duration(str(audio_file))
        segments, info = self._model.transcribe(
            str(audio_file), vad_filter=True, language=lang, word_timestamps=True
        )
        self._log_func(f"Detect language: {info.language}")
        subtitles = []
        self.update_progress(0)
        self.set_abort(False)
        for segm in segments:
            start = None
            text = ""
            for idx in range(0, len(segm.words)):
                word = segm.words[idx]
                if start is None:
                    start = word.start
                text += word.word
                if idx == len(segm.words) - 1 or word.end != segm.words[idx + 1].start:
                    end = word.end
                    text = text.strip()
                    if not text[0].isalpha():
                        text = text[1:]
                    if not text[-1].isalpha():
                        text = text[:-1]
                    subtitles.append(Subtitle(text, start, end))
                    start = None
                    text = ""
            if self._abort:
                return False
            self.update_progress(round(segm.end / duration * 100))

        out_file = output_dir.joinpath(f"{stem_name}.txt")
        with open(out_file, "w", encoding="utf-8") as f:
            for sub in subtitles:
                f.write(f"{sub.text}\n")
        out_file = output_dir.joinpath(f"{stem_name}.srt")
        with open(out_file, "w", encoding="utf-8") as f:
            for idx, sub in enumerate(subtitles, start=1):
                f.write(f"{idx}\n")
                f.write(f"{Subtitle.parse_time(sub.start)} --> {Subtitle.parse_time(sub.end)}\n")
                f.write(f"{sub.text}\n\n")
        return True


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.stt: Optional[SpeechToText] = None
        self.setWindowTitle("Tool SRT")
        self.setFixedSize(1280, 720)
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        window_geometry = self.frameGeometry()
        x = (screen_geometry.width() - window_geometry.width()) // 2
        y = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x, y)

        self.lang_list = [("Auto", None), ("German", "de"), ("English", "en"), ("Spanish", "es"),
                          ("French", "fr"), ("Japanese", "ja"), ("Chinese", "zh"), ("Korean", "ko"), ("Vietnamese", "vi")]
        self.hardware_list = [("Auto", "auto"), ("CPU", "cpu")]
        try:
            subprocess.check_output('nvidia-smi')
            self.hardware_list.append(("GPU", "cuda"))
        except Exception as e:
            print(f"No cuda found {e}")
        self.model_list = [
            ("base", "base"),
            ("small", "small"),
            ("large-v3", "large-v3"),
            ("large-v2", "large-v2"),
        ]
        current_dir = Path(__file__).parent.resolve()
        model_dir = current_dir.joinpath("assets/models")
        if model_dir.exists():
            for ele in model_dir.glob("*/**/"):
                self.model_list.append((ele.name, str(ele)))

        self.in_tree = YTreeWidget()
        self.in_add_file_btn = QPushButton("Add file")
        self.in_add_folder_btn = QPushButton("Add folder")
        self.out_dir_txt = QTextEdit()
        self.out_open_folder_btn = QPushButton("Open folder")
        self.log_txt = QTextEdit()
        self.log_clear_btn = QPushButton("Clear log")
        self.process_btn = QPushButton("Process")
        self.nb_cpu_cbb = QComboBox()
        self.setup_btn = QPushButton("Setup")
        self.lang_cbb = QComboBox()
        self.model_cbb = QComboBox()
        self.hw_cbb = QComboBox()

        # Set attributes for all widget
        self.in_tree.setFixedSize(800, 600)
        self.in_tree.setColumnCount(2)
        self.in_tree.setColumnWidth(0, 680)
        self.in_tree.setHeaderHidden(True)
        self.log_txt.setReadOnly(True)
        self.out_dir_txt.setReadOnly(True)
        self.out_dir_txt.setPlaceholderText("Output directory")
        for ele in self.lang_list:
            self.lang_cbb.addItem(ele[0], ele[1])
        for ele in self.model_list:
            self.model_cbb.addItem(ele[0], ele[1])
        for ele in self.hardware_list:
            self.hw_cbb.addItem(ele[0], ele[1])
        for idx in range(os.cpu_count()):
            self.nb_cpu_cbb.addItem(str(idx + 1), idx + 1)

        self._init_ui()
        self._connect_signal()
        self._bg_thread: Optional[WorkerThread] = None
        self._notification: Optional[QMessageBox] = None
        self._progress_bar: Optional[ProgressDialog] = None

    def _connect_signal(self):
        self.in_tree.itemClicked.connect(self.__in_tree_on_item_clicked)
        self.in_add_folder_btn.clicked.connect(self.__in_add_folder_btn_on_clicked)
        self.in_add_file_btn.clicked.connect(self.__in_add_file_btn_on_clicked)
        self.out_open_folder_btn.clicked.connect(self.__out_open_folder_btn_on_clicked)
        self.log_clear_btn.clicked.connect(self.__log_clear_btn_on_clicked)
        self.process_btn.clicked.connect(self.__process_btn_on_clicked)
        self.setup_btn.clicked.connect(self.__setup_btn_on_clicked)
        self.hw_cbb.currentIndexChanged.connect(self.__hw_cbb_on_current_index_changed)

    def write_log(self, msg: str):
        text = f"{datetime.now().strftime('%d-%b-%Y %H:%M:%S')} - {msg}"
        self.log_txt.append(text)
        QApplication.processEvents()

    def __hw_cbb_on_current_index_changed(self, index: int):
        if self.hw_cbb.itemText(index) == "GPU":
            self.nb_cpu_cbb.setEnabled(False)
        else:
            self.nb_cpu_cbb.setEnabled(True)

    def __setup_btn_on_clicked(self):
        if self.model_cbb.currentData() is None:
            QMessageBox.critical(self, "Error", "No model was selected")
            return
        self._notification = QMessageBox()
        self._notification.setIcon(QMessageBox.Icon.Information)
        self._notification.setWindowTitle("Setup")
        self._notification.setText("Setting context speed to text")
        self._notification.setStandardButtons(QMessageBox.StandardButton.NoButton)
        self._bg_thread = WorkerThread(func=self.__thread_setup)
        self._bg_thread.started.connect(self.__bg_thread_on_started)
        self._bg_thread.finished.connect(self.__bg_thread_on_finished)
        self._bg_thread.start()

    def __bg_thread_on_started(self):
        if self._notification is not None:
            self._notification.show()
        if self._progress_bar is not None:
            self._progress_bar.show()

    def __bg_thread_on_finished(self):
        if self._notification is not None:
            self._notification.close()
            self._notification = None
        if self._progress_bar is not None:
            self._progress_bar.close()
            self._progress_bar = None
        self._bg_thread.wait()
        self._bg_thread = None

    def __thread_setup(self):
        nb_threads = self.nb_cpu_cbb.currentData()
        device = self.hw_cbb.currentData()
        model_path = self.model_cbb.currentData()
        if self.stt is not None and self.stt.nb_threads == nb_threads and self.stt.device == device and self.stt.model_path == model_path:
            self.write_log(f"Already setup with this config, do nothing")
            return
        self.stt = SpeechToText(model_path=model_path, device=device, nb_threads=nb_threads, log_func=self.write_log)

    def __out_open_folder_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.out_dir_txt.setText(str(path))

    def __thread_process(self):
        files = []
        lang = self.lang_cbb.currentData()
        for idx in range(self.in_tree.topLevelItemCount()):
            parent_item = self.in_tree.topLevelItem(idx)
            for k in range(parent_item.childCount()):
                child = parent_item.child(k)
                file_path = Path(parent_item.text(0)).joinpath(child.text(0))
                files.append(file_path)
        output_path = Path(self.out_dir_txt.toPlainText())
        for file in files:
            self.write_log(f"Process: {file} beginning")
            self._progress_bar.set_content(str(file))
            if not self.stt.process_audio(file, output_path, lang):
                break
            self.write_log(f"Process: {file} done")

    def __progress_bar_cancel_button_on_clicked(self):
        self.stt.set_abort(True)

    def __process_btn_on_clicked(self):
        out_path = self.out_dir_txt.toPlainText()
        if len(out_path) == 0 or not Path(out_path).exists():
            self.write_log(f"Output folder not exists: {out_path}")
            return
        self.write_log(f"Start processing speed to text, output to folder `{out_path}`")
        if self.stt is None:
            self.write_log("No configuration was setup yet. Setup first")
            return

        self._progress_bar = ProgressDialog()
        self._bg_thread = WorkerThread(func=self.__thread_process)
        self._bg_thread.started.connect(self.__bg_thread_on_started)
        self._bg_thread.finished.connect(self.__bg_thread_on_finished)
        self._progress_bar.cancel_button.clicked.connect(self.__progress_bar_cancel_button_on_clicked)
        self.stt.progress_changed.connect(self._progress_bar.set_progress)
        self._bg_thread.start()

    def __log_clear_btn_on_clicked(self):
        self.log_txt.setText("")
        QApplication.processEvents()

    def __in_tree_on_item_clicked(self, item: QTreeWidgetItem, column: int):
        if column == 1:
            parent_item = item.parent()
            if parent_item is None:
                idx = self.in_tree.indexOfTopLevelItem(item)
                self.in_tree.takeTopLevelItem(idx)
            else:
                parent_item.removeChild(item)

    def __in_add_folder_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        parent = Path(selected)
        parent_item: Optional[QTreeWidgetItem] = None
        for idx in range(self.in_tree.topLevelItemCount()):
            item = self.in_tree.topLevelItem(idx)
            item_path = item.text(0)
            if item_path == str(parent):
                parent_item = item
                break
        if parent_item is None:
            parent_item = create_qtreewidgetitem(self.in_tree, str(parent))
        audio_extensions = {'.mp3', '.wav', '.flac', '.ogg', '.aac', '.m4a', '.webm'}
        children = []
        for idx in range(parent_item.childCount()):
            child = parent_item.child(idx)
            children.append(child.text(0))
        for file_path in parent.glob("*"):
            if file_path.is_file() and file_path.suffix.lower() in audio_extensions:
                if file_path.name in children:
                    continue
                create_qtreewidgetitem(parent_item, file_path.name)

    def __in_add_file_btn_on_clicked(self):
        selected = dialog_open_file(filters="Audio Files (*.mp3 *.wav *.flac *.ogg *.aac *.m4a *.webm)", multi_sel=True)
        if selected is None:
            return
        for file in selected:
            path = Path(file)
            parent = path.parent
            name = path.name
            parent_item: Optional[QTreeWidgetItem] = None
            for idx in range(self.in_tree.topLevelItemCount()):
                item = self.in_tree.topLevelItem(idx)
                item_path = item.text(0)
                if str(parent) == item_path:
                    parent_item = item
                    break
            if parent_item is None:
                parent_item = create_qtreewidgetitem(self.in_tree, str(parent))
                create_qtreewidgetitem(parent_item, name)
            else:
                is_dup = False
                for idx in range(parent_item.childCount()):
                    child = parent_item.child(idx)
                    if child.text(0) == name:
                        is_dup = True
                        break
                if not is_dup:
                    create_qtreewidgetitem(parent_item, name)

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_lay = QHBoxLayout()
        central_widget.setLayout(main_lay)

        inout_lay = QVBoxLayout()
        log_lay = QVBoxLayout()
        main_lay.addLayout(inout_lay)
        main_lay.addSpacing(2)
        main_lay.addLayout(log_lay)

        # inout_lay design
        inout_lay.addWidget(self.in_tree)
        in_btn_lay = QHBoxLayout()
        in_btn_lay.setAlignment(Qt.AlignmentFlag.AlignRight)
        in_btn_lay.addWidget(self.in_add_file_btn)
        in_btn_lay.addWidget(self.in_add_folder_btn)
        inout_lay.addLayout(in_btn_lay)
        out_lay = QHBoxLayout()
        out_lay.addWidget(self.out_dir_txt)
        out_lay.addWidget(self.out_open_folder_btn, alignment=Qt.AlignmentFlag.AlignBottom)
        inout_lay.addLayout(out_lay)

        # log_lay design
        log_lay.addWidget(self.log_txt)

        model_cfg_lay = QGridLayout()
        model_cfg_lay.addWidget(QLabel("Language"), 0, 0)
        model_cfg_lay.addWidget(self.lang_cbb, 0, 1)
        model_cfg_lay.addWidget(QLabel("Model"), 0, 2)
        model_cfg_lay.addWidget(self.model_cbb, 0, 3)
        model_cfg_lay.addWidget(QLabel("Hardware"), 1, 0)
        model_cfg_lay.addWidget(self.hw_cbb, 1, 1)
        model_cfg_lay.addWidget(QLabel("Threads"), 1, 2)
        model_cfg_lay.addWidget(self.nb_cpu_cbb, 1, 3)
        log_lay.addLayout(model_cfg_lay)

        log_lay.addWidget(self.setup_btn)

        log_btn_lay = QHBoxLayout()
        log_btn_lay.setAlignment(Qt.AlignmentFlag.AlignRight)
        log_btn_lay.addWidget(self.log_clear_btn)
        log_btn_lay.addWidget(self.process_btn)
        log_lay.addLayout(log_btn_lay)


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
