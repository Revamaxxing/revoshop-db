TRUNCATE order_items, orders, products, categories, users RESTART IDENTITY CASCADE;

INSERT INTO users (username, email, password_hash, created_at) VALUES
('rani_dewi',    'rani.dewi@example.com',    '$2b$12$KIXx3Qp1ZyV8mN0aTb5uOeR7sD2fHjLwC9gYvE4tUiAoPzXqWnBcS', NOW()),
('budi_santoso', 'budi.santoso@example.com', '$2b$12$Rt7LmP2vQwXz9aNc4Hj1EuY6bKdG3sFoT8iVrZ0pAeCxWnMqLhJkU', NOW()),
('siti_aminah',  'siti.aminah@example.com',  '$2b$12$Zq4WnB8cYxT1uLm6RjD3PeV9aHsK2oGfN7iEtC5vAyXwMrLpJhQbS', NOW()),
('agus_p',       'agus.p@example.com',       '$2b$12$Hn6VdC3xTqR9yLb2PjW8EuK1aMsG4oFzN7iAtY5vBeXwQrLpJmDcU', NOW());

INSERT INTO categories (category_name, description) VALUES
('Electronics',   'Phones, audio gear and accessories'),
('Books',         'Fiction, non-fiction and technical books'),
('Sports',        'Fitness and outdoor equipment'),
('Home & Living', 'Kitchen, decor and furniture');

INSERT INTO products (category_id, product_name, description, price, stock_quantity, created_at) VALUES
(1, 'Wireless Earbuds',       'Bluetooth 5.3, 24h battery',      459000, 120, NOW()),
(1, 'Mechanical Keyboard',    'Hot-swappable, tactile switches', 790000,  60, NOW()),
(1, 'USB-C Charger 65W',      'GaN fast charger',                295000, 200, NOW()),
(2, 'SQL for Beginners',      'Hands-on introduction to SQL',    249000,  80, NOW()),
(3, 'Yoga Mat',               '6mm, non-slip',                   187500, 110, NOW()),
(4, 'Ceramic Coffee Mug Set', 'Set of 4, 350ml',                 225000, 140, NOW());

INSERT INTO orders (user_id, order_date, status, shipping_address) VALUES
(1, NOW(), 'delivered', 'Jl. Sudirman No. 10, Jakarta'),
(2, NOW(), 'paid',      'Jl. Braga No. 22, Bandung'),
(3, NOW(), 'pending',   'Jl. Malioboro No. 5, Yogyakarta'),
(1, NOW(), 'shipped',   'Jl. Sudirman No. 10, Jakarta');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 459000),
(1, 4, 2, 249000),
(1, 6, 1, 225000),
(2, 2, 1, 790000),
(2, 3, 2, 295000),
(3, 5, 1, 187500),
(3, 1, 1, 459000),
(4, 3, 1, 295000);