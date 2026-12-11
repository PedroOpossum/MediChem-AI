
def extract_publication_evidence(publication):
    """
    Convert one publication into a standardized
    preliminary evidence record.

    A publication is never automatically considered
    proof of a chemical reaction.
    """
    if not isinstance(publication, dict):
        raise TypeError(
            "publication must be a dictionary."
        )

    title = publication.get("title")
    abstract = publication.get("abstract") or ""

    doi = publication.get("doi")
    pmid = publication.get("pmid")
    pmcid = publication.get("pmcid")

    source_url = publication.get("source_url")

    if not source_url:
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

    missing_abstract = not bool(abstract.strip())

    return {
        "title": title,
        "source_title": title,
        "abstract": abstract,
        "doi": doi,
        "pmid": pmid,
        "pmcid": pmcid,
        "source_url": source_url,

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

        "supporting_text": [],

        "experimental_confirmation": None,
        "reaction_confirmed": False,

        "evidence_type": "unreviewed",
        "evidence_status": "requires_review",

        "manual_review_required": True,
        "review_reasons": (
            ["Abstract is missing."]
            if missing_abstract
            else [
                "Publication metadata and abstract "
                "have not been manually reviewed."
            ]
        )
    }


def extract_evidence_from_results(results):
    """
    Convert a list of publications into evidence records.
    """
    if results is None:
        return []

    if not isinstance(results, list):
        raise TypeError(
            "results must be a list."
        )

    return [
        extract_publication_evidence(publication)
        for publication in results
    ]


def extract_all_evidence(results):
    """
    Compatibility function for reaction_search.py.

    Accepts either a list of publications or a
    literature-search result dictionary.
    """
    if results is None:
        return []

    if isinstance(results, dict):
        publications = results.get(
            "articles",
            results.get("evidence_records", [])
        )
    else:
        publications = results

    return extract_evidence_from_results(publications)
