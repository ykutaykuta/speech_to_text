import sys

from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QGridLayout, QTextEdit, QPushButton, QComboBox, QFrame)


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

        self.video_path_txt.setEnabled(False)
        self.video_path_txt.setPlaceholderText("video file path")
        self.voice_path_txt.setEnabled(False)
        self.voice_path_txt.setPlaceholderText("voice file path")
        self.music_path_txt.setEnabled(False)
        self.music_path_txt.setPlaceholderText("music file path")
        self.sub_path_txt.setEnabled(False)
        self.sub_path_txt.setPlaceholderText("subtitle file path")

        self._init_ui()

    def _init_ui(self):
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
        left_lay.addWidget(self.logo_pos_cbb, 3, 0, 2, 1)

        right_lay.addWidget(self.sub_path_txt, 0, 0)
        right_lay.addWidget(self.open_sub_btn, 0, 1)
        right_lay.addWidget(self.sub_font_cbb, 1, 0)
        right_lay.addWidget(self.sub_size_cbb, 1, 1)
        right_lay.addWidget(self.sub_color_cbb, 2, 0)
        right_lay.addWidget(self.sub_border_color_cbb, 2, 1)
        right_lay.addWidget(self.sub_nb_line_cbb, 3, 0)
        right_lay.addWidget(self.process_btn, 3, 1)


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
