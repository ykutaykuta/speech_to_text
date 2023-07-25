import sys
from typing import Optional

from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QFileDialog, QVBoxLayout, QWidget, QTextEdit


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Audio tool")
        self.setGeometry(100, 100, 400, 300)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        self.input_btn = QPushButton("Select Input Folder")
        self.input_btn.clicked.connect(self.open_input_folder)
        layout.addWidget(self.input_btn)

        self.output_btn = QPushButton("Select Output Folder")
        self.output_btn.clicked.connect(self.open_output_folder)
        layout.addWidget(self.output_btn)

        self.text_edit = QTextEdit()
        layout.addWidget(self.text_edit)

        central_widget.setLayout(layout)

    def open_input_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Input Folder", "", QFileDialog.ShowDirsOnly)
        if folder:
            self.text_edit.append(f"Selected Input Folder: {folder}")

    def open_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder", "", QFileDialog.ShowDirsOnly)
        if folder:
            self.text_edit.append(f"Selected Output Folder: {folder}")


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    exit(main())
