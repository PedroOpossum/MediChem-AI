
import requests


EUROPE_PMC_URL = (
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
)


def create_evidence_record(article):
    return {
        "source_title": article.get("title"),
        "doi": article.get("doi"),
        "pmid": article.get("pmid"),
        "pmcid": article.get("pmcid"),
        "source_url": article.get("source_url"),

        "reactants": [],
        "products": [],

        "reaction_conditions": {
            "temperature": None,
            "solvent": None,
            "catalyst": None,
            "pH": None,
            "reaction_time": None,
            "concentration": None
        },

        "experimental_confirmation": None,

        "evidence_type": "unreviewed",

        "supporting_text": [],

        "abstract": article.get("abstract", ""),

        "evidence_status": "requires_review"
    }


def search_literature(
    ingredient_a,
    ingredient_b,
    page_size=10
):
    if not ingredient_a or not ingredient_b:
        raise ValueError(
            "Both ingredient names are required."
        )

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

    articles = payload.get(
        "resultList", {}
    ).get("result", [])

    evidence_records = []

    for article in articles:
        doi = article.get("doi")
        pmid = article.get("pmid")
        pmcid = article.get("pmcid")

        if doi:
            source_url = f"https://doi.org/{doi}"
        elif pmid:
            source_url = (
                f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            )
        elif pmcid:
            source_url = (
                f"https://europepmc.org/articles/{pmcid}"
            )
        else:
            source_url = None

        normalized_article = {
            "title": article.get("title"),
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "source_url": source_url,
            "abstract": article.get("abstractText", "")
        }

        evidence_records.append(
            create_evidence_record(normalized_article)
        )

    return {
        "ingredient_a": name_a,
        "ingredient_b": name_b,
        "evidence_records": evidence_records,
        "result_count": len(evidence_records),
        "search_status": (
            "sources_found"
            if evidence_records
            else "no_suitable_match_found"
        )
    }
