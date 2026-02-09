import datetime
import os
import re
import time

import joblib
import nltk
import pandas as pd
from nltk.corpus import stopwords
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "app/models")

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


def get_drive():
    # ---------- Selenium setup ----------
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=options)
    return driver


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


def main(movie_id):
    start_time = time.time()
    scraped_data = []

    url = f"https://www.imdb.com/title/{movie_id}/reviews"
    driver = get_drive()
    driver.get(url)
    time.sleep(1)

    reviews = driver.find_elements(By.CSS_SELECTOR, "article.user-review-item")
    print("Reviews found:", len(reviews))

    for r in reviews:
        raw_text = get_review_text(r)
        if raw_text:
            cleaned = clean_text(raw_text)
            scraped_data.append(
                {"movie": movie_id, "review": raw_text, "clean_review": cleaned}
            )
        time.sleep(0.5)

    driver.quit()

    df = pd.DataFrame(scraped_data)

    # ---- SAFETY CHECK ----
    if df.empty:
        print("❌ No reviews scraped — stopping")
        return
    model_time_stat = time.time()
    vectorizer = joblib.load(os.path.join(MODEL_DIR, "vectorizer.pkl"))
    model = joblib.load(os.path.join(MODEL_DIR, "model.pkl"))

    X = vectorizer.transform(df["clean_review"]).toarray()
    df["predicted_sentiment"] = model.predict(X)
    model_time = datetime.timedelta(seconds=round(model_time_stat - time.time()))
    print(f"time taken by model -> {model_time}")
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
        lambda x: "POSITIVE" if x >= 30 else "NEGATIVE"
    )
    end_time = time.time()
    elapsed_time_secs = end_time - start_time
    # Format the output
    msg = "Execution took: %s (Wall clock time)" % datetime.timedelta(
        seconds=round(elapsed_time_secs)
    )
    print(msg)
    result = summary.to_dict(orient="records")
    return result


# movies = joblib.load(os.path.join(MODEL_DIR, "model_data.joblib"))


# def suggestionn(query):
#     if not query:
#         return {"suggestions": []}

#     results = movies[movies["title"].str.contains(query, case=False, na=False)]
#     suggestions = results["title"].head(10).tolist()
#     return {"suggestions": suggestions}
