import asyncio

from fastapi import APIRouter

from app.core.get_movie_id import movie_to_imdb_id
from app.core.get_review import main #, suggestionn

router = APIRouter()


@router.post("/find_id/{movie_name}")
async def get_review(movie_name: str):
    imdb_id = await asyncio.to_thread(movie_to_imdb_id, movie_name)

    if not imdb_id:
        return {"error": "Movie not found"}
    review_summary = main(imdb_id)
    return review_summary


# @router.get("/all_movie_name/")
# async def suggestion(query: str = ""):
#     return suggestionn(query=query)
