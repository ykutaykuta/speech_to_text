from typing import Optional, List

import av
from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import QTreeWidget, QFileDialog, QTreeWidgetItem, QListView, QAbstractItemView, QTreeView


def av_get_duration(file_path: str) -> float:
    with av.open(file_path) as container:
        return container.duration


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
