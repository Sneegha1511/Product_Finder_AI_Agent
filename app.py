import streamlit as st
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
import re

from agent import root_agent  # Imports the Product Finder agent
from product_filter import filter_by_category, filter_by_price, ALL_PRODUCTS

# Sets the application, user, and session identifiers
APP_NAME = "product_finder_app"
USER_ID = "user"
SESSION_ID = "session1"

session_service = InMemorySessionService()

#  connects product finder agent to ADK runner so it can receive and process user requests
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
    auto_create_session=True
)

def local_search(question):
    q = question.lower()

    category = None
    # Checks whether the question contains a clothing-related word
    if any(w in q for w in ("clothing", "clothes", "wear", "shirt", "jacket", "hoodie", "shoes")):
        category = "clothing"

    # Checks whether the question contains an electronics-related word
    elif any(w in q for w in ("electronics", "electronic", "laptop", "phone", "gadget", "tech")):
        category = "electronics"

    # Checks whether the question contains a groceries-related word
    elif any(w in q for w in ("groceries", "grocery", "food", "fruit", "bread", "rice", "milk")):
        category = "groceries"

    # Checks whether the question contains an accessories-related word
    elif any(w in q for w in ("accessories", "accessory", "bag", "backpack")):
        category = "accessories"

    # find price numbers
    nums = re.findall(r"\$?\s*(\d+(?:\.\d+)?)", q)
    price = float(nums[0]) if nums else None

    # Starts all three price filters with no value
    max_price = min_price = exact_price = None

    # continues only when the user mentioned a price
    if price is not None:
        # treats as max price
        if any(w in q for w in ("under", "below", "less than", "cheaper than", "at most")):
            max_price = price
        # treats as min price
        elif any(w in q for w in ("over", "above", "greater than", "more than", "at least")):
            min_price = price
        # treats as exact price
        elif any(w in q for w in ("exactly", "exact", "equals", "equal to", "costs")):
            exact_price = price
        else:
            max_price = price

    # Filters by category and price when both are provided
    if category and price is not None:
        results = filter_by_price(max_price=max_price, min_price=min_price, exact_price=exact_price, category=category)
    elif category:
        results = filter_by_category(category)
    elif price is not None:
        results = filter_by_price(max_price=max_price, min_price=min_price, exact_price=exact_price)
    else:
        results = {"products": []} # Returns an empty product list if no category or price is found

    products = results.get("products", []) # Gets the matching product list from the results dictionary

    if products:
        reply = "Here are the products that match your search."
    else:
        reply = "Sorry, no matching products were found."

    return reply, products


def ask_agent(question):
    message = types.Content(     #converts the user’s question into the message format required by Gemini
        role="user",
        parts=[types.Part(text=question)]
    )

    reply = ""
    products = []

    try:
        events = runner.run(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=message
        )

        # checks all the events, finds the response returned by the product-search function,
        # extracts the products, and stores them in the products variable
        for event in events:
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.function_response:
                        tool_result = part.function_response.response
                        if isinstance(tool_result, dict):
                            tool_result = tool_result.get("products", [])
                        if isinstance(tool_result, list):
                            products = tool_result

            # checks for the AI agent’s final response, extracts the text from it, and stores it in the reply variable.
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            reply += part.text

    except Exception:
        return local_search(question)

    if products and not reply:
        reply = "Here are the products that match your search."

    if not products and not reply:
        return local_search(question)

    return reply, products


def show_products(products):
    columns = st.columns(3)
    for index, product in enumerate(products):
        with columns[index % 3]:
            with st.container(border=True):
                st.image(product["image"], use_container_width=True)
                st.subheader(product["name"])
                st.write(product["description"])
                st.write(f"**Category:** {product['category'].title()}")
                st.write(f"**Price:** ${product['price']:.2f}")


st.set_page_config(
    page_title="Product Finder AI Agent",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Product Finder AI Agent")
st.write("Search for products using a category, price, or both.")
st.caption(
    "Examples: Show me clothing products | "
    "Show electronics under 200 | "
    "Find products that cost exactly 59"
)
 # creates chat history showing all previously searched products
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("products"):
            show_products(message["products"])

#creates an input box for the user to enter a new product search.
user_input = st.chat_input("What products are you looking for?")

# saves and displays users msg in chat history
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # Sends the user’s request to the AI agent and displays the response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching..."):
                reply, products = ask_agent(user_input)
            st.write(reply)
            if products:
                show_products(products)
        except Exception as error:
            reply = "Something went wrong. Please check your API key."
            products = []
            st.error(reply)
            st.write(error)

    # Saves the assistant’s reply and product results in the chat history
    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "products": products
    })