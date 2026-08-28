from langchain_community.document_loaders import RecursiveUrlLoader
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
import warnings
import requests
import os

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

BASE_URL = "https://alpinecollege.edu.in/"

PRIORITY_URLS = [
    "https://alpinecollege.edu.in/",
    "https://alpinecollege.edu.in/about-us/",
    "https://alpinecollege.edu.in/placements/",
    "https://alpinecollege.edu.in/scholarship/",
    "https://alpinecollege.edu.in/how-to-apply/",
    "https://alpinecollege.edu.in/admission-office/",
    "https://alpinecollege.edu.in/contact-us/",
    "https://alpinecollege.edu.in/the-alpine-experience/",
    "https://alpinecollege.edu.in/alpine-courses/",
    "https://alpinecollege.edu.in/cuet/",
]

all_text_blocks = []

# STEP 1: Priority pages pehle (yeh sabse reliable hain, guaranteed milenge)
print("Priority pages ko directly fetch kiya ja raha hai...")
headers = {"User-Agent": "Mozilla/5.0"}

for url in PRIORITY_URLS:
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            text = soup.get_text(separator=" ", strip=True)
            all_text_blocks.append(f"[SOURCE: {url}]\n{text}")
            print(f"  Mil gaya: {url}")
        else:
            print(f"  Skip ({response.status_code}): {url}")
    except Exception as e:
        print(f"  Error fetching {url}: {e}")

# Turant save kar do - agar aage crash ho bhi jaye to yeh data bach jaye
os.makedirs("data", exist_ok=True)
with open("data/scraped_website_data.txt", "w", encoding="utf-8") as f:
    for block in all_text_blocks:
        f.write(block + "\n\n" + "=" * 50 + "\n\n")
print(f"Priority pages save ho gaye ({len(all_text_blocks)} blocks). File ban gayi hai.")

# STEP 2: Recursive crawl (optional bonus, kam depth ke saath)
print("\nWebsite ko recursively crawl kiya ja raha hai (depth=1, extra safety)...")
try:
    loader = RecursiveUrlLoader(
        url=BASE_URL,
        max_depth=1,
        timeout=10,
        extractor=lambda x: BeautifulSoup(x, "html.parser").get_text()
    )
    docs = loader.load()
    print(f"Recursive crawl se {len(docs)} extra pages mile.")
    for doc in docs:
        all_text_blocks.append(doc.page_content)
except Exception as e:
    print(f"Recursive crawl skip ho gaya (koi baat nahi, priority pages already mil chuke hain): {e}")

# STEP 3: Final save (sab kuch combine karke)
with open("data/scraped_website_data.txt", "w", encoding="utf-8") as f:
    for block in all_text_blocks:
        f.write(block + "\n\n" + "=" * 50 + "\n\n")

print(f"\n✅ Total {len(all_text_blocks)} text blocks 'data/scraped_website_data.txt' me save ho gaye!")