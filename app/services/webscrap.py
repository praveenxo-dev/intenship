import re
import time

import nltk
import pandas as pd
from nltk.corpus import stopwords
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# ---------- NLTK setup ----------
nltk.download("stopwords")
stop_words = set(stopwords.words("english"))


# ---------- Text cleaning ----------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"[^a-z\s]", "", text)
    words = [w for w in text.split() if w not in stop_words]
    return " ".join(words)


# ---------- Selenium setup ----------
options = Options()
options.binary_location = "/usr/bin/chromium"
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

service = Service("/usr/bin/chromedriver")
driver = webdriver.Chrome(service=service, options=options)


# ---------- Helper to get review text ----------
def get_review_text(review_element):
    try:
        return review_element.find_element(
            By.CSS_SELECTOR, "div.ipc-html-content.ipc-html-content--base"
        ).text
    except:
        try:
            return review_element.find_element(
                By.CSS_SELECTOR, "span[data-testid='review-text']"
            ).text
        except:
            return None


# ---------- Movies to scrape ----------
movies = {
    "Inception": "tt1375666",
    "Titanic": "tt0120338",
    "Interstellar": "tt0816692",
    "The Dark Knight": "tt0468569",
    "Avatar": "tt0499549",
    "Zootopia": "tt2948356",
    "Fallout": "tt12637874",
    "The Housemaid": "tt27543632",
    "A Knight of the Seven Kingdoms": "tt27497448",
    "Breaking Bad": "tt0903747",
}

scraped_data = []

# ---------- Scrape + Clean ----------
for movie, movie_id in movies.items():
    print(f"\n🎬 Scraping {movie}")
    url = f"https://www.imdb.com/title/{movie_id}/reviews"
    driver.get(url)
    time.sleep(5)

    reviews = driver.find_elements(By.CSS_SELECTOR, "article.user-review-item")
    print("Reviews found:", len(reviews))

    for r in reviews:
        raw_text = get_review_text(r)
        if raw_text:
            cleaned = clean_text(raw_text)
            scraped_data.append(
                {"movie": movie, "review": raw_text, "clean_review": cleaned}
            )

    time.sleep(2)

driver.quit()

df = pd.DataFrame(scraped_data)

# ---------- SENTIMENT ANALYSIS ----------
# Train a simple sentiment model using scraped data itself (fun project)
# Positive words bias → quick demo model

vectorizer = TfidfVectorizer(max_features=3000)
X = vectorizer.fit_transform(df["clean_review"])

# Fake labels using polarity trick (demo-friendly)
df["sentiment"] = df["clean_review"].apply(
    lambda x: (
        1
        if any(w in x for w in ["good", "great", "amazing", "excellent", "love"])
        else 0
    )
)

model = LogisticRegression()
model.fit(X, df["sentiment"])

df["predicted_sentiment"] = model.predict(X)

# ---------- AGGREGATION ----------
summary = (
    df.groupby("movie")["predicted_sentiment"]
    .agg(total_reviews="count", positive_reviews="sum")
    .reset_index()
)

summary["negative_reviews"] = summary["total_reviews"] - summary["positive_reviews"]
summary["positive_percentage"] = (
    summary["positive_reviews"] / summary["total_reviews"] * 100
).round(2)

summary["overall_sentiment"] = summary["positive_percentage"].apply(
    lambda x: "POSITIVE" if x >= 50 else "NEGATIVE"
)

# ---------- SAVE CSVs ----------
df.to_csv("imdb_reviews_cleaned_with_sentiment.csv", index=False)
summary.to_csv("movie_sentiment_summary.csv", index=False)

print("\n✅ Saved:")
print(" - imdb_reviews_cleaned_with_sentiment.csv")
print(" - movie_sentiment_summary.csv")
