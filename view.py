from pathlib import Path
from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow


class BankView(QMainWindow):
    """Display the banking interface."""

    def __init__(self) -> None:
        """Load the interface and configure status messages."""
        super().__init__()

        uic.loadUi(
            str(Path(__file__).with_name('bank.ui')),
            self
        )

        self.accountPanel.hide()

        self.mainLayout.setContentsMargins(15, 15, 15, 15)
        self.statusLabel.setMinimumHeight(45)
        self.statusLabel.setWordWrap(True)

        self.message('Please log in.')

    def message(self, text: str) -> None:
        """Display a clear status or error message."""
        success_messages = (
            'Logged in.',
            'Logged out.',
            'Transaction complete.',
            'Account created. Please log in.'
        )

        if text in success_messages:
            color = '#4ADE80'
        elif text == 'Please log in.':
            color = '#FFFFFF'
        else:
            color = '#FF8080'

        self.statusLabel.setStyleSheet(
            f"color: {color};"
            "background-color: #252525;"
            "font-size: 15px;"
            "font-weight: bold;"
            "padding: 12px;"
            "border: 1px solid #555555;"
            "border-radius: 6px;"
        )

        self.statusLabel.setText(text)
