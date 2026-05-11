"""
B2B E-Invoice Generator with QR Code and IRN Integration

This script generates a structured B2B invoice, calculates GST-style taxes,
creates a QR-code-ready payload, produces an IRN-style SHA-256 hash, and exports
the invoice as JSON.

The implementation is intentionally modular so that it can be extended into a
web app or connected to a MySQL database.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import List


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "outputs" / "invoices"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Party:
    legal_name: str
    gstin: str
    address: str
    state_code: str
    email: str
    phone: str


@dataclass
class InvoiceItem:
    item_name: str
    hsn_code: str
    quantity: float
    unit_price: float
    tax_rate: float

    @property
    def taxable_value(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    @property
    def tax_value(self) -> float:
        return round(self.taxable_value * self.tax_rate / 100, 2)

    @property
    def line_total(self) -> float:
        return round(self.taxable_value + self.tax_value, 2)


@dataclass
class Invoice:
    invoice_number: str
    invoice_date: str
    seller: Party
    buyer: Party
    items: List[InvoiceItem]

    def taxable_value(self) -> float:
        return round(sum(item.taxable_value for item in self.items), 2)

    def total_tax_value(self) -> float:
        return round(sum(item.tax_value for item in self.items), 2)

    def grand_total(self) -> float:
        return round(self.taxable_value() + self.total_tax_value(), 2)

    def is_interstate(self) -> bool:
        return self.seller.state_code != self.buyer.state_code

    def tax_breakdown(self) -> dict:
        total_tax = self.total_tax_value()

        if self.is_interstate():
            return {
                "cgst_value": 0.0,
                "sgst_value": 0.0,
                "igst_value": total_tax,
            }

        half_tax = round(total_tax / 2, 2)
        return {
            "cgst_value": half_tax,
            "sgst_value": half_tax,
            "igst_value": 0.0,
        }

    def generate_irn_hash(self) -> str:
        base_string = "|".join(
            [
                self.seller.gstin,
                self.buyer.gstin,
                self.invoice_number,
                self.invoice_date,
                f"{self.grand_total():.2f}",
            ]
        )
        return hashlib.sha256(base_string.encode("utf-8")).hexdigest()

    def qr_payload(self) -> dict:
        tax = self.tax_breakdown()

        return {
            "invoice_number": self.invoice_number,
            "invoice_date": self.invoice_date,
            "seller_gstin": self.seller.gstin,
            "buyer_gstin": self.buyer.gstin,
            "taxable_value": self.taxable_value(),
            "cgst_value": tax["cgst_value"],
            "sgst_value": tax["sgst_value"],
            "igst_value": tax["igst_value"],
            "total_tax_value": self.total_tax_value(),
            "grand_total": self.grand_total(),
            "irn_hash": self.generate_irn_hash(),
        }

    def to_dict(self) -> dict:
        tax = self.tax_breakdown()

        return {
            "invoice_number": self.invoice_number,
            "invoice_date": self.invoice_date,
            "seller": asdict(self.seller),
            "buyer": asdict(self.buyer),
            "items": [
                {
                    **asdict(item),
                    "taxable_value": item.taxable_value,
                    "tax_value": item.tax_value,
                    "line_total": item.line_total,
                }
                for item in self.items
            ],
            "summary": {
                "taxable_value": self.taxable_value(),
                "cgst_value": tax["cgst_value"],
                "sgst_value": tax["sgst_value"],
                "igst_value": tax["igst_value"],
                "total_tax_value": self.total_tax_value(),
                "grand_total": self.grand_total(),
            },
            "qr_payload": self.qr_payload(),
            "irn_hash": self.generate_irn_hash(),
        }


def save_invoice(invoice: Invoice) -> Path:
    output_path = OUTPUT_DIR / f"{invoice.invoice_number}.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(invoice.to_dict(), file, indent=2)

    return output_path


def print_invoice_summary(invoice: Invoice) -> None:
    data = invoice.to_dict()

    print("\nB2B E-Invoice Summary")
    print("-" * 60)
    print(f"Invoice Number: {data['invoice_number']}")
    print(f"Invoice Date:   {data['invoice_date']}")
    print(f"Seller:         {data['seller']['legal_name']} ({data['seller']['gstin']})")
    print(f"Buyer:          {data['buyer']['legal_name']} ({data['buyer']['gstin']})")
    print(f"Taxable Value:  {data['summary']['taxable_value']}")
    print(f"CGST:           {data['summary']['cgst_value']}")
    print(f"SGST:           {data['summary']['sgst_value']}")
    print(f"IGST:           {data['summary']['igst_value']}")
    print(f"Grand Total:    {data['summary']['grand_total']}")
    print(f"IRN Hash:       {data['irn_hash'][:32]}...")


def create_sample_invoice() -> Invoice:
    seller = Party(
        legal_name="ABC Manufacturing Private Limited",
        gstin="29ABCDE1234F1Z5",
        address="Industrial Area, Bengaluru, Karnataka",
        state_code="29",
        email="accounts@abcmfg.com",
        phone="+91-90000-00001",
    )

    buyer = Party(
        legal_name="XYZ Retail Solutions",
        gstin="29XYZAB9876C1Z2",
        address="Business Park, Bengaluru, Karnataka",
        state_code="29",
        email="finance@xyzretail.com",
        phone="+91-90000-00002",
    )

    items = [
        InvoiceItem(
            item_name="Industrial Sensor Module",
            hsn_code="9032",
            quantity=10,
            unit_price=850.00,
            tax_rate=18.0,
        ),
        InvoiceItem(
            item_name="Control Board Assembly",
            hsn_code="8537",
            quantity=5,
            unit_price=1300.00,
            tax_rate=18.0,
        ),
    ]

    return Invoice(
        invoice_number="INV-2026-001",
        invoice_date=str(date.today()),
        seller=seller,
        buyer=buyer,
        items=items,
    )


def main() -> None:
    invoice = create_sample_invoice()
    output_path = save_invoice(invoice)
    print_invoice_summary(invoice)
    print(f"\nInvoice saved to: {output_path}")


if __name__ == "__main__":
    main()
