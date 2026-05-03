import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


# 🔹 Extract clean text from one page
def scrape_page(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unwanted tags
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines)[:4000]

    except Exception as e:
        print(f"[ERROR] Failed to scrape {url}: {e}")
        return ""


# 🔹 Get internal links
def get_internal_links(base_url):
    try:
        response = requests.get(base_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        links = set()

        for a in soup.find_all("a", href=True):
            href = a["href"]
            full_url = urljoin(base_url, href)

            if "debales.ai" in full_url and full_url.startswith("https"):
                skip = ["#", "twitter", "linkedin", "facebook", "mailto", "tel:"]
                if not any(s in full_url for s in skip):
                    links.add(full_url.split("?")[0])

        return list(links)

    except Exception as e:
        print(f"[ERROR] Failed to get links: {e}")
        return []


# 🔥 MAIN FUNCTION (IMPORTANT)
def scrape_debales():
    base_url = "https://debales.ai"

    print("Finding pages to scrape...")

    seed_pages = [
        base_url,
        f"{base_url}/blog",
        f"{base_url}/pricing",
        f"{base_url}/about",
        f"{base_url}/features",
        f"{base_url}/integrations"
    ]

    extra_links = get_internal_links(base_url)

    all_pages = list(set(seed_pages + extra_links))[:25]

    documents = []

    for url in all_pages:
        print(f"Scraping: {url}")

        content = scrape_page(url)

        if content and len(content) > 100:
            documents.append({
                "url": url,
                "content": content
            })

        time.sleep(0.5)

    print(f"\nTotal pages scraped: {len(documents)}")

    return documents