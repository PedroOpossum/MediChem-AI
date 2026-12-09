
import requests

PUBMED_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def search_literature(ingredient_a: str, ingredient_b: str):
    query = (
        f'"{ingredient_a}" AND "{ingredient_b}"'
    )

    url = f"{PUBMED_URL}/esearch.fcgi"

    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": 10
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )
        response.raise_for_status()

        data = response.json()["esearchresult"]

        return {
            "query": query,
            "article_ids": data.get("idlist", []),
            "count": int(data.get("count", 0)),
            "search_status": "success"
        }

    except (requests.RequestException, ValueError, KeyError) as error:
        return {
            "query": query,
            "article_ids": [],
            "count": 0,
            "search_status": "source_unavailable",
            "error": str(error)
        }
