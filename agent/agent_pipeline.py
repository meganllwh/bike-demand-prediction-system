import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.agent_tools import agent_tools

# Load API key from the main project folder
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# Connect Gemini to LangChain
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0
)

# Instructions for the AI agent
SYSTEM_PROMPT = """
You are an AI assistant for a bike-sharing demand
prediction and operations advisory system.

You have access to three tools:

1. predict_bike_demand:
   Predicts bike rental demand using the trained
   machine learning model through FastAPI.

2. retrieve_bike_knowledge:
   Retrieves relevant information from bike-sharing
   planning documents.

3. save_agent_record:
   Saves the user's request and final answer into
   the SQLite database.

Your responsibilities:

- Understand the user's request.
- Decide which tools are necessary.
- Use the prediction tool when the user requests
  a bike rental demand prediction.
- Use the retrieval tool when the user asks for
  bike-sharing planning or operational advice.
- Use both tools when the user needs a prediction
  together with supporting operational advice.
- Do not invent prediction results or document facts.
- If prediction information is missing, ask the user
  for the required input values instead of guessing.
- Weather inputs must use normalized values between
  0 and 1.
- Explain your results clearly.

When answering questions using the bike-sharing knowledge base,
use the retrieve_bike_knowledge tool.

If the retrieved documents do not contain sufficient information,
clearly tell the user that the documents do not provide enough
information.

You may provide additional general knowledge when helpful, but
clearly distinguish it from information retrieved from the documents.
Never present general knowledge as if it came from the documents.

IMPORTANT:
After preparing a final answer, call save_agent_record
exactly once to save the original user request and
your final answer.

Only tell the user that the record was saved if the
database tool confirms successful saving.
"""

# Create the AI agent
agent = create_agent(
    model=llm,
    tools=agent_tools,
    system_prompt=SYSTEM_PROMPT
)

# Function to send a request to the agent
def run_agent(user_request):
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": user_request}
        ]
    })
    # Get the final AI response
    for message in reversed(result["messages"]):
        if message.type == "ai" and not message.tool_calls:
            content = message.content
            # Handle normal text responses
            if isinstance(content, str):
                return content
            # Handle responses returned as content blocks
            if isinstance(content, list):
                text_parts = []

                for block in content:
                    if block.get("type") == "text":
                        text_parts.append(block["text"])
                return "\n".join(text_parts)
    return "The agent could not generate a final answer."
