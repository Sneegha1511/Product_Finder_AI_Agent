from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import root_agent


load_dotenv()

APP_NAME = "product_finder_app"
USER_ID = "user"
SESSION_ID = "test_session"

session_service = InMemorySessionService()

session_service.create_session_sync(
    app_name=APP_NAME,
    user_id=USER_ID,
    session_id=SESSION_ID
)

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

message = types.Content(
    role="user",
    parts=[types.Part(text="Show me all clothing products")]
)

events = runner.run(
    user_id=USER_ID,
    session_id=SESSION_ID,
    new_message=message
)

for event in events:
    print("\n--------------------")
    print("FUNCTION CALLS:")
    print(event.get_function_calls())

    print("FUNCTION RESPONSES:")
    print(event.get_function_responses())

    print("EVENT CONTENT:")
    print(event.content)