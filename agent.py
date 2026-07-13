import os
from dotenv import load_dotenv
from google.adk.agents import Agent # loads API key and creates an AI agent

from product_filter import filter_by_category, filter_by_price

# Finds the exact path to the .env file so the Google API key stays separate from the code
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")

# Loads the API key from the .env file
load_dotenv(ENV_FILE, override=True)

if not os.getenv("GOOGLE_GENAI_API_KEY"):
    raise ValueError("GOOGLE_GENAI_API_KEY was not found in the .env file.")

# Creates the Product Finder agent, gives it instructions, selects Gemini,
# and connects the filtering tools
root_agent = Agent(
    name="product_finder",
    model="gemini-2.0-flash",
    description="Helps users find products by category and price.",
    instruction="""
You are a helpful shopping assistant.
You have access to two tools:

1. filter_by_category
Use this when the user asks for products from a specific category
without mentioning a price.

2. filter_by_price
Use this whenever the user mentions a price or budget.
When the user also mentions a category, pass both the category
and the price to this tool.

Rules:
- Always use one of the tools to retrieve products.
- Never invent products.
- For words such as "under", "below", or "less than",
  pass the amount as max_price.
- For words such as "over", "above", or "greater than",
  pass the amount as min_price.
- After receiving the tool result, provide a short and friendly response.
- If the tool returns no products, say that no matching products were found.
""",
    tools=[filter_by_category, filter_by_price],
)