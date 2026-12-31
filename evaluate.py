"""Score the agent: its result must match the reference query's result."""
from agent import build_graph, run_sql

CASES = [
    ('How many customers are there?',
     'SELECT COUNT(*) FROM customers'),
    ('How many orders were placed?',
     'SELECT COUNT(*) FROM orders'),
    ('How many customers are in Karachi?',
     "SELECT COUNT(*) FROM customers WHERE city='Karachi'"),
    ('What is the most expensive product?',
     'SELECT name FROM products ORDER BY price DESC LIMIT 1'),
    ('How many products are in each category?',
     'SELECT category, COUNT(*) FROM products GROUP BY category'),
    ('Total revenue',
     'SELECT SUM(o.quantity*p.price) FROM orders o JOIN products p ON p.id=o.product_id'),
    ('Total revenue by category',
     'SELECT p.category, SUM(o.quantity*p.price) FROM orders o JOIN products p ON p.id=o.product_id GROUP BY p.category'),
    ('Total revenue by city',
     'SELECT c.city, SUM(o.quantity*p.price) FROM orders o JOIN products p ON p.id=o.product_id JOIN customers c ON c.id=o.customer_id GROUP BY c.city'),
    ('Total quantity sold of laptops',
     "SELECT SUM(o.quantity) FROM orders o JOIN products p ON p.id=o.product_id WHERE p.name='Laptop'"),
    ('Number of orders per month in 2025',
     "SELECT strftime('%m',order_date), COUNT(*) FROM orders GROUP BY 1"),
    ('Which city has the most customers?',
     'SELECT city FROM customers GROUP BY city ORDER BY COUNT(*) DESC LIMIT 1'),
    ('Average order quantity',
     'SELECT AVG(quantity) FROM orders'),
    ('Top 5 customer names by revenue',
     'SELECT c.name FROM orders o JOIN products p ON p.id=o.product_id JOIN customers c ON c.id=o.customer_id GROUP BY c.id ORDER BY SUM(o.quantity*p.price) DESC LIMIT 5'),
    ('Which products cost less than 1000?',
     'SELECT name FROM products WHERE price<1000'),
    ('Revenue in December 2025',
     "SELECT SUM(o.quantity*p.price) FROM orders o JOIN products p ON p.id=o.product_id WHERE o.order_date LIKE '2025-12%'"),
]


def normalise(rows):
    return sorted(tuple(str(round(v, 2) if isinstance(v, float) else v) for v in r) for r in rows)


def main(db="shop.db"):
    graph = build_graph()
    passed = 0
    for question, sql in CASES:
        out = graph.invoke({"question": question, "db_path": db})
        ok = not out["error"] and normalise(out["rows"]) == normalise(run_sql(db, sql)[1])
        passed += ok
        print("PASS" if ok else "FAIL", question)
    print(f"{passed}/{len(CASES)} correct")


if __name__ == "__main__":
    main()
