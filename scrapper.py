import requests
import json
import time
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urljoin

# Website details
BASE_URL = "https://quotes.toscrape.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
}

# Store extracted quotes
all_quotes = []


def scrape_quotes():

    url = BASE_URL

    print("\nStarting Web Scraping...")
    print("-" * 50)

    while url:

        try:
            print("Fetching:", url)

            response = requests.get(
                url,
                headers=HEADERS,
                timeout=10
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            quote_blocks = soup.select("div.quote")

            for block in quote_blocks:

                quote_element = block.select_one("span.text")
                author_element = block.select_one("small.author")

                # Check elements before extracting
                if quote_element and author_element:

                    quote_text = quote_element.get_text(strip=True)
                    author_name = author_element.get_text(strip=True)

                    tag_elements = block.select("a.tag")

                    tags = [
                        tag.get_text(strip=True)
                        for tag in tag_elements
                    ]

                    quote_data = {
                        "quote": quote_text,
                        "author": author_name,
                        "tags": tags
                    }

                    all_quotes.append(quote_data)

            # Find next page
            next_button = soup.select_one("li.next a")

            if next_button:
                url = urljoin(url, next_button.get("href"))
            else:
                url = None

            # Polite delay
            if url:
                time.sleep(1)

        except requests.exceptions.RequestException as error:
            print("Network Error:", error)
            break

        except Exception as error:
            print("Unexpected Error:", error)
            break

    return all_quotes


# Save JSON file
def save_json(data):

    with open("quotes.json", "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nJSON file saved successfully!")


# Save readable text file
def save_text(data):

    with open("quotes.txt", "w", encoding="utf-8") as file:

        for number, item in enumerate(data, start=1):

            file.write(f"Quote {number}\n")
            file.write(f"Quote: {item['quote']}\n")
            file.write(f"Author: {item['author']}\n")
            file.write(f"Tags: {', '.join(item['tags'])}\n")
            file.write("-" * 50 + "\n")

    print("Text file saved successfully!")


# Display summary
def display_summary(data):

    print("\n" + "=" * 50)
    print("          SCRAPING SUMMARY")
    print("=" * 50)

    print("Total Quotes Extracted:", len(data))

    if not data:
        print("No quotes were extracted.")
        return

    authors = Counter(
        item["author"] for item in data
    )

    tags = Counter(
        tag
        for item in data
        for tag in item["tags"]
    )

    most_quoted_author = authors.most_common(1)

    most_common_tag = tags.most_common(1)

    print("Most Quoted Author:", most_quoted_author[0][0])

    if most_common_tag:
        print("Most Common Tag:", most_common_tag[0][0])
    else:
        print("Most Common Tag: No tags found")

    print("=" * 50)


# Main program
if __name__ == "__main__":

    scraped_data = scrape_quotes()

    if scraped_data:

        save_json(scraped_data)

        save_text(scraped_data)

        display_summary(scraped_data)

        print("\nProject Completed Successfully!")

    else:
        print("\nNo data found. Please check the website.")