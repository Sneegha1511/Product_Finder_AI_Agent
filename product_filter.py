import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")

with open(PRODUCTS_FILE, "r") as f:
    ALL_PRODUCTS = json.load(f)


def filter_by_category(category: str) -> list:
    category = category.lower().strip()

    matching = []

    for product in ALL_PRODUCTS:
        if product["category"].lower() == category:
            matching.append(product)

    return matching


def filter_by_price(
    max_price: float = None,
    min_price: float = None,
    exact_price: float = None,
    category: str = None
) -> list:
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

    return results