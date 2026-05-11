CREATE DATABASE IF NOT EXISTS b2b_invoice_system;
USE b2b_invoice_system;

CREATE TABLE sellers (
    seller_id INT AUTO_INCREMENT PRIMARY KEY,
    legal_name VARCHAR(255) NOT NULL,
    gstin VARCHAR(20) NOT NULL,
    address TEXT NOT NULL,
    state_code VARCHAR(5) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE buyers (
    buyer_id INT AUTO_INCREMENT PRIMARY KEY,
    legal_name VARCHAR(255) NOT NULL,
    gstin VARCHAR(20) NOT NULL,
    address TEXT NOT NULL,
    state_code VARCHAR(5) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE invoices (
    invoice_id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    invoice_date DATE NOT NULL,
    seller_id INT NOT NULL,
    buyer_id INT NOT NULL,
    taxable_value DECIMAL(12,2) NOT NULL,
    cgst_value DECIMAL(12,2) DEFAULT 0.00,
    sgst_value DECIMAL(12,2) DEFAULT 0.00,
    igst_value DECIMAL(12,2) DEFAULT 0.00,
    total_tax_value DECIMAL(12,2) NOT NULL,
    grand_total DECIMAL(12,2) NOT NULL,
    irn_hash VARCHAR(128) NOT NULL,
    qr_payload TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id),
    FOREIGN KEY (buyer_id) REFERENCES buyers(buyer_id)
);

CREATE TABLE invoice_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_id INT NOT NULL,
    item_name VARCHAR(255) NOT NULL,
    hsn_code VARCHAR(20),
    quantity DECIMAL(10,2) NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    tax_rate DECIMAL(5,2) NOT NULL,
    taxable_value DECIMAL(12,2) NOT NULL,
    tax_value DECIMAL(12,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id)
);
