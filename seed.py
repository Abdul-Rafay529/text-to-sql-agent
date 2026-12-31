"""Create a small synthetic sales database."""
import random
import sqlite3
from datetime import date, timedelta


def build(path="shop.db"):
    r = random.Random(7)
    db = sqlite3.connect(path)
    db.executescript("""
    DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS products;
    CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, city TEXT);
    CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INTEGER);
    CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
        product_id INTEGER REFERENCES products(id), quantity INTEGER, order_date TEXT);
    """)
    cities = ["Karachi", "Lahore", "Islamabad", "Sukkur", "Hyderabad"]
    db.executemany("INSERT INTO customers VALUES (?,?,?)",
                   [(i, f"Customer {i}", r.choice(cities)) for i in range(1, 101)])
    products = [("Laptop", "Electronics", 120000), ("Phone", "Electronics", 60000),
                ("Headphones", "Electronics", 5000), ("Desk", "Furniture", 18000),
                ("Chair", "Furniture", 9000), ("Notebook", "Stationery", 200),
                ("Pen Pack", "Stationery", 350), ("Printer", "Electronics", 30000)]
    db.executemany("INSERT INTO products VALUES (?,?,?,?)",
                   [(i, *p) for i, p in enumerate(products, 1)])
    db.executemany("INSERT INTO orders VALUES (?,?,?,?,?)",
                   [(i, r.randint(1, 100), r.randint(1, 8), r.randint(1, 5),
                     str(date(2025, 1, 1) + timedelta(days=r.randrange(365))))
                    for i in range(1, 1001)])
    db.commit()
    db.close()


if __name__ == "__main__":
    build()
    print("Created shop.db")
