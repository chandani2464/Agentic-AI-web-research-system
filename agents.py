
from crewai import Agent, LLM

from tools import discover_urls, extract_content


# Connect to the local Llama 3.2 model using Ollama
llm = LLM(
    model="ollama/llama3.2",
    base_url="http://localhost:11434",
    temperature=0.1
)


# AGENT 1: URL Discovery Specialist
url_agent = Agent(
    role="URL Discovery Specialist",
    goal=(
        "Discover useful same-domain webpages from the "
        "starting URLs provided by the user."
    ),
    backstory=(
        "You identify useful research pages, avoid duplicate "
        "URLs, and prioritize relevant HTML pages."
    ),
    tools=[discover_urls],
    llm=llm,
    verbose=True
)


# AGENT 2: Web Content Extractor
extractor = Agent(
    role="Web Content Extractor",
    goal=(
        "Extract the title and webpage text from every "
        "discovered URL using the provided extraction tool."
    ),
    backstory=(
        "You collect source content accurately and report "
        "failed pages instead of inventing their contents."
    ),
    tools=[extract_content],
    llm=llm,
    verbose=True
)


# AGENT 3: Research Summarizer
summarizer = Agent(
    role="Research Summarizer",
    goal=(
        "Produce accurate, concise summaries grounded "
        "in the extracted webpage content."
    ),
    backstory=(
        "You are a careful research analyst. You preserve "
        "important facts and never invent missing details."
    ),
    llm=llm,
    verbose=True
)


# AGENT 4: Research Data Organizer
organizer = Agent(
    role="Research Data Organizer",
    goal=(
        "Convert the page summaries into consistent, "
        "machine-readable JSON records."
    ),
    backstory=(
        "You specialize in structured research datasets "
        "and valid JSON output."
    ),
    llm=llm,
    verbose=True
)
