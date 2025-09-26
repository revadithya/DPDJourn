DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS order_items;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    sku TEXT
);

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT,
    rating INTEGER,
    title TEXT,
    content TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT,
    address_line TEXT,
    city TEXT,
    state TEXT,
    postal_code TEXT,
    country TEXT,
    total REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(product_id) REFERENCES products(id)
);

INSERT INTO products (name, description, price, sku) VALUES
  ('DPD Classic Journal', 'A5 hardcover journal with 200 lined pages. Elegant cloth cover.', 399, 'DPD-A5-CL'),
  ('DPD Field Notebook', 'Pocket-sized notebook with durable binding for notes on the go.', 299, 'DPD-FN-01'),
  ('DPD Premium Planner', 'Yearly planner with monthly and weekly spreads, stickers included.', 599, 'DPD-PL-01'),
  ('DPD Sketchbook', 'Blank pages, heavyweight paper suitable for ink and light watercolor.', 199, 'DPD-SK-01'),
  ('DPD Leather Cover', 'Removable leather cover to protect your journals.', 300, 'DPD-LC-01'),
  ('DPD Pen Set', 'Set of 3 archival-quality pens for writing and sketching.', 450, 'DPD-PEN-03');

INSERT INTO reviews (author, rating, title, content) VALUES
('A. Carter', 5, 'Beautiful journal', 'The paper and binding feel premium — perfect for daily notes.'),
('M. Singh', 5, 'Love the planner', 'Helps me organize my whole year. Stickers are a nice touch.'),
('L. Gomez', 4, 'Great value', 'Good paper quality though I wish there were more page numbers.'),
('R. Patel', 5, 'Perfect gift', 'Bought one for a friend and they adore it.'),
('E. Johnson', 5, 'Durable', 'Survived being thrown in my bag for months. Still looks new.'),
('S. Lee', 4, 'Sketch-friendly', 'Used with ink pens and light watercolor — worked well.'),
('H. Kim', 5, 'Excellent customer service', 'Quick responses and helpful packing.'),
('T. Nguyen', 4, 'Nice texture', 'Cover texture feels luxurious.'),
('O. Brown', 5, 'Staple product', 'I keep buying these for work notes.'),
('P. Rossi', 5, 'Highly recommended', 'Well-made and lovely design.'),
('Y. Chen', 4, 'Good paper weight', 'Not too thin; good for fountain pens.'),
('K. Müller', 5, 'Fantastic quality', 'Classic look, great feel.'),
('N. Kaur', 5, 'My daily journal', 'Fits my needs exactly.'),
('J. O''Reilly', 4, 'Solid choice', 'Only nitpick: add a pen loop.'),
('B. Silva', 5, 'Stylish', 'Looks great on my desk.'),
('C. Wang', 4, 'Almost perfect', 'Would love a dotted version.'),
('D. Lopez', 5, 'Great paper', 'No bleed-through with my pens.'),
('F. Ahmed', 5, 'Very usable', 'Nice heft and binding.'),
('G. Park', 5, 'Impressed', 'Exceeded my expectations.'),
('I. Thompson', 5, 'Will buy again', 'High-quality, fair price.');
