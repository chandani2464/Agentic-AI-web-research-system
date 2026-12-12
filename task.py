
from crewai import Task

from agents import (
    url_agent,
    extractor,
    summarizer,
    organizer
)


# TASK 1: Discover website URLs
discover_task = Task(
    description="""
    Starting URLs:
    {starting_urls}

    For every starting URL, use the discover_urls tool.

    Requirements:
    1. Discover links on the same domain.
    2. Remove duplicate URLs.
    3. Include the starting URLs themselves.
    4. Do not invent URLs.
    5. Return a JSON array of URL strings only.
    """,
    expected_output="A valid JSON array of unique URLs.",
    agent=url_agent
)


# TASK 2: Extract webpage content
extract_task = Task(
    description="""
    Use the URL list from the previous task.

    For each URL:
    1. Call the extract_content tool.
    2. Collect the URL, title and webpage content.
    3. Skip failed pages and non-HTML pages.
    4. Do not invent webpage content.

    Return successfully extracted records as JSON.
    """,
    expected_output="JSON containing extracted webpage records.",
    agent=extractor,
    context=[discover_task]
)


# TASK 3: Summarize webpage content
summary_task = Task(
    description="""
    Summarize the extracted webpage records.

    For each page:
    1. Preserve the original URL and title.
    2. Write a factual summary in 3-5 sentences.
    3. Identify 3-7 key topics.
    4. Use only information from the webpage content.
    5. Do not invent facts.

    Return a JSON array. Each object must contain:
    url, title, summary, key_topics.
    """,
    expected_output="A JSON array of summarized webpages.",
    agent=summarizer,
    context=[extract_task]
)


# TASK 4: Organize the final research dataset
organize_task = Task(
    description="""
    Organize the summaries into a final research dataset.

    Return a valid JSON array only.

    Every object must contain:
    - url
    - title
    - summary
    - key_topics

    Remove duplicate records.
    Do not add explanations or Markdown formatting.
    """,
    expected_output="A valid JSON array of structured research records.",
    agent=organizer,
    context=[summary_task]
)
