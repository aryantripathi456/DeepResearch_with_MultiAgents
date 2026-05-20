import streamlit as st

from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain
from helpers import (
    extract_urls,
    format_url_list,
    get_last_message_content,
    get_last_tool_content,
)


def run_pipeline_with_status(topic: str) -> dict:
    state = {}

    progress = st.progress(0)
    status = st.status("Starting research pipeline...", expanded=True)

    with status:
        st.write("Step 1: Gathering search results")
        search_agent = build_search_agent()
        search_results = search_agent.invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Find recent, detailed and reliable information on {topic}",
                    )
                ]
            }
        )
        state["search_results"] = (
            get_last_tool_content(search_results)
            or get_last_message_content(search_results)
        )
        state["urls"] = extract_urls(state["search_results"])
        progress.progress(25)

        st.write("Step 2: Reading the most relevant source")
        reader_agent = build_reader_agent()
        reader_results = reader_agent.invoke(
            {
                "messages": [
                    (
                        "user",
                        "Based on the following search results about "
                        f"{topic}, pick the most relevant URL from Candidate "
                        "URLs and call the web_scrape tool with that exact "
                        "URL.\n\nCandidate URLs:\n"
                        f"{format_url_list(state['urls'])}\n\n"
                        f"Search Results:\n{state['search_results']}",
                    )
                ]
            }
        )
        state["scraped_content"] = (
            get_last_tool_content(reader_results)
            or get_last_message_content(reader_results)
        )
        progress.progress(50)

        st.write("Step 3: Writing the research report")
        state["report"] = writer_chain.invoke(
            {
                "input": topic,
                "research": (
                    f"Search Results: {state['search_results']}\n"
                    f"Scraped Content: {state['scraped_content']}"
                ),
            }
        )
        progress.progress(75)

        st.write("Step 4: Critiquing the report")
        state["critique"] = critic_chain.invoke({"report": state["report"]})
        progress.progress(100)

    status.update(label="Research pipeline completed", state="complete", expanded=False)
    return state


st.set_page_config(
    page_title="Deep Research Agent",
    layout="wide",
)

st.title("Deep Research Agent")

with st.sidebar:
    st.header("Research Topic")
    topic = st.text_area(
        "Enter a topic",
        placeholder="Example: How does increased silver import duty in India affect the silver market?",
        height=140,
    )
    run_button = st.button("Run Research", type="primary", use_container_width=True)

if run_button:
    if not topic.strip():
        st.warning("Enter a research topic before running the pipeline.")
    else:
        try:
            st.session_state["research_state"] = run_pipeline_with_status(topic.strip())
            st.session_state["research_topic"] = topic.strip()
        except Exception as exc:
            st.error(f"Pipeline failed: {exc}")

research_state = st.session_state.get("research_state")
research_topic = st.session_state.get("research_topic")

if research_state:
    st.subheader(research_topic)

    report_tab, critique_tab, urls_tab, search_tab, reading_tab = st.tabs(
        ["Report", "Critique", "URLs", "Search Results", "Scraped Content"]
    )

    with report_tab:
        st.markdown(research_state.get("report", ""))

    with critique_tab:
        st.markdown(research_state.get("critique", ""))

    with urls_tab:
        urls = research_state.get("urls", [])
        if urls:
            for url in urls:
                st.markdown(f"- {url}")
        else:
            st.info("No URLs were found in the search results.")

    with search_tab:
        st.text_area(
            "Search agent output",
            research_state.get("search_results", ""),
            height=420,
        )

    with reading_tab:
        st.text_area(
            "Reader agent output",
            research_state.get("scraped_content", ""),
            height=420,
        )
else:
    st.info("Enter a topic in the sidebar and run the pipeline.")
