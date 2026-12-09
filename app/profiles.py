"""The three dataset profiles and the fields each one needs.

A profile tells the app which columns to look for (auto-suggested mapping),
which fields are required (missing values are flagged), and which checks apply.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    required: bool
    description: str
    hints: tuple[str, ...] = ()  # lowercase header names used to auto-suggest a mapping


@dataclass(frozen=True)
class Profile:
    key: str
    label: str
    description: str
    fields: tuple[Field, ...]

    @property
    def required_fields(self) -> tuple[Field, ...]:
        return tuple(f for f in self.fields if f.required)

    @property
    def optional_fields(self) -> tuple[Field, ...]:
        return tuple(f for f in self.fields if not f.required)


PEOPLE = Profile(
    key="people",
    label="People",
    description="Customers, donors, members, or clients.",
    fields=(
        Field(
            "name",
            "Name",
            True,
            "Full name, or first and last name in separate columns.",
            ("name", "full_name", "first_name", "last_name", "firstname", "lastname"),
        ),
        Field("email", "Email", True, "Email address.", ("email", "e-mail", "email_address")),
        Field("phone", "Phone", True, "Phone number.", ("phone", "phone_number", "mobile", "tel")),
        Field("zip", "ZIP code", True, "US ZIP code.", ("zip", "zipcode", "zip_code", "postal")),
        Field("address", "Street address", False, "Street address.", ("address", "street")),
        Field("city", "City", False, "City.", ("city", "town")),
        Field("state", "State", False, "State.", ("state", "st", "province")),
    ),
)

TRANSACTIONS = Profile(
    key="transactions",
    label="Transactions",
    description="Sales, donations, or payments.",
    fields=(
        Field(
            "transaction_date",
            "Date",
            True,
            "When the transaction happened.",
            ("date", "transaction_date", "invoicedate", "created_at"),
        ),
        Field(
            "amount",
            "Amount",
            True,
            "Money amount (or price).",
            ("amount", "total", "price", "value", "gift_amount"),
        ),
        Field(
            "customer_id",
            "Customer or donor ID",
            True,
            "Who the transaction belongs to (an ID, or an email if there is no ID).",
            ("customer_id", "customer id", "donor_id", "customerid", "email"),
        ),
        Field(
            "transaction_id",
            "Transaction ID",
            False,
            "Invoice, receipt, or payment number.",
            ("transaction_id", "invoice", "invoiceno", "receipt", "payment_id"),
        ),
        Field(
            "item_id",
            "Item ID",
            False,
            "Product or fund code.",
            ("item_id", "stockcode", "sku", "product_id", "fund"),
        ),
        Field("quantity", "Quantity", False, "Units sold.", ("quantity", "qty", "units")),
        Field(
            "category",
            "Category",
            False,
            "Product, campaign, or payment category.",
            ("category", "type", "campaign"),
        ),
    ),
)

INVENTORY = Profile(
    key="inventory",
    label="Inventory",
    description="Items and stock counts.",
    fields=(
        Field("item_id", "Item ID", True, "SKU or item code.", ("item_id", "sku", "stockcode")),
        Field(
            "item_name",
            "Item name",
            True,
            "Item description.",
            ("item_name", "name", "description", "product"),
        ),
        Field(
            "quantity",
            "Counted quantity",
            True,
            "Units on hand.",
            ("quantity", "qty", "on_hand", "stock", "count"),
        ),
        Field(
            "system_quantity",
            "System quantity",
            False,
            "Units the system expects; used to find mismatches.",
            ("system_quantity", "expected", "book_quantity"),
        ),
        Field(
            "unit_cost",
            "Unit cost",
            False,
            "Cost per unit. If missing, the user enters one.",
            ("unit_cost", "cost", "price"),
        ),
        Field("category", "Category", False, "Item category.", ("category", "type")),
        Field("location", "Location", False, "Warehouse or site.", ("location", "site", "bin")),
        Field(
            "reorder_level",
            "Reorder level",
            False,
            "Minimum stock before reordering.",
            ("reorder_level", "reorder_point", "min_stock"),
        ),
        Field(
            "last_counted",
            "Last counted",
            False,
            "Date of the last physical count.",
            ("last_counted", "count_date", "last_count"),
        ),
    ),
)

PROFILES: dict[str, Profile] = {p.key: p for p in (PEOPLE, TRANSACTIONS, INVENTORY)}


def get_profile(key: str) -> Profile:
    """Look up a profile by key. Raises KeyError for an unknown profile."""
    return PROFILES[key]
