import math
import subprocess
import sys
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QGridLayout, QTextEdit, QPushButton, QComboBox, QFrame, QMessageBox,
                             QCheckBox, QVBoxLayout)

from custom_widgets import dialog_open_file, do_cmd, WorkerThread, YSlider, dialog_open_folder, srt_get_duration, av_get_duration


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tool Video")
        self.setFixedSize(1280, 500)
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        window_geometry = self.frameGeometry()
        x = (screen_geometry.width() - window_geometry.width()) // 2
        y = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x, y)

        self.color_list = [
            ("black", 0, "000000"),
            ("white", 1, "ffffff"),
            ("red", 2, "0000ff"),
            ("pink", 3, "cbc0ff"),
            ("orange", 4, "00a5ff"),
            ("yellow", 5, "00ffff"),
            ("purple", 6, "fae6e6"),
            ("green", 7, "008000"),
            ("blue", 8, "ff0000"),
            ("brown", 9, "2a2aa5"),
            ("gray", 10, "808080"),
        ]
        self.font_list = [("Arial", 0), ("Times New Roman", 1), ("DejaVu Serif", 2), ("Console", 3)]
        self.size_list = [ele for ele in range(20, 41)]
        margin = 20
        self.pos_list = [
            ("top left", 0, f"x={margin}:y={margin}"),
            ("center left", 1, f"x={margin}:y=(main_h-overlay_h)/2"),
            ("bottom left", 2, f"x={margin}:y=main_h-overlay_h-{margin}"),
            ("top center", 3, f"x=(main_w-overlay_w)/2:y={margin}"),
            ("center", 4, f"x=(main_w-overlay_w)/2:y=(main_h-overlay_h)/2"),
            ("bottom center", 5, f"x=(main_w-overlay_w)/2:y=main_h-overlay_h-{margin}"),
            ("top right", 6, f"x=main_w-overlay_w-{margin}:y={margin}"),
            ("center right", 7, f"x=main_w-overlay_w-{margin}:y=(main_h-overlay_h)/2"),
            ("bottom right", 8, f"x=main_w-overlay_w-{margin}:y=main_h-overlay_h-{margin}")
        ]
        self.current_dir = Path(__file__).parent.resolve()
        self.tmp_audio = self.current_dir.joinpath("tmp_audio.mp4")
        self.tmp_video = self.current_dir.joinpath("tmp_video.mp4")
        self.ffmpeg_path = self.current_dir.joinpath("assets/bins/ffmpeg.exe")
        if not self.ffmpeg_path.exists():
            print(f"ffmpeg not found in {self.ffmpeg_path.parent}")
            self.close()

        self.out_path_txt = QTextEdit()
        self.out_path_btn = QPushButton("Output folder")
        self.video_path_txt = QTextEdit()
        self.open_video_btn = QPushButton("Open video")
        self.voice_path_txt = QTextEdit()
        self.open_voice_btn = QPushButton("Open voice")
        self.music_path_txt = QTextEdit()
        self.open_music_btn = QPushButton("Open music")
        self.sub_path_txt = QTextEdit()
        self.open_sub_btn = QPushButton("Open subtitle")
        self.sub_font_cbb = QComboBox()
        self.sub_size_cbb = QComboBox()
        self.sub_color_cbb = QComboBox()
        self.sub_border_color_cbb = QComboBox()
        self.logo_path_txt = QTextEdit()
        self.open_logo_btn = QPushButton("Open logo")
        self.logo_pos_cbb = QComboBox()
        self.process_btn = QPushButton("Process")
        self.sub_bold_chk = QCheckBox("Bold")
        self.sub_italic_chk = QCheckBox("Italic")
        self.gpu_chk = QCheckBox("GPU")
        self.music_weight_sld = YSlider(0, 10, 1, "Music volume", width=600)
        self.voice_weight_sld = YSlider(0, 10, 1, "Voice volume", width=600)
        try:
            subprocess.check_output('nvidia-smi')
        except Exception as e:
            self.gpu_chk.setEnabled(False)
            print(f"No cuda found {e}")

        txt_w, txt_h = 500, 65
        cbb_w, cbb_h = 300, 50
        btn_w, btn_h = 100, 30
        self.out_path_txt.setFixedSize(txt_w, txt_h)
        self.video_path_txt.setFixedSize(txt_w, txt_h)
        self.voice_path_txt.setFixedSize(txt_w, txt_h)
        self.music_path_txt.setFixedSize(txt_w, txt_h)
        self.sub_path_txt.setFixedSize(txt_w, txt_h)
        self.logo_path_txt.setFixedSize(txt_w, txt_h)
        self.out_path_btn.setFixedSize(btn_w, btn_h)
        self.open_video_btn.setFixedSize(btn_w, btn_h)
        self.open_voice_btn.setFixedSize(btn_w, btn_h)
        self.open_music_btn.setFixedSize(btn_w, btn_h)
        self.open_sub_btn.setFixedSize(btn_w, btn_h)
        self.open_logo_btn.setFixedSize(btn_w, btn_h)
        self.logo_pos_cbb.setFixedSize(cbb_w, cbb_h)
        self.logo_pos_cbb.addItem(f"Select logo position, default: {self.pos_list[0][0]}", self.pos_list[0][1])
        for ele in self.pos_list:
            self.logo_pos_cbb.addItem(ele[0], ele[1])
        self.sub_size_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_size_cbb.addItem(f"Select subtitle size, default: {self.size_list[0]}", self.size_list[0])
        for ele in self.size_list:
            self.sub_size_cbb.addItem(str(ele), ele)
        self.sub_font_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_font_cbb.addItem(f"Select subtitle font. default: {self.font_list[0][0]}", self.font_list[0][1])
        for ele in self.font_list:
            self.sub_font_cbb.addItem(ele[0], ele[1])
        self.sub_color_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_color_cbb.addItem(f"Select subtitle color, default: {self.color_list[0][0]}", self.color_list[0][1])
        for ele in self.color_list:
            self.sub_color_cbb.addItem(ele[0], ele[1])
        self.sub_border_color_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_border_color_cbb.addItem(f"Select border color, default: {self.color_list[0][0]}", self.color_list[0][1])
        for ele in self.color_list:
            self.sub_border_color_cbb.addItem(ele[0], ele[1])
        self.out_path_txt.setPlaceholderText("output video path")
        self.video_path_txt.setPlaceholderText("video file path")
        self.voice_path_txt.setPlaceholderText("voice file path")
        self.music_path_txt.setPlaceholderText("music file path")
        self.sub_path_txt.setPlaceholderText("subtitle file path")
        self.logo_path_txt.setPlaceholderText("logo file path")
        self.process_btn.setFixedSize(btn_w, btn_h)

        self._notification: Optional[QMessageBox] = None
        self._bg_thread: Optional[WorkerThread] = None

        self.__init_ui()
        self.__connect_signal()

    def __init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_lay = QHBoxLayout()
        central_widget.setLayout(main_lay)

        left_lay = QGridLayout()
        right_lay = QVBoxLayout()
        main_lay.addLayout(left_lay)
        main_lay.addSpacing(5)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        main_lay.addWidget(line)
        main_lay.addLayout(right_lay)

        left_lay.addWidget(self.video_path_txt, 0, 0)
        left_lay.addWidget(self.open_video_btn, 0, 1)
        left_lay.addWidget(self.voice_path_txt, 1, 0)
        left_lay.addWidget(self.open_voice_btn, 1, 1)
        left_lay.addWidget(self.music_path_txt, 2, 0)
        left_lay.addWidget(self.open_music_btn, 2, 1)
        left_lay.addWidget(self.logo_path_txt, 3, 0)
        left_lay.addWidget(self.open_logo_btn, 3, 1)
        left_lay.addWidget(self.out_path_txt, 4, 0)
        left_lay.addWidget(self.out_path_btn, 4, 1)
        left_lay.addWidget(self.logo_pos_cbb, 5, 0, 2, 1)

        right_h0_lay = QHBoxLayout()
        right_h0_lay.addWidget(self.sub_path_txt)
        right_h0_lay.addWidget(self.open_sub_btn)
        right_lay.addLayout(right_h0_lay)
        right_h1_lay = QHBoxLayout()
        right_h1_lay.addWidget(self.sub_font_cbb)
        right_h1_lay.addWidget(self.sub_size_cbb)
        right_lay.addLayout(right_h1_lay)
        right_h2_lay = QHBoxLayout()
        right_h2_lay.addWidget(self.sub_color_cbb)
        right_h2_lay.addWidget(self.sub_border_color_cbb)
        right_lay.addLayout(right_h2_lay)
        right_h3_lay = QHBoxLayout()
        right_h3_lay.addWidget(self.sub_bold_chk)
        right_h3_lay.addWidget(self.sub_italic_chk)
        right_h3_lay.addWidget(self.gpu_chk)
        right_lay.addLayout(right_h3_lay)
        right_h4_lay = QHBoxLayout()
        right_lay.addWidget(self.music_weight_sld)
        right_lay.addWidget(self.voice_weight_sld)
        # right_lay.addLayout(right_h4_lay)
        right_lay.addWidget(self.process_btn)

    def __connect_signal(self):
        self.open_video_btn.clicked.connect(self.__open_video_btn_on_clicked)
        self.open_voice_btn.clicked.connect(self.__open_voice_btn_on_clicked)
        self.open_music_btn.clicked.connect(self.__open_music_btn_on_clicked)
        self.open_sub_btn.clicked.connect(self.__open_sub_btn_on_clicked)
        self.open_logo_btn.clicked.connect(self.__open_logo_btn_on_clicked)
        self.process_btn.clicked.connect(self.__process_btn_on_clicked)
        self.out_path_btn.clicked.connect(self.__open_output_btn_on_clicked)

    def __bg_thread_on_started(self):
        if self._notification is not None:
            self._notification.show()

    def __bg_thread_on_finished(self):
        if self._notification is not None:
            self._notification.close()
            self._notification = None
        self._bg_thread.wait()
        self._bg_thread = None

    def __open_output_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.out_path_txt.setText(str(path))

    def __open_video_btn_on_clicked(self):
        selected = dialog_open_file()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.video_path_txt.setText(str(path))

    def __open_voice_btn_on_clicked(self):
        selected = dialog_open_file()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.voice_path_txt.setText(str(path))

    def __open_music_btn_on_clicked(self):
        selected = dialog_open_file()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.music_path_txt.setText(str(path))

    def __open_sub_btn_on_clicked(self):
        selected = dialog_open_file()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.sub_path_txt.setText(str(path))

    def __open_logo_btn_on_clicked(self):
        selected = dialog_open_file()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.logo_path_txt.setText(str(path))

    def __thread_process(self):
        video_path = Path(self.video_path_txt.toPlainText()).resolve()
        music_path = Path(self.music_path_txt.toPlainText()).resolve()
        voice_path = Path(self.voice_path_txt.toPlainText()).resolve()
        sub_path = Path(self.sub_path_txt.toPlainText()).resolve()
        logo_path = Path(self.logo_path_txt.toPlainText()).resolve()
        output_path = Path(self.out_path_txt.toPlainText()).resolve()

        idx = 0
        out_video_path = output_path.joinpath(f"{voice_path.stem}_{idx}.mp4")
        while out_video_path.exists():
            idx += 1
            out_video_path = output_path.joinpath(f"{voice_path.stem}_{idx}.mp4")

        # transcode audio
        music_weight = self.music_weight_sld.get_value()
        voice_weight = self.voice_weight_sld.get_value()
        weights = f'weights="{music_weight:.1f} {voice_weight:.1f}"'
        cmd = [
            f'"{str(self.ffmpeg_path)}"', "-stream_loop", "-1", "-i", f'"{music_path}"', "-i", f'"{voice_path}"', "-filter_complex",
            f'[0:a][1:a]amix=duration=shortest:{weights}[audio]', "-map", '"[audio]"', "-c:a", "aac", "-ac", "2", "-ar", "48000",
            f'"{self.tmp_audio}"', "-y"
        ]
        do_cmd(cmd)

        # transcode video
        logo_pos = self.pos_list[self.logo_pos_cbb.currentData()][2]
        text_color = self.color_list[self.sub_color_cbb.currentData()][2]
        border_color = self.color_list[self.sub_border_color_cbb.currentData()][2]
        font_name = self.font_list[self.sub_font_cbb.currentData()][0]
        font_size = self.sub_size_cbb.currentData()
        is_bold = 1 if self.sub_bold_chk.checkState() == Qt.CheckState.Checked else 0
        is_italic = 1 if self.sub_italic_chk.checkState() == Qt.CheckState.Checked else 0
        using_gpu = self.gpu_chk.checkState() == Qt.CheckState.Checked
        sub_path_str = sub_path.as_posix().replace(":", r"\:")
        overlay_fil = f"[0:v][1:v]overlay={logo_pos}[v1]"
        sub_duration = srt_get_duration(str(sub_path))
        video_duration = av_get_duration(str(video_path))
        if using_gpu:
            overlay_fil = f"[0:v]hwupload_cuda[main];[1:v]hwupload_cuda[logo];[main][logo]overlay_cuda={logo_pos},hwdownload[v1]"
        fil = (f"{overlay_fil};[v1]subtitles=f='{sub_path_str}':force_style='Fontname={font_name},Fontsize={font_size},"
               f"PrimaryColour=&H00{text_color},OutlineColour=&H00{border_color},Bold={is_bold},Italic={is_italic}'[v2]")
        h264_encoder = "libx264"
        cmd = [f'"{str(self.ffmpeg_path)}"']
        if using_gpu:
            h264_encoder = "h264_nvenc"
        cmd += [
            '-stream_loop', f'{math.ceil(sub_duration / video_duration) - 1}', '-i', f'"{video_path}"', '-i', f'"{logo_path}"',
            '-filter_complex', f'"{fil}"', "-map", '"[v2]"', "-c:v", h264_encoder, "-preset", "slow", f'"{self.tmp_video}"', "-y"
        ]
        do_cmd(cmd)

        # merge audio and video
        cmd = [
            f'"{str(self.ffmpeg_path)}"', '-stream_loop', '-1', '-i', f'"{self.tmp_video}"', "-i", f'"{self.tmp_audio}"', '-map', '0:v', '-map',
            '1:a', "-c",
            "copy", '-shortest', f'"{out_video_path}"', "-y"
        ]
        do_cmd(cmd)

    def __process_btn_on_clicked(self):
        video_path = Path(self.video_path_txt.toPlainText()).resolve()
        if not video_path.exists():
            QMessageBox.critical(self, "Error", "video file path not found!")
            return
        music_path = Path(self.music_path_txt.toPlainText()).resolve()
        if not music_path.exists():
            QMessageBox.critical(self, "Error", "music background file path not found!")
            return
        voice_path = Path(self.voice_path_txt.toPlainText()).resolve()
        if not voice_path.exists():
            QMessageBox.critical(self, "Error", "voice file path not found!")
            return
        out_path = Path(self.out_path_txt.toPlainText()).resolve()
        if not out_path.exists():
            QMessageBox.critical(self, "Error", "output video path not found!")
            return

        self._notification = QMessageBox()
        self._notification.setIcon(QMessageBox.Icon.Information)
        self._notification.setWindowTitle("Setup")
        self._notification.setText("Processing video")
        self._notification.setStandardButtons(QMessageBox.StandardButton.NoButton)
        self._bg_thread = WorkerThread(func=self.__thread_process)
        self._bg_thread.started.connect(self.__bg_thread_on_started)
        self._bg_thread.finished.connect(self.__bg_thread_on_finished)
        self._bg_thread.start()

    def closeEvent(self, a0):
        self.tmp_audio.unlink(missing_ok=True)
        self.tmp_video.unlink(missing_ok=True)


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
