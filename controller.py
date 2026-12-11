from accounts import Account, parse_amount
from storage import Storage
from view import BankView


class Controller:
    """Connect the banking model and interface."""

    def __init__(self, view: BankView,
                 storage: Storage) -> None:
        """Initialize the controller."""
        self.view = view
        self.storage = storage
        self.accounts = storage.load()
        self.active: Account | None = None

        view.createButton.clicked.connect(self.create)
        view.loginButton.clicked.connect(self.login)
        view.logoutButton.clicked.connect(self.logout)
        view.depositButton.clicked.connect(self.deposit)
        view.withdrawButton.clicked.connect(self.withdraw)
        view.savingsButton.clicked.connect(self.to_savings)
        view.checkingButton.clicked.connect(self.to_checking)

    def create(self) -> None:
        """Create a new account."""
        try:
            account = Account.create(
                self.view.nameInput.text(),
                self.view.passwordInput.text()
            )

            if account.name in self.accounts:
                raise ValueError('Account already exists.')

            self.accounts[account.name] = account

            try:
                self.storage.save(self.accounts)
            except OSError:
                del self.accounts[account.name]
                raise

            self.view.message(
                'Account created. Please log in.'
            )

        except (ValueError, OSError) as error:
            self.view.message(str(error))

    def login(self) -> None:
        """Log in using a name and password."""
        name = self.view.nameInput.text().strip()
        password = self.view.passwordInput.text()
        account = self.accounts.get(name)

        if account is None or not account.verify(password):
            self.view.message('Invalid name or password.')
            return

        self.active = account
        self.view.passwordInput.clear()
        self.view.loginPanel.hide()
        self.view.accountPanel.show()
        self.refresh()
        self.view.message('Logged in.')

    def logout(self) -> None:
        """Log out and hide account information."""
        self.active = None

        self.view.balanceLabel.clear()
        self.view.savingsLabel.clear()
        self.view.historyList.clear()
        self.view.amountInput.clear()
        self.view.nameInput.clear()
        self.view.passwordInput.clear()

        self.view.accountPanel.hide()
        self.view.loginPanel.show()
        self.view.message('Logged out.')

    def refresh(self) -> None:
        """Display checking and savings balances."""
        if self.active is not None:
            self.view.balanceLabel.setText(
                f'{self.active.name} | Checking: '
                f'${self.active.balance / 100:.2f}'
            )

            self.view.savingsLabel.setText(
                f'Savings: ${self.active.savings / 100:.2f}'
            )

            self.view.historyList.clear()

            try:
                self.view.historyList.addItems(
                    self.storage.history(self.active.name)
                )
            except (OSError, ValueError) as error:
                self.view.message(str(error))

    def record_transaction(self, action: str,
                           cents: int) -> None:
        """Record a completed transaction."""
        if self.active is None:
            return

        self.view.amountInput.clear()

        try:
            self.storage.log(
                self.active.name, action, cents
            )
            self.view.message('Transaction complete.')

        except OSError:
            self.view.message(
                'Balance saved, but transaction history could not be saved.'
            )

    def transact(self, direction: int) -> None:
        """Process a deposit or withdrawal."""
        if self.active is None:
            return

        try:
            cents = parse_amount(
                self.view.amountInput.text()
            ) * direction

            self.active.change(cents)

            try:
                self.storage.save(self.accounts)
            except OSError:
                self.active.change(-cents)
                raise

            action = (
                'Deposit' if direction == 1
                else 'Withdrawal'
            )

            self.record_transaction(action, abs(cents))

        except (ValueError, OSError) as error:
            self.view.message(str(error))

        self.refresh()

    def transfer(self, to_savings: bool) -> None:
        """Transfer money between checking and savings."""
        if self.active is None:
            return

        try:
            cents = parse_amount(
                self.view.amountInput.text()
            )

            if to_savings:
                self.active.transfer_to_savings(cents)
                action = 'Transfer to Savings'
            else:
                self.active.transfer_to_checking(cents)
                action = 'Transfer to Checking'

            try:
                self.storage.save(self.accounts)

            except OSError:
                if to_savings:
                    self.active.transfer_to_checking(cents)
                else:
                    self.active.transfer_to_savings(cents)
                raise

            self.record_transaction(action, cents)

        except (ValueError, OSError) as error:
            self.view.message(str(error))

        self.refresh()

    def deposit(self) -> None:
        """Deposit money into checking."""
        self.transact(1)

    def withdraw(self) -> None:
        """Withdraw money from checking."""
        self.transact(-1)

    def to_savings(self) -> None:
        """Transfer money to savings."""
        self.transfer(True)

    def to_checking(self) -> None:
        """Transfer money to checking."""
        self.transfer(False)
