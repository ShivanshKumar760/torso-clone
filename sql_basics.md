# SQL Basics — Complete Reference Guide

> A concise reference covering core SQL concepts from table creation to advanced joins.

---

## Table of Contents

1. [Creating Tables](#1-creating-tables)
2. [Inserting Data](#2-inserting-data)
3. [Updating Data](#3-updating-data)
4. [Filtering Data](#4-filtering-data)
5. [Deleting Data](#5-deleting-data)
6. [Using ILIKE](#6-using-ilike)
7. [GROUP BY Clause](#7-group-by-clause)
8. [ORDER BY Clause](#8-order-by-clause)
9. [LIMIT Results](#9-limit-results)
10. [Using COALESCE](#10-using-coalesce)
11. [Using CASE Statements](#11-using-case-statements)
12. [Sub Queries](#12-sub-queries)
13. [Common Table Expressions (CTEs)](#13-common-table-expressions-ctes)
14. [ROLLBACK and SQL Transactions](#14-rollback-and-sql-transactions)
15. [One-to-Many Joins](#15-one-to-many-joins)
16. [Many-to-Many Joins](#16-many-to-many-joins)

---

## 1. Creating Tables

**Syntax:**
```sql
CREATE TABLE table_name (
    column_name  DATA_TYPE  [CONSTRAINT],
    ...
);
```

**Example:**
```sql
CREATE TABLE users (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(150) UNIQUE NOT NULL,
    age        INT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Common Data Types:**

| Type | Description |
|------|-------------|
| `INT` / `SERIAL` | Integer (SERIAL auto-increments) |
| `VARCHAR(n)` | Variable-length string up to n chars |
| `TEXT` | Unlimited-length string |
| `BOOLEAN` | True / False |
| `DATE` / `TIMESTAMP` | Date or date + time |
| `NUMERIC(p,s)` | Exact decimal number |

**Constraints:**
- `PRIMARY KEY` — uniquely identifies each row
- `NOT NULL` — column cannot be empty
- `UNIQUE` — all values must be distinct
- `DEFAULT value` — fallback value if none provided
- `REFERENCES table(col)` — foreign key link

---

## 2. Inserting Data

**Syntax:**
```sql
INSERT INTO table_name (column1, column2, ...)
VALUES (value1, value2, ...);
```

**Example:**
```sql
-- Single row
INSERT INTO users (name, email, age)
VALUES ('Alice', 'alice@example.com', 28);

-- Multiple rows
INSERT INTO users (name, email, age)
VALUES
    ('Bob',   'bob@example.com',   34),
    ('Carol', 'carol@example.com', 22);
```

> **Tip:** Omit columns with `DEFAULT` values or that are auto-generated (like `SERIAL`).

---

## 3. Updating Data

**Syntax:**
```sql
UPDATE table_name
SET column1 = value1, column2 = value2, ...
WHERE condition;
```

**Example:**
```sql
-- Update a single column
UPDATE users
SET age = 29
WHERE name = 'Alice';

-- Update multiple columns
UPDATE users
SET name = 'Alice Smith', email = 'asmith@example.com'
WHERE id = 1;
```

> ⚠️ **Always use a `WHERE` clause** — without it, every row in the table gets updated.

---

## 4. Filtering Data

**Syntax:**
```sql
SELECT column1, column2, ...
FROM table_name
WHERE condition
  [AND | OR condition2];
```

**Example:**
```sql
-- Basic filter
SELECT * FROM users WHERE age > 25;

-- AND / OR
SELECT name, email FROM users
WHERE age >= 18 AND age <= 40;

-- IN list
SELECT * FROM users
WHERE name IN ('Alice', 'Bob', 'Carol');

-- BETWEEN range
SELECT * FROM users
WHERE age BETWEEN 20 AND 35;

-- NULL check
SELECT * FROM users WHERE phone IS NULL;
```

**Comparison Operators:**

| Operator | Meaning |
|----------|---------|
| `=` | Equal |
| `<>` or `!=` | Not equal |
| `>` / `<` | Greater / Less than |
| `>=` / `<=` | Greater or equal / Less or equal |
| `IS NULL` | Value is null |
| `BETWEEN a AND b` | Within inclusive range |
| `IN (...)` | Matches any value in list |

---

## 5. Deleting Data

**Syntax:**
```sql
DELETE FROM table_name
WHERE condition;
```

**Example:**
```sql
-- Delete a specific row
DELETE FROM users WHERE id = 3;

-- Delete rows matching a condition
DELETE FROM users WHERE age < 18;

-- Delete all rows (use with caution!)
DELETE FROM users;
```

> ⚠️ **Always include a `WHERE` clause** unless you intentionally want to clear the entire table. Wrap in a transaction so you can `ROLLBACK` if needed.

---

## 6. Using ILIKE

**Syntax:**
```sql
SELECT column1, ...
FROM table_name
WHERE column ILIKE 'pattern';
```

`ILIKE` is **case-insensitive** pattern matching (PostgreSQL). Use `LIKE` for case-sensitive.

**Wildcard Characters:**

| Wildcard | Meaning |
|----------|---------|
| `%` | Zero or more characters |
| `_` | Exactly one character |

**Example:**
```sql
-- Name starts with 'al' (any case)
SELECT * FROM users WHERE name ILIKE 'al%';

-- Email contains 'gmail'
SELECT * FROM users WHERE email ILIKE '%gmail%';

-- Exactly 4-character name ending in 'ob'
SELECT * FROM users WHERE name ILIKE '__ob';

-- LIKE (case-sensitive version)
SELECT * FROM users WHERE name LIKE 'Al%';
```

---

## 7. GROUP BY Clause

**Syntax:**
```sql
SELECT column, AGGREGATE_FUNCTION(column)
FROM table_name
[WHERE condition]
GROUP BY column
[HAVING aggregate_condition];
```

**Example:**
```sql
-- Count users per age
SELECT age, COUNT(*) AS total
FROM users
GROUP BY age;

-- Total sales per product
SELECT product_id, SUM(amount) AS total_sales
FROM orders
GROUP BY product_id;

-- Filter groups with HAVING (like WHERE but for aggregates)
SELECT age, COUNT(*) AS total
FROM users
GROUP BY age
HAVING COUNT(*) > 1;
```

**Aggregate Functions:**

| Function | Description |
|----------|-------------|
| `COUNT(*)` | Number of rows |
| `SUM(col)` | Sum of values |
| `AVG(col)` | Average value |
| `MIN(col)` | Smallest value |
| `MAX(col)` | Largest value |

> `WHERE` filters rows **before** grouping; `HAVING` filters **after** grouping.

---

## 8. ORDER BY Clause

**Syntax:**
```sql
SELECT column1, column2
FROM table_name
ORDER BY column1 [ASC | DESC], column2 [ASC | DESC];
```

**Example:**
```sql
-- Sort by age ascending (default)
SELECT * FROM users ORDER BY age ASC;

-- Sort by name descending
SELECT * FROM users ORDER BY name DESC;

-- Multi-column sort
SELECT * FROM users ORDER BY age DESC, name ASC;

-- Sort by column position (2nd column)
SELECT name, age FROM users ORDER BY 2 DESC;
```

> **Note:** `ASC` is the default and can be omitted. `NULL` values appear last in `ASC` order.

---

## 9. LIMIT Results

**Syntax:**
```sql
SELECT column1, ...
FROM table_name
[WHERE condition]
[ORDER BY column]
LIMIT count
[OFFSET skip_count];
```

**Example:**
```sql
-- First 5 rows
SELECT * FROM users LIMIT 5;

-- Page 1 (rows 1–10)
SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 0;

-- Page 2 (rows 11–20)
SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 10;

-- Page formula: OFFSET = (page_number - 1) * page_size
```

> Always pair `LIMIT` with `ORDER BY` for consistent, predictable pagination.

---

## 10. Using COALESCE

**Syntax:**
```sql
COALESCE(value1, value2, ..., fallback)
```

Returns the **first non-NULL** value in the list.

**Example:**
```sql
-- Show 'No phone' when phone is NULL
SELECT name, COALESCE(phone, 'No phone provided') AS phone
FROM users;

-- Cascade through multiple fallback columns
SELECT COALESCE(nickname, first_name, 'Unknown') AS display_name
FROM users;

-- Use in calculations to avoid NULL propagation
SELECT name, salary + COALESCE(bonus, 0) AS total_comp
FROM employees;
```

**Use Cases:**
- Default values for NULL columns
- Merging nullable columns (first available wins)
- Safe arithmetic (prevents NULL contaminating math)

---

## 11. Using CASE Statements

**Syntax:**
```sql
-- Searched CASE (most common)
CASE
    WHEN condition1 THEN result1
    WHEN condition2 THEN result2
    ...
    ELSE default_result
END

-- Simple CASE (equality checks)
CASE column
    WHEN value1 THEN result1
    WHEN value2 THEN result2
    ELSE default_result
END
```

**Example:**
```sql
-- Classify users by age group
SELECT name,
    CASE
        WHEN age < 18 THEN 'Minor'
        WHEN age BETWEEN 18 AND 64 THEN 'Adult'
        ELSE 'Senior'
    END AS age_group
FROM users;

-- Simple CASE on a status column
SELECT order_id,
    CASE status
        WHEN 'P' THEN 'Pending'
        WHEN 'S' THEN 'Shipped'
        WHEN 'D' THEN 'Delivered'
        ELSE 'Unknown'
    END AS status_label
FROM orders;

-- Conditional aggregation
SELECT
    COUNT(CASE WHEN age < 30 THEN 1 END) AS under_30,
    COUNT(CASE WHEN age >= 30 THEN 1 END) AS over_30
FROM users;
```

---

## 12. Sub Queries

A **subquery** is a query nested inside another query, enclosed in parentheses.

**Syntax:**
```sql
-- In WHERE clause
SELECT ... FROM table
WHERE column OPERATOR (SELECT ... FROM ...);

-- In FROM clause (inline view)
SELECT ... FROM (SELECT ... FROM ...) AS alias;

-- In SELECT clause (scalar subquery)
SELECT col, (SELECT COUNT(*) FROM ...) AS total FROM ...;
```

**Example:**
```sql
-- Users older than average age
SELECT name, age FROM users
WHERE age > (SELECT AVG(age) FROM users);

-- Subquery in FROM (inline view)
SELECT dept, avg_salary
FROM (
    SELECT department AS dept, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY department
) AS dept_stats
WHERE avg_salary > 50000;

-- EXISTS — check if related rows exist
SELECT name FROM users u
WHERE EXISTS (
    SELECT 1 FROM orders o WHERE o.user_id = u.id
);

-- NOT IN
SELECT name FROM users
WHERE id NOT IN (SELECT user_id FROM banned_users);
```

---

## 13. Common Table Expressions (CTEs)

**Syntax:**
```sql
WITH cte_name AS (
    SELECT ...
),
another_cte AS (
    SELECT ...
)
SELECT ...
FROM cte_name
JOIN another_cte ON ...;
```

**Example:**
```sql
-- Basic CTE
WITH high_earners AS (
    SELECT name, salary
    FROM employees
    WHERE salary > 80000
)
SELECT * FROM high_earners ORDER BY salary DESC;

-- Chained CTEs
WITH
  order_counts AS (
    SELECT user_id, COUNT(*) AS total FROM orders GROUP BY user_id
  ),
  loyal_users AS (
    SELECT user_id FROM order_counts WHERE total > 5
  )
SELECT u.name
FROM users u
JOIN loyal_users l ON u.id = l.user_id;

-- Recursive CTE (e.g., org chart / tree)
WITH RECURSIVE subordinates AS (
    SELECT id, name, manager_id FROM employees WHERE id = 1  -- anchor
    UNION ALL
    SELECT e.id, e.name, e.manager_id
    FROM employees e
    JOIN subordinates s ON e.manager_id = s.id             -- recursive step
)
SELECT * FROM subordinates;
```

**CTE vs Subquery:**

| | CTE | Subquery |
|--|-----|----------|
| Reusability | Defined once, used many times | Must repeat each time |
| Readability | High — named blocks | Lower for complex nesting |
| Recursion | Supported | Not supported |

---

## 14. ROLLBACK and SQL Transactions

**Syntax:**
```sql
BEGIN;               -- start transaction
  SQL statement 1;
  SQL statement 2;
COMMIT;              -- save permanently
-- or
ROLLBACK;            -- undo everything since BEGIN
```

**Example:**
```sql
-- Safe money transfer
BEGIN;

UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;

-- Check balances look correct, then:
COMMIT;

-- If something went wrong:
ROLLBACK;

-- Using SAVEPOINT for partial rollback
BEGIN;
  INSERT INTO logs (msg) VALUES ('step 1');
  SAVEPOINT after_log;

  DELETE FROM users WHERE id = 99;  -- risky!
  -- Oops, wrong id:
  ROLLBACK TO after_log;            -- undo just the DELETE

COMMIT;                             -- commits only the INSERT
```

**Transaction Commands:**

| Command | Description |
|---------|-------------|
| `BEGIN` | Start a transaction block |
| `COMMIT` | Persist all changes |
| `ROLLBACK` | Discard all changes since BEGIN |
| `SAVEPOINT name` | Create a named restore point |
| `ROLLBACK TO name` | Roll back to a savepoint |
| `RELEASE SAVEPOINT name` | Remove a savepoint |

> **ACID Properties:** Transactions are Atomic, Consistent, Isolated, and Durable.

---

## 15. One-to-Many Joins

**Syntax:**
```sql
SELECT t1.col, t2.col
FROM table1 t1
[INNER | LEFT | RIGHT | FULL OUTER] JOIN table2 t2
  ON t1.key = t2.foreign_key
[WHERE condition];
```

**Example:**
```sql
-- Schema
CREATE TABLE users  (id SERIAL PRIMARY KEY, name TEXT);
CREATE TABLE orders (id SERIAL PRIMARY KEY, user_id INT REFERENCES users(id), total NUMERIC);

-- INNER JOIN — only matched rows
SELECT u.name, o.id AS order_id, o.total
FROM users u
INNER JOIN orders o ON u.id = o.user_id;

-- LEFT JOIN — all users, NULLs where no orders
SELECT u.name, o.id AS order_id, o.total
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;

-- Find users with NO orders
SELECT u.name
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.id IS NULL;
```

**Join Types:**

| Join | Returns |
|------|---------|
| `INNER JOIN` | Only rows matching in both tables |
| `LEFT JOIN` | All from left + matched from right (NULLs if no match) |
| `RIGHT JOIN` | All from right + matched from left |
| `FULL OUTER JOIN` | All rows from both, NULLs where no match |
| `CROSS JOIN` | Every combination (cartesian product) |

---

## 16. Many-to-Many Joins

A **many-to-many** relationship uses a **junction table** to bridge two entities.

**Syntax:**
```sql
SELECT a.col, b.col
FROM table_a a
JOIN junction_table j ON a.id = j.a_id
JOIN table_b b        ON b.id = j.b_id
[WHERE condition];
```

**Example:**
```sql
-- Schema
CREATE TABLE students (id SERIAL PRIMARY KEY, name TEXT);
CREATE TABLE courses  (id SERIAL PRIMARY KEY, title TEXT);
CREATE TABLE enrollments (
    student_id INT REFERENCES students(id),
    course_id  INT REFERENCES courses(id),
    enrolled_at DATE DEFAULT NOW(),
    PRIMARY KEY (student_id, course_id)   -- composite PK prevents duplicates
);

-- All courses for a student
SELECT s.name, c.title, e.enrolled_at
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c     ON e.course_id = c.id
WHERE s.name = 'Alice';

-- All students in a course
SELECT c.title, s.name
FROM courses c
JOIN enrollments e ON c.id = e.course_id
JOIN students s    ON e.student_id = s.id
WHERE c.title = 'SQL Basics';

-- Count students per course
SELECT c.title, COUNT(e.student_id) AS enrolled
FROM courses c
LEFT JOIN enrollments e ON c.id = e.course_id
GROUP BY c.title
ORDER BY enrolled DESC;
```

---

## Quick Reference Cheat Sheet

```sql
-- CREATE TABLE
CREATE TABLE t (id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, val INT DEFAULT 0);

-- INSERT
INSERT INTO t (name, val) VALUES ('Alice', 10), ('Bob', 20);

-- SELECT + FILTER
SELECT * FROM t WHERE val > 5 AND name ILIKE 'a%' ORDER BY val DESC LIMIT 10;

-- UPDATE
UPDATE t SET val = val + 1 WHERE name = 'Alice';

-- DELETE
DELETE FROM t WHERE id = 3;

-- GROUP + HAVING
SELECT name, COUNT(*) AS cnt FROM t GROUP BY name HAVING COUNT(*) > 1;

-- JOIN (one-to-many)
SELECT a.name, b.amount FROM a INNER JOIN b ON a.id = b.a_id;

-- COALESCE
SELECT COALESCE(nickname, name, 'Unknown') AS display FROM t;

-- CASE
SELECT name, CASE WHEN val > 10 THEN 'High' ELSE 'Low' END AS level FROM t;

-- SUBQUERY
SELECT * FROM t WHERE val > (SELECT AVG(val) FROM t);

-- CTE
WITH top AS (SELECT * FROM t ORDER BY val DESC LIMIT 5)
SELECT * FROM top;

-- TRANSACTION
BEGIN;
  UPDATE t SET val = 99 WHERE id = 1;
COMMIT; -- or ROLLBACK;
```

---

*Happy querying! 🐘*
