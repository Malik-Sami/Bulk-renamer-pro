import os
import sys
from turtle import left, right

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QLineEdit,
    QTextEdit, QFileDialog, QLabel, QCheckBox, QComboBox
)
from PyQt6.QtCore import Qt, QStringListModel
from PyQt6.QtWidgets import QCompleter
from PyQt6.QtWidgets import QFrame

class BulkRenamer(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Bulk Renamer Pro")
        self.resize(1000, 600)

        self.folder = ""
        self.files = []

        self.init_ui()
        self.apply_styles()

    # ---------------- UI ----------------
    def init_ui(self):
        main = QHBoxLayout()

        # LEFT
        left = QVBoxLayout()
        main.setContentsMargins(15, 15, 15, 15)
        main.setSpacing(10)

        left = QVBoxLayout()
        left.setSpacing(8)

        right = QVBoxLayout()
        right.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search files...")
        self.search.textChanged.connect(self.filter_files)

        self.completer = QCompleter()
        self.search.setCompleter(self.completer)

        self.select_all = QCheckBox("Select All")
        self.select_all.stateChanged.connect(self.toggle_select_all)

        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)

        left.addWidget(QLabel("Files"))
        left.addWidget(self.search)
        left.addWidget(self.select_all)
        left.addWidget(self.file_list)
        left.setSpacing(8)
        left.setContentsMargins(10, 10, 10, 10)


        # RIGHT
        right = QVBoxLayout()

        right.setSpacing(10)
        right.setContentsMargins(10, 10, 10, 10)
        self.btn_folder = QPushButton("Select Folder")
        self.btn_folder.clicked.connect(self.select_folder)

        # 🔁 SINGLE rename input (NEW)
        self.rename_input = QLineEdit()
        self.rename_input.setPlaceholderText("New name for selected files")

        self.template = QComboBox()
        self.template.addItems([
            "None",
            "{name}",
            "{index:03d}_{name}",
            "img_{index}_{name}",
            "{name}_v2",
        ])

        self.preview_btn = QPushButton("Preview")
        self.preview_btn.clicked.connect(self.preview)

        self.rename_btn = QPushButton("Rename Selected")
        self.rename_btn.clicked.connect(self.rename_files)

        self.preview_box = QTextEdit()
        self.preview_box.setReadOnly(True)

        right.addWidget(self.btn_folder)

        right.addWidget(QLabel("Rename Selected Files To"))
        right.addWidget(self.rename_input)

        right.addWidget(QLabel("Template"))
        right.addWidget(self.template)

        right.addWidget(self.preview_btn)
        right.addWidget(self.rename_btn)

        right.addWidget(QLabel("Preview"))
        right.addWidget(self.preview_box)

        main.addLayout(left, 2)
        main.addLayout(right, 1)

        

        self.setLayout(main)

    # ---------------- STYLE ----------------
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0f1115;
                color: #e6e6e6;
                font-size: 13px;
            }

            QPushButton {
                background-color: #2d88ff;
                border-radius: 8px;
                padding: 8px;
            }

            QPushButton:hover {
                background-color: #1a6fe0;
            }

            QLineEdit, QListWidget, QTextEdit, QComboBox {
                background-color: #161a22;
                border: 1px solid #2a2f3a;
                border-radius: 6px;
                padding: 6px;
            }
        """)

    # ---------------- FILES ----------------
    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self)
        if folder:
            self.folder = folder
            self.load_files()

    def load_files(self):
        self.file_list.clear()

        self.files = sorted([
            f for f in os.listdir(self.folder)
            if os.path.isfile(os.path.join(self.folder, f))
        ])

        for f in self.files:
            self.file_list.addItem(QListWidgetItem(f))

        self.completer.setModel(QStringListModel(self.files))

    def filter_files(self):
        q = self.search.text().lower()
        self.file_list.clear()

        for f in self.files:
            if q in f.lower():
                self.file_list.addItem(f)

    def toggle_select_all(self):
        if self.select_all.isChecked():
            self.file_list.selectAll()
        else:
            self.file_list.clearSelection()

    def get_selected(self):
        return [i.text() for i in self.file_list.selectedItems()]

    # ---------------- RENAME ENGINE ----------------
    def generate_name(self, base_name, index):
        base, ext = os.path.splitext(base_name)

        new_name = self.rename_input.text().strip()

        template = self.template.currentText()

        # If template is used
        if template != "None":
            base = template.replace("{name}", new_name or base)
            base = base.replace("{index}", str(index))
            base = base.replace("{index:03d}", f"{index:03d}")
        else:
            base = new_name or base

        return base + ext

    # ---------------- PREVIEW ----------------
    def preview(self):
        self.preview_box.clear()
        self.changes = []

        selected = self.get_selected()

        for i, file in enumerate(selected, 1):
            new_name = self.generate_name(file, i)

            if file != new_name:
                self.changes.append((file, new_name))
                self.preview_box.append(f"{file} → {new_name}")

        if not self.changes:
            self.preview_box.append("No changes detected.")

    # ---------------- APPLY ----------------
    def rename_files(self):
        if not hasattr(self, "changes") or not self.changes:
            return

        for old, new in self.changes:
            old_path = os.path.join(self.folder, old)
            new_path = os.path.join(self.folder, new)

            # avoid overwrite
            if not os.path.exists(new_path):
                os.rename(old_path, new_path)

        self.load_files()
        self.preview_box.clear()


# ---------------- RUN ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BulkRenamer()
    window.show()
    sys.exit(app.exec())

    