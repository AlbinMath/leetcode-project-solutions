CREATE TABLE IF NOT EXISTS sales (
    type TEXT COLLATE BINARY,
    customerId TEXT COLLATE BINARY,
    customerName TEXT COLLATE BINARY,
    customerStatus TEXT COLLATE BINARY,
    itemName TEXT COLLATE BINARY,
    itemQuantity INTEGER,
    totalPrice INTEGER,
    saleDate TEXT COLLATE BINARY,
    region TEXT COLLATE BINARY
);
