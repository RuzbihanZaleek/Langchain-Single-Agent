
import os
import certifi
import requests
import streamlit as st

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain.tools import tool
from langchain.agents import create_react_agent, AgentExecutor


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="LangChain AI Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 LangChain AI Agent")
st.caption("An AI agent powered by GPT, Tavily Search and WeatherStack")

# Load environment variables
os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")


# --------------------------------------------------
# 2. CHECK API KEYS
# --------------------------------------------------

if not OPENAI_API_KEY or not TAVILY_API_KEY or not WEATHERSTACK_API_KEY:
    st.error("Missing API keys. Please check your .env file.")
    st.stop()


# --------------------------------------------------
# 3. INITIALIZE TOOLS
# --------------------------------------------------

search_tool = TavilySearchResults(max_results=5)


@tool
def get_weather_data(city: str) -> str:
    """
    Fetch current weather information for a city.
    """

    url = "https://api.weatherstack.com/current"

    params = {
        "access_key": WEATHERSTACK_API_KEY,
        "query": city
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()

        if "current" not in data:
            return f"Could not fetch weather data for {city}: {data.get('error', {}).get('info', 'Unknown error')}"

        current = data["current"]

        return (
            f"City: {city}\n"
            f"Temperature: {current['temperature']}°C\n"
            f"Weather: {current['weather_descriptions'][0]}\n"
            f"Humidity: {current['humidity']}%"
        )

    except requests.RequestException as e:
        return f"Weather API request failed: {str(e)}"


tools = [search_tool, get_weather_data]


# --------------------------------------------------
# 4. INITIALIZE LLM AND AGENT
# --------------------------------------------------

@st.cache_resource
def create_agent():

    llm = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0,
        api_key=OPENAI_API_KEY
    )

    prompt = hub.pull("hwchase17/react")

    agent = create_react_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=5
    )

    return agent_executor


# --------------------------------------------------
# 5. CHAT INTERFACE
# --------------------------------------------------

# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.header("⚙️ Agent Information")

    st.write("**LLM:** GPT-4.1-mini")
    st.write("**Agent:** ReAct")
    st.write("**Tools:**")
    st.write("- Tavily Web Search")
    st.write("- WeatherStack")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User input
user_input = st.chat_input("Ask me anything...")


if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("🤔 Agent is thinking and using tools..."):

            try:
                agent_executor = create_agent()

                response = agent_executor.invoke({
                    "input": user_input
                })

                answer = response["output"]

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Something went wrong: {str(e)}")
