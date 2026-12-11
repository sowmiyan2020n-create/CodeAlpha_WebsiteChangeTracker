import csv
import os
from datetime import datetime

import requests
from bs4 import BeautifulSoup

URLS = [
    "https://www.python.org",
    "https://github.com",
    "https://www.wikipedia.org",
]
FILE = "title_history.csv"
HEADERS = {"User-Agent": "TitleTracker/1.0 (student project)"}


def get_title(url):
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "No title found"


def load_last_titles():
    titles = {}
    if os.path.exists(FILE):
        with open(FILE, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                titles[row["URL"]] = row["Title"]
    return titles


def main():
    old_titles = load_last_titles()
    new_file = not os.path.exists(FILE)
    count = {"New": 0, "Same": 0, "Changed": 0, "Failed": 0}

    with open(FILE, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["Time", "URL", "Title", "Status"])

        for url in URLS:
            try:
                title = get_title(url)
            except requests.exceptions.RequestException as e:
                print("❌ Failed:", url, e)
                count["Failed"] += 1
                continue

            if url not in old_titles:
                status = "New"
            elif old_titles[url] == title:
                status = "Same"
            else:
                status = "Changed"

            count[status] += 1
            time = datetime.now().strftime("%d-%m-%Y %H:%M")
            writer.writerow([time, url, title, status])
            print(f"{status}: {url} -> {title}")

    print("\n--- Summary ---")
    for name, total in count.items():
        print(f"{name}: {total}")


main()