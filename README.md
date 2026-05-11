# B2B E-Invoice Generator with QR Code and IRN Integration

This project implements a B2B e-invoice generation workflow with invoice form handling, tax calculation, QR code payload generation, IRN-style hashing, invoice export, and a MySQL-ready database schema.

## Project Objective

The goal is to build a practical invoice automation system that can generate structured B2B invoices, calculate GST-style totals, create a QR-code-ready payload, and produce an IRN-style hash for tracking and validation.

## Features

- Seller and buyer information handling
- Invoice item entry and line-level calculation
- GST-style tax calculation
- Total invoice value computation
- QR code payload generation
- IRN-style hash generation using invoice metadata
- JSON invoice export
- MySQL schema for invoice storage
- Clean, modular Python implementation

## Tech Stack

- Python
- MySQL schema design
- JSON
- Hashing with SHA-256
- QR-code payload design
- Modular software engineering

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── src/
│   └── invoice_generator.py
├── database/
│   └── schema.sql
├── assets/
│   └── sample_invoice_payload.json
└── outputs/
    └── invoices/
```

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the invoice generator:

```bash
python src/invoice_generator.py
```

Generated invoices are saved in:

```text
outputs/invoices/
```

## Database

The MySQL schema is available in:

```text
database/schema.sql
```

It defines tables for sellers, buyers, invoices, invoice items, tax fields, QR payloads, and IRN-style identifiers.

## Key Learning

This project demonstrates how software engineering, structured data handling, tax computation, invoice automation, and database design can be combined into a practical business workflow.
