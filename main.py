
import json
import re
import pandas as pd

from crewai import Crew, Process

from config import (
    STARTING_URLS,
    OUTPUT_CSV,
    OUTPUT_JSON
)

from agents import (
    url_agent,
    extractor,
    summarizer,
    organizer
)

# IMPORTANT: Your filename is task.py (singular)
from task import (
    discover_task,
    extract_task,
    summary_task,
    organize_task
)


# STEP 1: Assemble all agents and tasks
crew = Crew(
    agents=[
        url_agent,
        extractor,
        summarizer,
        organizer
    ],
    tasks=[
        discover_task,
        extract_task,
        summary_task,
        organize_task
    ],
    process=Process.sequential,
    verbose=True
)


# STEP 2: Safely parse the final JSON output
def parse_json_array(result):

    output = (
        result.raw
        if hasattr(result, "raw")
        else str(result)
    )

    output = output.strip()

    # Remove Markdown code fences if present
    output = re.sub(
        r"^```(?:json)?\s*",
        "",
        output,
        flags=re.IGNORECASE
    )

    output = re.sub(r"\s*```$", "", output)

    try:
        data = json.loads(output)

    except json.JSONDecodeError:

        # Try to extract the JSON array from extra text
        start = output.find("[")
        end = output.rfind("]")

        if start == -1 or end == -1 or end < start:
            raise ValueError(
                "CrewAI did not return a valid JSON array. "
                "Please inspect the final task output."
            )

        data = json.loads(output[start:end + 1])

    if not isinstance(data, list):
        raise ValueError(
            "Expected a JSON array from the organizer agent."
        )

    # Validate the required fields
    required_fields = {
        "url",
        "title",
        "summary",
        "key_topics"
    }

    for index, record in enumerate(data):

        if not isinstance(record, dict):
            raise ValueError(
                f"Record {index} is not a JSON object."
            )

        missing = required_fields - record.keys()

        if missing:
            raise ValueError(
                f"Record {index} is missing fields: "
                f"{sorted(missing)}"
            )

        if not isinstance(record["key_topics"], list):
            raise ValueError(
                f"Record {index} has invalid key_topics."
            )

    return data


# STEP 3: Run the complete workflow
def main():

    print("\nStarting the Multi-Agent Web Scraper...\n")

    try:

        result = crew.kickoff(
            inputs={
                "starting_urls": STARTING_URLS
            }
        )

        print("\nCrewAI workflow finished.")

        # Parse and validate the final result
        records = parse_json_array(result)

        if not records:
            print("No research records were produced.")
            return

        # Save the final data as JSON
        with open(
            OUTPUT_JSON,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                records,
                file,
                indent=2,
                ensure_ascii=False
            )

        # Convert the records into a DataFrame
        df = pd.DataFrame(records)

        # Convert key_topics list into JSON text for CSV
        df["key_topics"] = df["key_topics"].apply(
            lambda topics: json.dumps(
                topics,
                ensure_ascii=False
            )
        )

        # Save the CSV file
        df.to_csv(
            OUTPUT_CSV,
            index=False,
            encoding="utf-8-sig"
        )

        print(
            f"\nSuccessfully processed {len(records)} pages."
        )

        print(f"JSON saved to: {OUTPUT_JSON}")
        print(f"CSV saved to: {OUTPUT_CSV}")

        print("\nDataset Preview:")
        print(df.head().to_string(index=False))

    except Exception as exc:

        print("\nAn error occurred while running the project:")
        print(exc)


# STEP 4: Start the program
if __name__ == "__main__":
    main()
