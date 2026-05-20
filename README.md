# DeepResearch with MultiAgents

DeepResearch with MultiAgents is a Python research assistant that combines web search, web scraping, report writing, and critique into a simple multi-agent workflow.

The project uses LangChain agents with Mistral for reasoning, Tavily for web search, BeautifulSoup for page extraction, and Streamlit for an optional browser UI.

## Features

- Searches the web for recent and relevant information about a topic.
- Extracts URLs from search results and passes them to a reader agent.
- Scrapes the selected source URL for deeper content.
- Writes a structured research report from the gathered information.
- Critiques the generated report for quality, strengths, weaknesses, and improvements.
- Supports both command-line execution and a Streamlit UI.

## Architecture

```mermaid
flowchart TD
    A[User enters research topic] --> B[Search Agent]
    B --> C[web_search tool]
    C --> D[Tavily Search API]
    D --> E[Formatted search results]
    E --> F[Extract URLs]
    F --> G[Reader Agent]
    G --> H[web_scrape tool]
    H --> I[Selected web page]
    I --> J[Scraped content]
    E --> K[Writer Chain]
    J --> K
    K --> L[Research report]
    L --> M[Critic Chain]
    M --> N[Score, strengths, weaknesses, suggestions]
    N --> O[Final pipeline output]
```

## How It Works

The pipeline runs in four main stages:

1. **Search**

   `build_search_agent()` creates a LangChain agent that can call the `web_search` tool. The tool uses Tavily to fetch search results and formats each result with a title, URL, and content snippet.

2. **Read**

   The pipeline extracts URLs from the search results and passes them explicitly to the reader agent. The reader agent chooses the most relevant URL and calls the `web_scrape` tool to scrape clean text from that page.

3. **Write**

   The writer chain receives the search results and scraped content, then generates a structured research report with an introduction, key findings, conclusion, and sources.

4. **Critique**

   The critic chain evaluates the report and returns a score, strengths, weaknesses, and suggestions for improvement.

## Project Structure

```text
.
├── agents.py          # Agent and chain definitions
├── app.py             # Streamlit UI
├── helpers.py         # Shared helper functions for agent output and URL extraction
├── pipeline.py        # Command-line research pipeline
├── tools.py           # Web search and web scraping tools
├── requirements.txt   # Python dependencies
├── .env.example       # Example environment variables
└── .gitignore         # Ignored local files and generated artifacts
```

## Requirements

- Python 3.10 or newer
- Mistral API key
- Tavily API key

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your API keys:

```bash
MISTRAL_API_KEY=YOUR_MISTRAL_API_KEY_HERE
TAVILY_API_KEY=YOUR_TAVILY_API_KEY_HERE
```

## Run from the Command Line

Run the pipeline directly:

```bash
python pipeline.py
```

When prompted, enter a research topic:

```text
Enter the research topic: How does increased silver import duty in India affect the silver market?
```

The pipeline prints:

- Search results
- Extracted URLs
- Scraped content
- Final research report
- Critique of the report

## Run with Streamlit

Start the Streamlit app:

```bash
streamlit run app.py
```

If you are using the project virtual environment directly:

```bash
.venv/bin/python -m streamlit run app.py
```

Then open the local URL shown by Streamlit, usually:

```text
http://localhost:8501
```

The UI lets you enter a research topic, run the full pipeline, and view the report, critique, extracted URLs, search results, and scraped content in separate tabs.

## Environment Variables

| Variable | Purpose |
| --- | --- |
| `MISTRAL_API_KEY` | Authenticates requests to the Mistral chat model. |
| `TAVILY_API_KEY` | Authenticates requests to the Tavily search API. |

## Core Files

### `tools.py`

Defines the tools used by the agents:

- `web_search(query: str)`: searches the web using Tavily and returns formatted search results.
- `web_scrape(url: str)`: fetches a web page and returns clean text content.

### `agents.py`

Defines:

- Search agent
- Reader agent
- Writer chain
- Critic chain

The agents use `ChatMistralAI` with the `mistral-small-2506` model.

### `pipeline.py`

Runs the complete command-line workflow:

1. Search for information.
2. Extract URLs from search output.
3. Ask the reader agent to scrape one relevant URL.
4. Generate a report.
5. Critique the report.

### `app.py`

Provides a Streamlit interface for the same workflow.

### `helpers.py`

Contains shared utilities for:

- Getting the latest agent message.
- Getting raw tool output from an agent result.
- Extracting URLs from formatted search results.
- Formatting URLs for the reader agent prompt.

## Notes

- Web scraping can fail for sites that block automated requests, require JavaScript, or reject the request headers.
- The reader agent receives candidate URLs explicitly, but the final URL choice is still made by the model.

## Troubleshooting

If Streamlit is installed but the command is not found, make sure you are using the same Python environment where dependencies were installed:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

If imports fail, reinstall dependencies:

```bash
pip install -r requirements.txt
```

If search fails, confirm `TAVILY_API_KEY` is present in `.env`.

If model calls fail, confirm `MISTRAL_API_KEY` is present in `.env`.
