import json
import re

import requests
from bs4 import BeautifulSoup

URL = "https://www.imdb.com/chart/top/"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

response = requests.get(URL, headers=HEADERS)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

# Find the JSON data embedded in the page
script_tag = soup.find("script", type="application/ld+json")

data = json.loads(script_tag.string)

movies = {}

for item in data["itemListElement"]:
    title = item["item"]["name"]
    imdb_url = item["item"]["url"]
    imdb_id = re.search(r"(tt\d+)", imdb_url).group(1)
    movies[title] = imdb_id

# Print result
print("movies = {")
for title, imdb_id in movies.items():
    print(f'    "{title}": "{imdb_id}",')
print("}")

print(f"\nTotal movies scraped: {len(movies)}")
