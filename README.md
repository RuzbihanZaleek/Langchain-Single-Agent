
# LangChain ReAct Agent

A simple AI agent built with **LangChain** that can search the web and retrieve current weather information using external tools.


## Live Demo

Try the deployed application here:

**[LangChain ReAct Agent – Live Demo](https://langchain-single-agent-alxp.onrender.com/)**

## Prerequisites

- Anaconda or Miniconda
- Python 3.11
- Required API keys (see below)

## Setup

**1. Clone the repository**

```bash
git clone <repository-url>
cd <project-folder>
```

**2. Create and activate the Conda environment**

```bash
conda create -n langagent python=3.11 -y
conda activate langagent
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure API keys**

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
WEATHERSTACK_API_KEY=your_weatherstack_api_key
```

### Required API Keys

| Service | Purpose | Get API Key |
|---|---|---|
| OpenAI | Powers the language model | https://platform.openai.com/api-keys |
| Tavily | Web search tool | https://tavily.com/ |
| Weatherstack | Current weather information | https://weatherstack.com/ |

**5. Run the application**

```bash
streamlit run app.py
```

The application will open in your browser.

## Security

- Never commit your `.env` file or expose your API keys.
- Add `.env` to your `.gitignore`.
