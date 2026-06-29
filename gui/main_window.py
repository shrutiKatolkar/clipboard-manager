import sys
import requests
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QListWidget, QListWidgetItem, QPushButton,
    QLabel, QFrame, QTextEdit
)
from PyQt6.QtCore import Qt
import pyperclip

API_URL = "http://127.0.0.1:8000/clips"


class ClipCard(QFrame):
    """A single clipboard entry shown as a rounded card inside the list."""

    def __init__(self, content: str, is_pinned: bool):
        super().__init__()
        self.setObjectName("pinnedCard" if is_pinned else "clipCard")

        layout = QHBoxLayout()
        layout.setContentsMargins(12, 10, 12, 10)

        preview = content[:150]
        if len(content) > 150:
            preview += "..."

        text_label = QLabel(preview)
        text_label.setWordWrap(True)
        layout.addWidget(text_label, stretch=1)

        if is_pinned:
            pin_badge = QLabel("📌")
            layout.addWidget(pin_badge)

        self.setLayout(layout)


class ClipboardManagerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Clipboard Manager")
        self.setGeometry(100, 100, 540, 620)

        self.clip_ids = []
        self.clip_contents = {}  # maps clip id -> full content, used by the side panel

        self.build_ui()
        self.load_clips()

    def build_ui(self):
        outer_layout = QHBoxLayout()
        outer_layout.setContentsMargins(18, 18, 18, 18)
        outer_layout.setSpacing(14)

        # ---- Left side: search bar + list + buttons ----
        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)

        header_row = QHBoxLayout()
        title = QLabel("Clipboard Manager")
        title.setObjectName("title")
        header_row.addWidget(title)

        self.count_badge = QLabel("0 items")
        self.count_badge.setObjectName("countBadge")
        header_row.addWidget(self.count_badge, alignment=Qt.AlignmentFlag.AlignRight)
        left_panel.addLayout(header_row)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍  Search your clipboard history...")
        self.search_bar.textChanged.connect(self.load_clips)
        left_panel.addWidget(self.search_bar)

        self.list_widget = QListWidget()
        self.list_widget.setSpacing(6)
        self.list_widget.itemClicked.connect(self.show_full_content)
        self.list_widget.itemDoubleClicked.connect(self.copy_selected_item)
        left_panel.addWidget(self.list_widget)

        hint = QLabel("Click to preview · Double-click to copy")
        hint.setObjectName("hintLabel")
        left_panel.addWidget(hint)

        button_row = QHBoxLayout()
        button_row.setSpacing(8)

        pin_button = QPushButton("Pin / Unpin")
        pin_button.clicked.connect(self.pin_selected_item)
        button_row.addWidget(pin_button)

        delete_button = QPushButton("Delete")
        delete_button.setObjectName("deleteButton")
        delete_button.clicked.connect(self.delete_selected_item)
        button_row.addWidget(delete_button)

        clear_button = QPushButton("Clear All")
        clear_button.setObjectName("deleteButton")
        clear_button.clicked.connect(self.clear_history)
        button_row.addWidget(clear_button)

        left_panel.addLayout(button_row)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        left_panel.addWidget(self.status_label)

        # ---- Right side: full content preview panel ----
        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)

        preview_header = QHBoxLayout()
        preview_title = QLabel("Full Content")
        preview_title.setObjectName("title")
        preview_header.addWidget(preview_title)

        close_preview_button = QPushButton("✕ Close")
        close_preview_button.setObjectName("deleteButton")
        close_preview_button.clicked.connect(self.hide_preview)
        preview_header.addWidget(close_preview_button, alignment=Qt.AlignmentFlag.AlignRight)

        right_panel.addLayout(preview_header)

        self.preview_box = QTextEdit()
        self.preview_box.setReadOnly(True)
        self.preview_box.setPlaceholderText("Select an item from the list to see its full content here...")
        right_panel.addWidget(self.preview_box)

        copy_from_preview_button = QPushButton("Copy This")
        copy_from_preview_button.clicked.connect(self.copy_selected_item)
        right_panel.addWidget(copy_from_preview_button)

        # ---- Combine both sides ----
        left_container = QWidget()
        left_container.setLayout(left_panel)

        self.right_container = QWidget()
        self.right_container.setLayout(right_panel)
        self.right_container.setVisible(False)  # hidden until a long item is clicked

        outer_layout.addWidget(left_container)
        outer_layout.addWidget(self.right_container, stretch=1)

        self.setLayout(outer_layout)
        self.apply_styles()

    def load_clips(self):
        search_text = self.search_bar.text()
        try:
            response = requests.get(API_URL, params={"search": search_text})
            clips = response.json()
        except Exception:
            self.status_label.setText("Backend not reachable. Is the server running?")
            return

        self.list_widget.clear()
        self.clip_ids = []
        self.clip_contents = {}

        for clip in clips:
            card = ClipCard(clip["content"], clip["is_pinned"])
            list_item = QListWidgetItem()
            list_item.setSizeHint(card.sizeHint())

            self.list_widget.addItem(list_item)
            self.list_widget.setItemWidget(list_item, card)
            self.clip_ids.append(clip["id"])
            self.clip_contents[clip["id"]] = clip["content"]

        self.count_badge.setText(f"{len(clips)} items")
        self.status_label.setText("")

    def get_selected_id(self):
        row = self.list_widget.currentRow()
        if row >= 0 and row < len(self.clip_ids):
            return self.clip_ids[row]
        return None

    def show_full_content(self, item):
        clip_id = self.get_selected_id()
        if clip_id is None:
            return
        full_content = self.clip_contents.get(clip_id, "")

        if len(full_content) > 150:
            self.preview_box.setPlainText(full_content)
            self.right_container.setVisible(True)
            if not self.isMaximized():
                self.resize(900, 620)
        else:
            self.right_container.setVisible(False)
            if not self.isMaximized():
                self.resize(540, 620)

    def hide_preview(self):
        self.right_container.setVisible(False)
        self.preview_box.clear()
        if not self.isMaximized():
            self.resize(540, 620)

    def copy_selected_item(self):
        clip_id = self.get_selected_id()
        if clip_id is None:
            return
        full_content = self.clip_contents.get(clip_id, "")
        pyperclip.copy(full_content)
        self.status_label.setText("Copied to clipboard")

    def pin_selected_item(self):
        clip_id = self.get_selected_id()
        if clip_id is None:
            return
        requests.patch(f"{API_URL}/{clip_id}/pin")
        self.load_clips()

    def delete_selected_item(self):
        clip_id = self.get_selected_id()
        if clip_id is None:
            return
        requests.delete(f"{API_URL}/{clip_id}")
        self.load_clips()
        self.preview_box.clear()
        self.right_container.setVisible(False)

    def clear_history(self):
        requests.delete(API_URL)
        self.load_clips()
        self.preview_box.clear()
        self.right_container.setVisible(False)

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #14141f;
                color: #e8e8f0;
                font-family: Segoe UI;
                font-size: 13px;
            }
            QLabel#title {
                font-size: 17px;
                font-weight: 700;
                color: #ffffff;
            }
            QLabel#countBadge {
                color: #9d8df1;
                font-size: 11px;
                font-weight: 600;
                background-color: #2a2640;
                border-radius: 10px;
                padding: 4px 10px;
            }
            QLineEdit {
                background-color: #1e1e2e;
                border: 1px solid #34344a;
                border-radius: 10px;
                padding: 11px;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #7c6cf6;
            }
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }
            QFrame#clipCard {
                background-color: #1e1e2e;
                border: 1px solid #2c2c42;
                border-radius: 10px;
            }
            QFrame#clipCard:hover {
                border: 1px solid #7c6cf6;
            }
            QFrame#pinnedCard {
                background-color: #221f3a;
                border: 1px solid #7c6cf6;
                border-radius: 10px;
            }
            QLabel#hintLabel {
                color: #5a5a72;
                font-size: 10px;
            }
            QTextEdit {
                background-color: #1e1e2e;
                border: 1px solid #34344a;
                border-radius: 10px;
                padding: 12px;
                color: #e8e8f0;
                font-family: Consolas;
                font-size: 12px;
            }
            QPushButton {
                background-color: #7c6cf6;
                border: none;
                border-radius: 9px;
                padding: 10px 14px;
                color: #ffffff;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #6a5ce0;
            }
            QPushButton#deleteButton {
                background-color: #1e1e2e;
                color: #c4c4d8;
                border: 1px solid #34344a;
            }
            QPushButton#deleteButton:hover {
                background-color: #2a2a40;
            }
            QLabel#statusLabel {
                color: #8888a0;
                font-size: 11px;
            }
        """)


def launch_app():
    app = QApplication(sys.argv)
    window = ClipboardManagerWindow()
    window.show()
    sys.exit(app.exec())