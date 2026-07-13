import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")

# opens products.json in read mode, then loads all product data
with open(PRODUCTS_FILE, "r", encoding="utf-8") as file:
    ALL_PRODUCTS = json.load(file)

#Returns all products that match the category the user asked for inside a dictionary
def filter_by_category(category: str) -> dict:
    """Find all products belonging to the requested category."""

    category = category.lower().strip()
    matching = []

    for product in ALL_PRODUCTS:
        if product["category"].lower() == category:
            matching.append(product)

    return {"products": matching}

#filters the products using a maximum price, minimum price, exact price,
# and an optional category, then returns only the matching products
def filter_by_price(
    max_price: float = None,  # Highest allowed price
    min_price: float = None,   # Lowest allowed price
    exact_price: float = None, # Exact product price
    category: str = None      # Optional product category
) -> dict:
    """Find products using a maximum, minimum, or exact price and optional category."""

    results = ALL_PRODUCTS

    if category:
        category = category.lower().strip()
        filtered = []

        for product in results:
            if product["category"].lower() == category:
                filtered.append(product)

        results = filtered

    if max_price is not None:
        filtered = []

        for product in results:
            if product["price"] < max_price:
                filtered.append(product)

        results = filtered

    if min_price is not None:
        filtered = []

        for product in results:
            if product["price"] > min_price:
                filtered.append(product)

        results = filtered

    if exact_price is not None:
        filtered = []

        for product in results:
            if product["price"] == exact_price:
                filtered.append(product)

        results = filtered

    return {"products": results}