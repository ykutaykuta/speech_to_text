# from pathlib import Path
#
# import av
#
# file = "E:\\freelancer\\speech_to_text\\audio.webm"
# container = av.open(str(Path(file)))
# print(container.duration)
#
# with av.open(str(audio_file)) as container:
# +            return container.duration

import sys
from PyQt6.QtWidgets import QApplication, QDialog, QVBoxLayout, QLabel, QProgressBar, QPushButton


class ProgressDialog(QDialog):
    def __init__(self, content: str, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Status")
        self.setMinimumWidth(300)

        self.layout = QVBoxLayout()
        self.label = QLabel("Progress: ")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.cancel_button = QPushButton("Cancel")

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.progress_bar)
        self.layout.addWidget(self.cancel_button)

        self.cancel_button.clicked.connect(self.close)

        self.setLayout(self.layout)

    def set_progress(self, value):
        self.progress_bar.setValue(value)

    def closeEvent(self, event):
        # Emit a signal here if you need to pass back the progress or result
        super().closeEvent(event)


class MainApp(QApplication):
    def __init__(self, argv):
        super().__init__(argv)

        self.progress_dialog = ProgressDialog("This is a title")
        self.progress_dialog.show()

        self.timer = self.startTimer(100)
        self.progress_value = 0

    def timerEvent(self, event):
        if self.progress_value < 100:
            self.progress_value += 1
            self.progress_dialog.set_progress(self.progress_value)
        else:
            self.killTimer(self.timer)
            self.progress_dialog.close()


if __name__ == "__main__":
    app = MainApp(sys.argv)
    sys.exit(app.exec())

