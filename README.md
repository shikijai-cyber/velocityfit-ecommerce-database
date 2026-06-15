# VelocityFit E-Commerce Database

## Overview
VelocityFit is a synthetic relational database project for a fictional direct-to-consumer sportswear brand. The project designs a normalised SQLite schema, generates realistic e-commerce data, and supports analytical questions around products, customers, orders, warehouses, promotions, inventory, reviews, and returns.

## Features
- Third Normal Form relational schema using SQLite
- Foreign keys, uniqueness constraints, indexes, and domain checks
- Synthetic data generation with realistic UK customer and warehouse patterns
- Seasonal order behaviour and promotion windows
- ERD and design report included
- Ready-to-query SQLite database included

## Project structure
```text
src/schema.sql          Database schema
src/generate_data.py    Synthetic data generator
data/ecommerce.db       Generated SQLite database
docs/                   ERD and database design report
```

## Installation
This project uses Python standard-library modules only.

## Usage
Regenerate the database from the project root:
```bash
python src/generate_data.py
```

Open the generated database:
```bash
sqlite3 data/ecommerce.db
```

Example query:
```sql
SELECT category_name, ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM OrderItems
JOIN Products USING (product_id)
JOIN Categories USING (category_id)
GROUP BY category_name
ORDER BY revenue DESC;
```

## Technologies used
Python, SQLite, SQL, relational data modelling, synthetic data generation.

## Suggested portfolio improvement
Add a `queries/` folder with 5–10 business-analysis SQL queries and screenshots of outputs to make the project more recruiter-friendly.
