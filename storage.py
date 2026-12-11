import csv
from pathlib import Path
from accounts import Account


class Storage:
    """Manage account and transaction files."""

    def __init__(self, folder: Path) -> None:
        """Initialize the storage directory."""
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict[str, Account]:
        """Load saved accounts."""
        path = self.folder / 'accounts.csv'

        if not path.exists():
            return {}

        with path.open(newline='', encoding='utf-8') as file:
            return {
                row[0]: Account(
                    row[0],
                    row[1],
                    row[2],
                    int(row[3]),
                    int(row[4]) if len(row) > 4 else 0
                )
                for row in csv.reader(file) if row
            }

    def save(self, accounts: dict[str, Account]) -> None:
        """Save all accounts."""
        path = self.folder / 'accounts.csv'
        temp = path.with_suffix('.tmp')

        with temp.open(
            'w', newline='', encoding='utf-8'
        ) as file:
            writer = csv.writer(file)
            writer.writerows(
                account.record()
                for account in accounts.values()
            )

        temp.replace(path)

    def log(self, name: str, action: str,
            cents: int) -> None:
        """Save a transaction."""
        path = self.folder / 'transactions.csv'

        with path.open(
            'a', newline='', encoding='utf-8'
        ) as file:
            csv.writer(file).writerow(
                [name, action, cents]
            )

    def history(self, name: str) -> list[str]:
        """Return the selected account's transactions."""
        path = self.folder / 'transactions.csv'

        if not path.exists():
            return []

        with path.open(newline='', encoding='utf-8') as file:
            return [
                f'{row[1]}: ${int(row[2]) / 100:.2f}'
                for row in csv.reader(file)
                if row and row[0] == name
            ]
