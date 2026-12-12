CREATE DATABASE books_lab_08 CHARACTER SET utf8mb4;
USE books_lab_08;
CREATE TABLE books (
  id INT PRIMARY KEY,
  title VARCHAR(120) NOT NULL,
  stock INT NOT NULL CHECK (stock >= 0)
);
INSERT INTO books VALUES (1, 'Web & 数据', 2), (2, 'Go 入门', 0);
CREATE USER 'books_lab_reader'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT ON books_lab_08.books TO 'books_lab_reader'@'localhost';
SELECT id, title, stock FROM books ORDER BY id;
