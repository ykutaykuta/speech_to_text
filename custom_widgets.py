import subprocess
from typing import Optional, List

import av
from PyQt6.QtCore import Qt, QEvent, QThread
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import QTreeWidget, QFileDialog, QTreeWidgetItem, QListView, QAbstractItemView, QTreeView, QLabel, QVBoxLayout, QDialog, \
    QProgressBar, QPushButton


def do_cmd(command: List) -> int:
    cmd = " ".join(command)
    print(cmd)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, shell=True)
    while True:
        output = p.stdout.readline()
        if output == '' and p.poll() is not None:
            break
        print(output.strip())
    rc = p.poll()
    return rc


def av_get_duration(file_path: str) -> float:
    with av.open(file_path) as container:
        return container.duration / 1e6


def create_qtreewidgetitem(parent: QTreeWidget | QTreeWidgetItem, data: str):
    ret = QTreeWidgetItem(parent, [data, "Remove"])
    ret.setFont(1, QFont("", weight=QFont.Weight.Bold))
    ret.setForeground(1, Qt.GlobalColor.red)
    ret.setIcon(1, QIcon("assets/images/bin-64.png"))
    return ret


def dialog_open_folder() -> Optional[List[str]]:
    options = QFileDialog.Option.ReadOnly | QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.DontUseCustomDirectoryIcons
    file_dialog = QFileDialog()
    file_dialog.setFileMode(QFileDialog.FileMode.Directory)
    file_dialog.setOptions(options)
    if file_dialog.exec():
        return file_dialog.selectedFiles()


def dialog_open_file(mine_type: str = None, filters: str = None, multi_sel: bool = False) -> Optional[List[str]]:
    options = QFileDialog.Option.ReadOnly | QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.DontUseCustomDirectoryIcons
    file_dialog = QFileDialog()
    file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
    file_dialog.setOptions(options)
    if multi_sel:
        file_view: QListView = file_dialog.findChild(QListView, 'listView')
        if file_view:
            file_view.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        f_tree_view = file_dialog.findChild(QTreeView)
        if f_tree_view:
            f_tree_view.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
    if filters is not None:
        file_dialog.setNameFilters([filters])
    if mine_type is not None:
        file_dialog.setMimeTypeFilters([mine_type])
    if file_dialog.exec():
        return file_dialog.selectedFiles()


class YTreeWidget(QTreeWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._add_tree_line_stylesheet()
        self.setIndentation(20)  # Set the indentation to control the spacing between parent and child items

    def event(self, event):
        if event.type() == QEvent.Type.HoverMove:
            item = self.itemAt(event.oldPos())
            if item:
                column_under_cursor = self.columnAt(event.oldPos().x())
                if column_under_cursor == 1:
                    self.setCursor(Qt.CursorShape.PointingHandCursor)
                else:
                    self.unsetCursor()
        return super().event(event)

    def _add_tree_line_stylesheet(self):
        style = """
            QTreeWidget {
                background-color: lightgray;
                color: black;
            }

            QTreeWidget::item {
                border: 1px ridge gray;
                background-color: white;
                color: black;
                height: 30px;
            }
            
            QTreeWidget::item:hover {
                background-color: gray;
                color: black;
            }
            
            QTreeWidget::item:has-parent {
            }
        """
        self.setStyleSheet(style)


class ProgressDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Status")
        self.setFixedSize(400, 200)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setModal(True)

        self.layout = QVBoxLayout()
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("0%")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.__cancel_button_on_clicked)

        self.layout.addWidget(self.label)
        self.layout.addStretch(1)
        self.layout.addWidget(self.progress_bar)
        self.layout.addStretch(1)
        self.layout.addWidget(self.cancel_button)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setLayout(self.layout)

    def __cancel_button_on_clicked(self):
        self.progress_bar.setFormat("Cancelling...")

    def set_progress(self, value: int):
        if self.progress_bar.value() != value:
            self.progress_bar.setValue(value)
            self.progress_bar.setFormat(f"{value}%")
            self.update()

    def set_content(self, value: str):
        self.label.setText(value)


class WorkerThread(QThread):
    def __init__(self, func: callable, args=(), parent=None):
        super().__init__(parent)
        self._func = func
        self._args = args

    def run(self):
        if self._func is not None:
            self._func(*self._args)
