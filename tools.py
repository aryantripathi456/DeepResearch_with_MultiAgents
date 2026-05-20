from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
load_dotenv()
from rich import print

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str)-> str:
    """Search the web for the recent and reliable information on the query and returns titles, urls and snippets."""
    search_results = tavily.search(query=query,max_results=5)
    
    formatted_search_results = []
    for result in search_results['results']:
        formatted_search_results.append(f"Title: {result['title']}\nURL: {result['url']}\nContent: {result['content']}\n")

    return '\n'.join(formatted_search_results)


@tool
def web_scrape(url: str) -> str:
    """Scrape and return the clean text content from a given URL for deeper reading."""
    try:
        response = requests.get(url,timeout=8,headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        soup=BeautifulSoup(response.text,'html.parser')
        for tag in soup(['script','style','nav','footer']):
            tag.decompose()
        return soup.get_text(separator='\n',strip=True)[:3000]  # Return first 3000 characters to avoid overload
    except Exception as e:
        print(f"[red]Error scraping {url}: {e}[/red]")
        return "Unable to scrape content from the provided URL."


