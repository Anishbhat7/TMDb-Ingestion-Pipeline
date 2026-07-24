import time
import requests

from config import BASE_URL, TMDB_API_KEY, REQUEST_DELAY


class TMDBClient:
    def __init__(self):
        self.api_key = TMDB_API_KEY

    def _request(self, endpoint, params=None, retries=3):
        """
        GET requests to TMDb API.
        Handles retries and rate limiting.
        """

        if params is None:
            params = {}

        params["api_key"] = self.api_key

        url = f"{BASE_URL}{endpoint}"

        for attempt in range(retries):

            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=30
                )

                # Rate limit
                if response.status_code == 429:
                    wait = 2 ** attempt
                    print(f"Rate limited. Waiting {wait} seconds...")
                    time.sleep(wait)
                    continue

                response.raise_for_status()

                time.sleep(REQUEST_DELAY)

                return response.json()

            except requests.exceptions.RequestException as e:

                print(f"Request failed ({attempt + 1}/{retries}): {e}")

                time.sleep(2 ** attempt)

        print(f"Failed request: {endpoint}")

        return None

    def get_popular_movies(self, page=1):
        return self._request(
            "/movie/popular",
            params={"page": page}
        )

    def get_movie_details(self, movie_id):
        return self._request(
            f"/movie/{movie_id}"
        )

    def get_movie_credits(self, movie_id):
        return self._request(
            f"/movie/{movie_id}/credits"
        )