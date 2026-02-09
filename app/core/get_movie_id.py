import requests


def movie_to_imdb_id(movie_name):
    first_letter = movie_name[0].lower()
    query = movie_name.replace(" ", "_").lower()

    url = f"https://v3.sg.media-imdb.com/suggestion/{first_letter}/{query}.json"

    r = requests.get(url, timeout=10)
    r.raise_for_status()

    data = r.json()

    if "d" not in data or len(data["d"]) == 0:
        return None

    # First result
    return data["d"][0]["id"]
