import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")


with open(PRODUCTS_FILE, "r", encoding="utf-8") as file:
    ALL_PRODUCTS = json.load(file)


def filter_by_category(category: str) -> dict:
    """Find all products belonging to the requested category."""

    category = category.lower().strip()
    matching = []

    for product in ALL_PRODUCTS:
        if product["category"].lower() == category:
            matching.append(product)

    return {"products": matching}


def filter_by_price(
    max_price: float = None,
    min_price: float = None,
    exact_price: float = None,
    category: str = None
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