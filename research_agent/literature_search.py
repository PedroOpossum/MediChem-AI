
import requests


EUROPE_PMC_URL = (
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
)

REQUEST_TIMEOUT = 30

REACTION_TERMS = (
    "reaction OR reactivity OR synthesis OR degradation "
    "OR transformation OR product OR interaction"
)


class LiteratureSearchError(Exception):
    """Raised when a literature search fails."""


def build_literature_query(ingredient_a, ingredient_b):
    if not ingredient_a or not ingredient_b:
        raise ValueError(
            "Both ingredient names are required."
        )

    name_a = ingredient_a.strip()
    name_b = ingredient_b.strip()

    if not name_a or not name_b:
        raise ValueError(
            "Both ingredient names must be non-empty."
        )

    return (
        f'TITLE_ABS:"{name_a}" AND '
        f'TITLE_ABS:"{name_b}" AND '
        f"({REACTION_TERMS})"
    )


def _build_source_url(article):
    doi = article.get("doi")
    pmid = article.get("pmid")
    pmcid = article.get("pmcid")

    if doi:
        return f"https://doi.org/{doi}"

    if pmid:
        return (
            "https://pubmed.ncbi.nlm.nih.gov/"
            f"{pmid}/"
        )

    if pmcid:
        return (
            "https://europepmc.org/articles/"
            f"{pmcid}"
        )

    source = article.get("source")
    article_id = article.get("id")

    if source and article_id:
        return (
            "https://europepmc.org/article/"
            f"{source}/{article_id}"
        )

    return None


def normalize_publication(article):
    """
    Convert a Europe PMC result into a consistent format.
    """
    return {
        "title": article.get("title"),
        "abstract": article.get("abstractText") or "",
        "doi": article.get("doi"),
        "pmid": article.get("pmid"),
        "pmcid": article.get("pmcid"),
        "journal": article.get("journalTitle"),
        "year": article.get("pubYear"),
        "source_url": _build_source_url(article),
        "source": article.get("source"),
        "article_id": article.get("id"),
        "publication_type": article.get("pubTypeList", {}),
        "is_open_access": article.get("isOpenAccess"),
        "has_full_text": article.get("isOpenAccess") == "Y"
    }


def search_literature(
    ingredient_a,
    ingredient_b,
    page_size=10
):
    """
    Search Europe PMC for publications containing
    both ingredient names and reaction-related terms.
    """
    query = build_literature_query(
        ingredient_a,
        ingredient_b
    )

    page_size = max(1, min(int(page_size), 1000))

    try:
        response = requests.get(
            EUROPE_PMC_URL,
            params={
                "query": query,
                "format": "json",
                "pageSize": page_size,
                "resultType": "core"
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        payload = response.json()

    except requests.RequestException as exc:
        raise LiteratureSearchError(
            f"Europe PMC request failed: {exc}"
        ) from exc

    except ValueError as exc:
        raise LiteratureSearchError(
            "Europe PMC returned invalid JSON."
        ) from exc

    raw_articles = (
        payload.get("resultList", {}).get("result", [])
    )

    articles = [
        normalize_publication(article)
        for article in raw_articles
    ]

    return {
        "ingredient_a": ingredient_a.strip(),
        "ingredient_b": ingredient_b.strip(),
        "query": query,
        "result_count": len(articles),
        "articles": articles,
        "evidence_records": articles,
        "search_status": (
            "sources_found"
            if articles
            else "no_suitable_match_found"
        )
    }
