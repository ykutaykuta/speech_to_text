import sys
from pathlib import Path

from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QGridLayout, QTextEdit, QPushButton, QComboBox, QFrame, QMessageBox)

from custom_widgets import dialog_open_folder, do_cmd


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tool Video")
        self.setFixedSize(1280, 720)
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        window_geometry = self.frameGeometry()
        x = (screen_geometry.width() - window_geometry.width()) // 2
        y = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x, y)

        self.color_list = [("black", 0), ("white", 1)]
        self.font_list = [("Arial", 0), ("Times New Roman", 1), ("DejaVu Serif", 2)]
        self.size_list = [ele for ele in range(30, 41)]
        self.pos_list = [("top left", 0), ("bottom left", 1), ("top right", 2), ("bottom right", 3)]
        self.current_dir = Path(__file__).parent.resolve()
        self.tmp_audio = self.current_dir.joinpath("tmp_audio.m4a")
        self.tmp_video = self.current_dir.joinpath("tmp_video.m4v")
        self.ffmpeg_path = self.current_dir.joinpath("asserts/bins/ffmpeg.exe")
        if not self.ffmpeg_path.exists():
            print(f"ffmpeg not found in {self.ffmpeg_path.parent}")
            self.close()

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
        self.sub_nb_line_cbb = QComboBox()
        self.logo_path_txt = QTextEdit()
        self.open_logo_btn = QPushButton("Open logo")
        self.logo_pos_cbb = QComboBox()
        self.process_btn = QPushButton("Process")

        txt_w, txt_h = 500, 100
        cbb_w, cbb_h = 600, 50
        btn_w, btn_h = 100, 30
        self.video_path_txt.setFixedSize(txt_w, txt_h)
        self.voice_path_txt.setFixedSize(txt_w, txt_h)
        self.music_path_txt.setFixedSize(txt_w, txt_h)
        self.sub_path_txt.setFixedSize(txt_w, txt_h)
        self.logo_path_txt.setFixedSize(txt_w, txt_h)
        self.open_video_btn.setFixedSize(btn_w, btn_h)
        self.open_voice_btn.setFixedSize(btn_w, btn_h)
        self.open_music_btn.setFixedSize(btn_w, btn_h)
        self.open_sub_btn.setFixedSize(btn_w, btn_h)
        self.open_logo_btn.setFixedSize(btn_w, btn_h)
        self.logo_pos_cbb.setFixedSize(cbb_w, cbb_h)
        self.logo_pos_cbb.addItem("Select logo position", -1)
        for ele in self.pos_list:
            self.logo_pos_cbb.addItem(ele[0], ele[1])
        self.sub_size_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_size_cbb.addItem("Select subtitle size", -1)
        for ele in self.size_list:
            self.sub_size_cbb.addItem(str(ele), ele)
        self.sub_font_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_font_cbb.addItem("Select subtitle font", -1)
        for ele in self.font_list:
            self.sub_font_cbb.addItem(ele[0], ele[1])
        self.sub_color_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_color_cbb.addItem("Select subtitle color", -1)
        for ele in self.color_list:
            self.sub_color_cbb.addItem(ele[0], ele[1])
        self.sub_nb_line_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_nb_line_cbb.addItem("Select number of subtitle", -1)
        self.sub_border_color_cbb.setFixedSize(cbb_w, cbb_h)
        self.sub_border_color_cbb.addItem("Select subtitle border color", -1)
        for ele in self.color_list:
            self.sub_border_color_cbb.addItem(ele[0], ele[1])
        self.video_path_txt.setPlaceholderText("video file path")
        self.voice_path_txt.setPlaceholderText("voice file path")
        self.music_path_txt.setPlaceholderText("music file path")
        self.sub_path_txt.setPlaceholderText("subtitle file path")
        self.logo_path_txt.setPlaceholderText("logo file path")

        self.__init_ui()
        self.__connect_signal()

    def __init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_lay = QHBoxLayout()
        central_widget.setLayout(main_lay)

        left_lay = QGridLayout()
        right_lay = QGridLayout()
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
        left_lay.addWidget(self.logo_pos_cbb, 4, 0, 2, 1)

        right_lay.addWidget(self.sub_path_txt, 0, 0)
        right_lay.addWidget(self.open_sub_btn, 0, 1)
        right_lay.addWidget(self.sub_font_cbb, 1, 0, 2, 1)
        right_lay.addWidget(self.sub_size_cbb, 2, 0, 2, 1)
        right_lay.addWidget(self.sub_color_cbb, 3, 0, 2, 1)
        right_lay.addWidget(self.sub_border_color_cbb, 4, 0, 2, 1)
        right_lay.addWidget(self.sub_nb_line_cbb, 5, 0, 2, 1)
        right_lay.addWidget(self.process_btn, 6, 1)

    def __connect_signal(self):
        self.open_video_btn.clicked.connect(self.__open_video_btn_on_clicked)
        self.open_voice_btn.clicked.connect(self.__open_voice_btn_on_clicked)
        self.open_music_btn.clicked.connect(self.__open_music_btn_on_clicked)
        self.open_sub_btn.clicked.connect(self.__open_sub_btn_on_clicked)
        self.process_btn.clicked.connect(self.__process_btn_on_clicked)

    def __open_video_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.video_path_txt.setText(str(path))

    def __open_voice_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.voice_path_txt.setText(str(path))

    def __open_music_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.music_path_txt.setText(str(path))

    def __open_sub_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.sub_path_txt.setText(str(path))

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
        logo_path = Path(self.logo_path_txt.toPlainText()).resolve()
        if not logo_path.exists():
            QMessageBox.critical(self, "Error", "logo file path not found!")
            return

        # transcode audio
        cmd = [
            str(self.ffmpeg_path), "-i", str(music_path), "-i", str(voice_path), "-filter_complex",
            '[0:a][1:a]amix=duration=shortest:weight="0.25 1":normalize=0[audio]', "map", '"[audio]"', "-c:a", "aac", "-ac", "2", "-ar", "48000",
            str(self.tmp_audio), "-y"
        ]
        do_cmd(cmd)

        # transcode video
        sub_path = Path(self.sub_path_txt.toPlainText())
        if not logo_path.exists():
            print(f"{sub_path} file not found")
            cmd = [
                str(self.ffmpeg_path), '-i', str(video_path), ''
            ]
        else:
            pass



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
