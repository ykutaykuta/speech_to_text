import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QTextEdit, QTreeWidgetItem

from custom_widgets import YTreeWidget, dialog_open_folder, dialog_open_file, create_qtreewidgetitem


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tool SRT")
        self.setFixedSize(1280, 720)
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        window_geometry = self.frameGeometry()
        x = (screen_geometry.width() - window_geometry.width()) // 2
        y = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x, y)

        self.in_tree = YTreeWidget()
        self.in_add_file_btn = QPushButton("Add file")
        self.in_add_folder_btn = QPushButton("Add folder")
        self.out_dir_txt = QTextEdit()
        self.out_open_folder_btn = QPushButton("Open folder")
        self.log_txt = QTextEdit()
        self.log_clear_btn = QPushButton("Clear log")
        self.process_btn = QPushButton("Process")

        # Set attributes for all widget
        self.in_tree.setFixedSize(800, 600)
        self.in_tree.setColumnCount(2)
        self.in_tree.setColumnWidth(0, 680)
        self.in_tree.setHeaderHidden(True)

        self._init_ui()
        self._connect_signal()

    def _connect_signal(self):
        self.in_tree.itemClicked.connect(self.__in_tree_on_item_clicked)
        self.in_add_folder_btn.clicked.connect(self.__in_add_folder_btn_on_clicked)
        self.in_add_file_btn.clicked.connect(self.__in_add_file_btn_on_clicked)
        self.out_open_folder_btn.clicked.connect(self.__out_open_folder_btn_on_clicked)
        self.log_clear_btn.clicked.connect(self.__log_clear_btn_on_clicked)
        self.process_btn.clicked.connect(self.__process_btn_on_clicked)

    def write_log(self, msg: str):
        text = f"{datetime.now().strftime('%d-%b-%Y %H:%M:%S')} - {msg}"
        self.log_txt.append(text)
        QApplication.processEvents()

    def __out_open_folder_btn_on_clicked(self):
        selected = dialog_open_folder()
        if selected is None:
            return
        selected = selected[0]
        path = Path(selected)
        self.out_dir_txt.setText(str(path))

    def __process_btn_on_clicked(self):
        out_path = self.out_dir_txt.toPlainText()
        if len(out_path) == 0 or not Path(out_path).exists():
            self.write_log(f"Output folder not exists: {out_path}")
            return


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
