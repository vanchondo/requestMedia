import configparser
import logging

import requests

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def request_movies(url, moviesToRequest, pagesToSearch):
    ids = []
    page = 1
    headers = {
        'X-Api-Key': API_KEY,
        'content-type': 'application/json'
    }

    while page <= pagesToSearch and len(ids) < moviesToRequest:
        params = {
            'page': page
        }

        response = None
        try:
            response = requests.get(url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            movies_json = response.json()

            popular_movies = movies_json["results"]
            for movie in popular_movies:
                if (len(ids) < moviesToRequest
                        and movie.get("mediaInfo") is None
                        and movie.get("adult") is False
                        and movie.get("mediaType") == "movie"
                        and movie["id"] not in ids):
                    ids.append(movie['id'])

        except (requests.exceptions.RequestException, ValueError, KeyError) as e:
            body = response.text[:500] if response is not None else ''
            logging.error(f"Discover request failed on page {page}: {e} {body}")

        page+=1

    logging.info(f"Movies selected to request: {ids}")
    if not ids:
        logging.warning("No movies found to request")

    for media_id in ids:
        try:
            # Segunda verificación: confirmar en el detalle que no es contenido para adultos
            detail = requests.get(REQUEST_API_URL + f'/movie/{media_id}', headers=headers, timeout=30)
            detail.raise_for_status()
            if detail.json().get("adult") is not False:
                logging.warning(f"Skipping media ID {media_id}: adult content or unknown adult flag")
                continue

            data = {
                "mediaId": media_id,
                "mediaType": "movie",
                "is4k": False,
                "serverId": 0,
                "profileId": 1,
                "rootFolder": "/movies",
                "userId": 1,
                "tags": []
            }

            response = requests.post(REQUEST_API_URL + '/request', headers=headers, json=data, timeout=30)

            if response.status_code == 201:
                logging.info(f"Request successful for media ID: {media_id}")
            else:
                logging.error(f"Request failed for media ID: {media_id} with status code: {response.status_code} - {response.text[:500]}")

        except (requests.exceptions.RequestException, ValueError) as e:
            logging.error(f"Request failed: {e} for media ID: {media_id}")


# Read configuration from application.properties
config = configparser.ConfigParser()
config.read('application.properties')

API_KEY = config.get('Default', 'apiKey')
SERVICE_URL = config.get('Default', 'serviceUrl')
REQUEST_API_URL = SERVICE_URL + "/api/v1"
DISCOVER_PATH = REQUEST_API_URL + "/discover"

MOVIES_TO_REQUEST = int(config.get('Default', 'moviesToRequest'))
PAGES_TO_SEARCH = int(config.get('Default', 'pagesToSearch'))

masked_api_key = (API_KEY[:4] + "****" + API_KEY[-4:]) if len(API_KEY) > 8 else "****"
logging.info(f"Configuración leída de application.properties:")
logging.info(f"  apiKey: {masked_api_key}")
logging.info(f"  serviceUrl: {SERVICE_URL}")
logging.info(f"  moviesToRequest: {MOVIES_TO_REQUEST}")
logging.info(f"  pagesToSearch: {PAGES_TO_SEARCH}")

# request_movies(DISCOVER_PATH + '/movies', MOVIES_TO_REQUEST, PAGES_TO_SEARCH)
request_movies(DISCOVER_PATH + '/trending', MOVIES_TO_REQUEST, PAGES_TO_SEARCH)
# request_movies(DISCOVER_PATH + '/movies/upcoming', MOVIES_TO_REQUEST, PAGES_TO_SEARCH)