from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import secrets


class Account:
    """Represent a bank account with checking and savings."""

    def __init__(self, name: str, salt: str,
                 digest: str, balance: int = 0,
                 savings: int = 0) -> None:
        """Initialize a bank account."""
        self.name = name
        self.__salt = salt
        self.__digest = digest
        self.__balance = balance
        self.__savings = savings

    @staticmethod
    def hash_password(password: str, salt: str) -> str:
        """Generate a password hash."""
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            bytes.fromhex(salt),
            600000
        ).hex()

    @classmethod
    def create(cls, name: str, password: str) -> 'Account':
        """Create a new bank account."""
        if not name.strip():
            raise ValueError('Enter an account name.')

        if len(password) < 8:
            raise ValueError(
                'Password must contain at least 8 characters.'
            )

        salt = secrets.token_hex(16)

        return cls(
            name.strip(),
            salt,
            cls.hash_password(password, salt)
        )

    def verify(self, password: str) -> bool:
        """Check the account password."""
        return hmac.compare_digest(
            self.__digest,
            self.hash_password(password, self.__salt)
        )

    @property
    def balance(self) -> int:
        """Return the checking balance in cents."""
        return self.__balance

    @property
    def savings(self) -> int:
        """Return the savings balance in cents."""
        return self.__savings

    def change(self, cents: int) -> None:
        """Update the checking balance."""
        if cents == 0:
            raise ValueError('Enter a positive amount.')

        if self.__balance + cents < 0:
            raise ValueError('Insufficient checking funds.')

        self.__balance += cents

    def transfer_to_savings(self, cents: int) -> None:
        """Transfer money from checking to savings."""
        if cents <= 0:
            raise ValueError('Enter a positive amount.')

        if cents > self.__balance:
            raise ValueError('Insufficient checking funds.')

        self.__balance -= cents
        self.__savings += cents

    def transfer_to_checking(self, cents: int) -> None:
        """Transfer money from savings to checking."""
        if cents <= 0:
            raise ValueError('Enter a positive amount.')

        if cents > self.__savings:
            raise ValueError('Insufficient savings funds.')

        self.__savings -= cents
        self.__balance += cents

    def record(self) -> list[str]:
        """Return account information for CSV storage."""
        return [
            self.name,
            self.__salt,
            self.__digest,
            str(self.balance),
            str(self.savings)
        ]


def parse_amount(value: str) -> int:
    """Convert a positive dollar amount to cents."""
    if not value.strip():
        raise ValueError('Enter an amount.')

    try:
        amount = Decimal(value)

        if not amount.is_finite():
            raise ValueError('Enter a valid number.')

        if amount <= 0:
            raise ValueError('Enter a positive amount.')

        if amount > 1000000:
            raise ValueError('Amount cannot exceed $1,000,000.')

        if amount * 100 != int(amount * 100):
            raise ValueError('Use at most two decimal places.')

        return int(amount * 100)

    except InvalidOperation as error:
        raise ValueError('Enter a valid number.') from error
