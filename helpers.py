import re


URL_PATTERN = re.compile(r"^URL:\s*(https?://\S+)", re.MULTILINE)


def get_last_message_content(agent_result: dict) -> str:
    """Return the last message content from a LangChain agent result."""
    messages = agent_result.get("messages", [])
    if not messages:
        return ""
    return messages[-1].content


def get_last_tool_content(agent_result: dict) -> str:
    """Return the most recent tool output from a LangChain agent result."""
    messages = agent_result.get("messages", [])
    tool_messages = [
        message
        for message in messages
        if getattr(message, "type", None) == "tool"
    ]
    if not tool_messages:
        return ""
    return tool_messages[-1].content


def extract_urls(search_results: str) -> list[str]:
    """Extract URLs from the formatted search result text."""
    return URL_PATTERN.findall(search_results)


def format_url_list(urls: list[str]) -> str:
    """Format URLs as a numbered list for the reader agent prompt."""
    return "\n".join(f"{index}. {url}" for index, url in enumerate(urls, start=1))
