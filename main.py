import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox
from view import BankView
from controller import Controller
from storage import Storage


def main() -> None:
    """Run the banking application."""
    app = QApplication(sys.argv)
    view = BankView()

    try:
        controller = Controller(
            view,
            Storage(Path.home() / '.student_banking')
        )

    except (OSError, ValueError) as error:
        QMessageBox.critical(
            view, 'Storage error', str(error)
        )
        return

    view.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
