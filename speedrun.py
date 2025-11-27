import utils.session
import requests
from bs4 import BeautifulSoup
from collections import deque
import time
import json

with open("search.txt", "r") as f:
    lines = f.readlines()
    source = lines[0].split(":", 1)[1].strip()
    target = lines[1].split(":", 1)[1].strip()

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
}

session = requests.Session()
session.headers.update(headers)

visited = set()
queue = deque([(source, [source])])
all_visited_pages = []
start = time.time()
found = False

while queue:
    current, path = queue.popleft()

    if current in visited:
        continue
    visited.add(current)
    all_visited_pages.append(current)

    current_url = "https://en.wikipedia.org" + current

    try:
        page = session.get(current_url, timeout=5)
    except requests.RequestException:
        continue

    soup = BeautifulSoup(page.text, "html.parser")
    links = [
        a.get("href") for a in soup.find_all("a")
        if a.get("href") and a.get("href").startswith("/wiki/") and ":" not in a.get("href")
    ]

    if target in links:
        path.append(target)
        end = time.time()
        print("found!")
        print("clicks", len(visited))
        print("In", end - start)

        result = {
            "path": path,
            "visited_pages": all_visited_pages,
            "clicks": len(visited),
            "time_taken_seconds": end - start
        }

        with open("result.json", "w") as f:
            json.dump(result, f, indent=4)

        found = True
        break

    for link in links:
        if link not in visited:
            queue.append((link, path + [link]))

    time.sleep(0.1)

if not found:
    end_time = time.time()
    print("not found")


