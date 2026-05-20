from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
from helpers import (
    extract_urls,
    format_url_list,
    get_last_message_content,
    get_last_tool_content,
)
from rich import print

def run_research_pipeline(topic: str)-> dict:
    state={}

    print(f"[bold green]Starting research pipeline for topic: {topic}[/bold green]")
    print("\n"+"-"*50)
    print(f"[bold blue]Step 1: Gathering Information[/bold blue]")
    print(f"[yellow]Search Agent is gathering information on the topic...[/yellow]")

    search_agent = build_search_agent()     #Initialising the search agent
    search_results = search_agent.invoke({
        "messages":[("user",f"Find recent, detailed and reliable information on {topic}")]
    })   #Running the search agent to gather information on the topic
    state["search_results"]=get_last_tool_content(search_results) or get_last_message_content(search_results)
    state["urls"]=extract_urls(state["search_results"])
    print("\n search results :",state["search_results"])
    print("\n urls :",state["urls"])

    print("\n"+"-"*50)
    print(f"[bold blue]Step 2: Deep Reading and Extraction[/bold blue]")
    print(f"[yellow]Reader Agent is extracting detailed information from the search results...[/yellow]")
    reader_agent = build_reader_agent()     #Initialising the reader agent
    reader_results= reader_agent.invoke({
        "messages":[("user",f"""Based on the following search results about {topic}, pick the most relevant URL from Candidate URLs and call the web_scrape tool with that exact URL.

Candidate URLs:
{format_url_list(state['urls'])}

Search Results:
{state['search_results']}""")]
    })

    state["scraped_content"]=get_last_tool_content(reader_results) or get_last_message_content(reader_results)

    print("\n scraped content :",state["scraped_content"])
    print("\n"+"-"*50)
    print(f"[bold blue]Step 3: Writing the Research Report[/bold blue]")
    print(f"[yellow]Writer Chain is compiling the research report based on the gathered information...[/yellow]")
    state["report"] = writer_chain.invoke({
        "input": topic,
        "research": f"Search Results : {state['search_results']}\nScraped Content : {state['scraped_content']}"
    })

    print("\n research report :",state["report"])
    print("\n"+"-"*50)
    print(f"[bold blue]Step 4: Critically Analyzing the Research Report[/bold blue]")
    print(f"[yellow]Critic Chain is evaluating the quality of the research report and providing feedback...[/yellow]")
    state["critique"]=critic_chain.invoke({
        "report": state["report"]
    })
    print("\n critique :",state["critique"])
    return state

if __name__=="__main__":
    topic = input("Enter the research topic: ")
    run_research_pipeline(topic)
