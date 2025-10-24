import pandas as pd
import csv
import re
from pdfminer.high_level import extract_text
from pdfminer.pdfparser import PDFSyntaxError

def is_valid_article(title_lines, body_lines):
    body_text = ' '.join(body_lines).strip()
    title_text = ' '.join(title_lines).strip()

    # Reject if body is too short
    if len(body_text) < 100:
        return False

    # Reject if body or title contains index-like patterns
    index_patterns = [
        r'www\.visionias\.in',
        r'©Vision IAS',
        r'\bAPPENDIX\b',
        r'\bCopyright\b',
        r'_{3,}',  # long underscores
        r'\bPage\b',
        r'\d+\s+www\.visionias\.in'
    ]
    for pattern in index_patterns:
        if re.search(pattern, body_text, re.IGNORECASE) or re.search(pattern, title_text, re.IGNORECASE):
            return False

    return True

def extract_articles(text):
    articles = []
    lines = text.split('\n')
    current_s_no = None
    current_title_lines = []
    current_body = []
    in_article = False

    def looks_like_index(line):
        return (
            len(line.strip()) < 100 and
            re.search(r'_{3,}', line) or
            re.search(r'\bPage\b|\bAPPENDIX\b|\bCopyright\b|www\.visionias\.in|©Vision IAS', line, re.IGNORECASE)
        )

    for line in lines:
        line = line.strip()

        # Skip index-style lines immediately
        if looks_like_index(line):
            continue

        # Match serial numbers like 1, 1.1, 3.8.14 (with or without trailing dot)
        match = re.match(r'^(\d+(?:\.\d+)*)(?:\.)?\s+(.*)$', line)

        if match:
            # Save previous article
            if current_s_no and current_title_lines and current_body:
                articles.append({
                    's_no': current_s_no,
                    'article_title': ' '.join(current_title_lines).strip(),
                    'article_body': ' '.join(current_body).strip()
                })
                current_title_lines = []
                current_body = []

            current_s_no = match.group(1)
            current_title_lines = [match.group(2)]
            in_article = True
        elif in_article:
            # If line is short and uppercase, assume it's part of the title
            if len(line) < 100 and line.isupper():
                current_title_lines.append(line)
            else:
                current_body.append(line)

    # Save last article
    if current_s_no and current_title_lines and current_body:
        articles.append({
            's_no': current_s_no,
            'article_title': ' '.join(current_title_lines).strip(),
            'article_body': ' '.join(current_body).strip()
        })

    return articles


def main():
    input_file = 'input_removed.pdf'
    output_file = 'output.csv'

    try:
        print("🔍 Extracting text from PDF...")
        text = extract_text(input_file)

        print("🧠 Parsing articles with serial numbers...")
        articles = extract_articles(text)

        print(f"🔍 Extracted {len(articles)} valid articles")

        print("📦 Converting to DataFrame...")
        df = pd.DataFrame(articles)

        # ✅ Ensure s_no is treated as string to preserve format like 1.1.2
        if 's_no' in df.columns:
            df['s_no'] = df['s_no'].astype(str)

        print("📝 Writing to CSV...")
        df.to_csv(output_file, index=False, quoting=csv.QUOTE_ALL)

        print(f"✅ Done! {len(df)} articles written to {output_file}")

    except FileNotFoundError:
        print(f"❌ Error: File '{input_file}' not found.")
    except PDFSyntaxError:
        print("❌ Error: Invalid PDF file.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
    Step 2: Scrape business articles from the homepage
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine

# Target homepage
url = "https://indianexpress.com/"

# Fetch and parse
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# Find all article links with '/business/' in URL
article_links = set()
for a_tag in soup.find_all("a", href=True):
    href = a_tag["href"]
    if "/business/" in href and href.startswith("https://"):
        article_links.add(href)

 Step 3: Extract article details
 def extract_article_data(article_url):
    try:
        res = requests.get(article_url)
        page = BeautifulSoup(res.content, "html.parser")

        title = page.find("h1").get_text(strip=True) if page.find("h1") else None
        author_tag = page.find("span", class_="author")
        author = author_tag.get_text(strip=True) if author_tag else None
        pub_date_tag = page.find("meta", attrs={"name": "publish-date"})
        pub_date = pub_date_tag["content"] if pub_date_tag else datetime.now().isoformat()
        content_tags = page.find_all("p")
        content = "\n".join(p.get_text(strip=True) for p in content_tags)

        return {
            "title": title,
            "author": author,
            "publication_date": pub_date,
            "article_url": article_url,
            "content": content
        }
    except Exception as e:
        print(f"Error scraping {article_url}: {e}")
        return None
 Step 4: Build a DataFrame
articles = []
for link in article_links:
    data = extract_article_data(link)
    if data:
        articles.append(data)

df = pd.DataFrame(articles)

Step 5: Save to SQLite using Pandas
engine = create_engine("sqlite:///business_articles.db")

# Save to SQLite
df.to_sql("articles", con=engine, if_exists="replace", index_label="id")

Error Handling Tips
Use try-except blocks around requests and parsing logic.

Validate each field before inserting into the DataFrame.

Log failed URLs for retry or debugging.