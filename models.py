from dataclasses import dataclass
from typing import Optional


@dataclass
class Customer:
    id: int
    name: str
    email: str
    phone: Optional[str]
    address: Optional[str]
    created_at: Optional[str] = None


@dataclass
class Account:
    id: int
    customer_id: int
    account_number: str
    balance: float
    status: str
    created_at: Optional[str] = None