-- Replace the eight kit products with the five plans. Old rows that have files or orders are kept, but taken off sale.
UPDATE products SET on_sale=0 WHERE id LIKE 'HRS-%';
DELETE FROM products WHERE id LIKE 'HRS-%' AND id NOT IN (SELECT product_id FROM files) AND id NOT IN (SELECT product_id FROM orders);
INSERT INTO products(id,title) VALUES('HRP-001','HR Smart');
INSERT INTO products(id,title) VALUES('HRP-002','HR Plus');
INSERT INTO products(id,title) VALUES('HRP-003','HR Growth');
INSERT INTO products(id,title) VALUES('HRP-004','HR Professional');
INSERT INTO products(id,title) VALUES('HRP-005','HR Premium');
