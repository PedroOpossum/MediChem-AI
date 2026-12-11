
import requests
from urllib.parse import quote


EUROPE_PMC_URL = (
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
)


def search_literature(ingredient_a, ingredient_b, page_size=10):
    if not ingredient_a or not ingredient_b:
        raise ValueError("Both ingredient names are required.")

    name_a = ingredient_a.strip()
    name_b = ingredient_b.strip()

    query = (
        f'TITLE_ABS:"{name_a}" AND '
        f'TITLE_ABS:"{name_b}" AND '
        "("
        'TITLE_ABS:reaction OR '
        'TITLE_ABS:reactivity OR '
        'TITLE_ABS:synthesis OR '
        'TITLE_ABS:degradation OR '
        'TITLE_ABS:product OR '
        'TITLE_ABS:interaction'
        ")"
    )

    response = requests.get(
        EUROPE_PMC_URL,
        params={
            "query": query,
            "format": "json",
            "pageSize": min(max(page_size, 1), 100),
            "resultType": "core"
        },
        timeout=30
    )

    response.raise_for_status()

    payload = response.json()
    results = payload.get("resultList", {}).get("result", [])

    articles = []

    for item in results:
        doi = item.get("doi")
        pmid = item.get("pmid")
        pmcid = item.get("pmcid")

        if doi:
            source_url = f"https://doi.org/{doi}"
        elif pmid:
            source_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        elif pmcid:
            source_url = f"https://europepmc.org/articles/{pmcid}"
        else:
            source_url = ""

        articles.append({
            "title": item.get("title", ""),
            "authors": item.get("authorString", ""),
            "journal": item.get("journalTitle", ""),
            "publication_year": item.get("pubYear", ""),
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "source_url": source_url,
            "abstract": item.get("abstractText", ""),
            "evidence_status": "requires_review",
            "reaction_confirmed": False
        })

    return {
        "ingredient_a": name_a,
        "ingredient_b": name_b,
        "articles": articles,
        "result_count": len(articles),
        "search_status": (
            "sources_found" if articles else "no_suitable_match_found"
        ),
        "confirmed_reaction": False
    }
