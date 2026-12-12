import streamlit as st
import requests
import json
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from collections import Counter

# Page configuration
st.set_page_config(
    page_title="Web Scraper",
    page_icon="🌐",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.title {
    text-align: center;
    color: #2563eb;
    font-size: 40px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 18px;
}
.quote-card {
    background-color: #ffffff;
    color: #1e293b;
    padding: 20px;
    border-radius: 12px;
    border-left: 5px solid #2563eb;
    margin-bottom: 15px;
}

.quote-card h4 {
    color: #2563eb !important;
}

.quote-card p {
    color: #1e293b !important;
    font-size: 17px;
}

.quote-card b {
    color: #334155 !important;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown(
    '<div class="title">🌐 Web Scraper</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Extract Quotes, Authors and Tags Using Python</div>',
    unsafe_allow_html=True
)

st.divider()

# Sidebar
st.sidebar.title("⚙️ Settings")
st.sidebar.info("Web Scraper Project - Project 04")

max_pages = st.sidebar.slider(
    "Number of pages to scrape",
    min_value=1,
    max_value=10,
    value=10
)

# Scraping function
def scrape_quotes(max_pages):

    base_url = "https://quotes.toscrape.com/"
    url = base_url
    quotes = []

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
    }

    progress = st.progress(0)
    status = st.empty()

    for page in range(max_pages):

        if not url:
            break

        try:
            status.write(f"Scraping page {page + 1}...")

            response = requests.get(
                url,
                headers=headers,
                timeout=10
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            for block in soup.select("div.quote"):

                quote_element = block.select_one("span.text")
                author_element = block.select_one("small.author")

                if not quote_element or not author_element:
                    continue

                quote_data = {
                    "quote": quote_element.get_text(strip=True),
                    "author": author_element.get_text(strip=True),
                    "tags": [
                        tag.get_text(strip=True)
                        for tag in block.select("a.tag")
                    ]
                }

                quotes.append(quote_data)

            next_page = soup.select_one("li.next a")

            if next_page:
                url = urljoin(url, next_page.get("href"))
            else:
                url = None

            progress.progress((page + 1) / max_pages)

            if url:
                time.sleep(1)

        except requests.exceptions.RequestException as error:
            st.error(f"Network error: {error}")
            break

    status.success("Scraping completed!")

    return quotes


# Main content
st.subheader("📊 Dashboard")

col1, col2, col3 = st.columns(3)

if "quotes" not in st.session_state:
    st.session_state.quotes = []

if st.button("🚀 Start Web Scraping", type="primary"):

    with st.spinner("Collecting quotes..."):
        st.session_state.quotes = scrape_quotes(max_pages)

quotes = st.session_state.quotes

# Statistics
total_quotes = len(quotes)

authors = Counter(
    item["author"] for item in quotes
)

tags = Counter(
    tag
    for item in quotes
    for tag in item["tags"]
)

with col1:
    st.metric("Total Quotes", total_quotes)

with col2:
    st.metric(
        "Total Authors",
        len(authors)
    )

with col3:
    st.metric(
        "Unique Tags",
        len(tags)
    )

st.divider()

# Display results
if quotes:

    st.subheader("📖 Extracted Quotes")

    search = st.text_input(
        "🔍 Search quotes or authors",
        placeholder="Enter keyword or author name..."
    )

    filtered_quotes = [
        item for item in quotes
        if search.lower() in (
            item["quote"] + item["author"]
        ).lower()
    ]

    for index, item in enumerate(filtered_quotes, start=1):

        st.markdown(
            f"""
            <div class="quote-card">
                <h4>Quote {index}</h4>
                <p>{item['quote']}</p>
                <b>Author:</b> {item['author']}<br>
                <b>Tags:</b> {', '.join(item['tags'])}
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # Summary
    st.subheader("🏆 Scraping Summary")

    summary_col1, summary_col2 = st.columns(2)

    with summary_col1:
        if authors:
            st.success(
                f"Most Quoted Author: {authors.most_common(1)[0][0]}"
            )

    with summary_col2:
        if tags:
            st.success(
                f"Most Common Tag: {tags.most_common(1)[0][0]}"
            )

    # Download JSON
    json_data = json.dumps(
        quotes,
        indent=2,
        ensure_ascii=False
    )

    st.download_button(
        "📥 Download JSON",
        data=json_data,
        file_name="quotes.json",
        mime="application/json"
    )

    # Download TXT
    text_data = ""

    for index, item in enumerate(quotes, start=1):

        text_data += f"Quote {index}\n"
        text_data += f"Quote: {item['quote']}\n"
        text_data += f"Author: {item['author']}\n"
        text_data += f"Tags: {', '.join(item['tags'])}\n"
        text_data += "-" * 50 + "\n"

    st.download_button(
        "📥 Download TXT",
        data=text_data,
        file_name="quotes.txt",
        mime="text/plain"
    )

else:

    st.info(
        "Click 'Start Web Scraping' to collect quotes."
    )

# Footer
st.divider()

st.markdown(
    "<center>Developed using Python, Streamlit, Requests & BeautifulSoup</center>",
    unsafe_allow_html=True
)
