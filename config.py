
# Website request settings
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; EducationalResearchBot/1.0)"
}

# Maximum time to wait for a website response (seconds)
REQUEST_TIMEOUT = 15

# Maximum number of URLs to discover from one starting page
MAX_URLS_PER_STARTING_PAGE = 10

# Maximum amount of webpage text to extract
MAX_CONTENT_LENGTH = 12000

# Website URLs where our project will start searching
STARTING_URLS = [
    "https://quotes.toscrape.com/"
]

# Names of the output files
OUTPUT_CSV = "research_dataset.csv"
OUTPUT_JSON = "research_dataset.json"
