
from research_agent.literature_search import (
    search_literature
)

from research_agent.evidence_extractor import (
    extract_all_evidence
)

from research_agent.evidence_validator import (
    validate_evidence_records,
    summarize_evidence
)


def search_documented_reactions(
    ingredient_a,
    ingredient_b,
    page_size=10
):
    """
    Search scientific literature for a pair of ingredients.

    Search results are preliminary sources. They are not
    automatically treated as documented reactions.
    """
    research = search_literature(
        ingredient_a=ingredient_a,
        ingredient_b=ingredient_b
    )

    publications = research.get(
    "articles",
    research.get(
        "evidence_records",
        research.get("results", [])
    )
    )   

    extracted = extract_all_evidence(publications)

    validated = validate_evidence_records(extracted)

    summary = summarize_evidence(validated)

    return {
        "ingredient_a": ingredient_a,
        "ingredient_b": ingredient_b,

        "articles": publications,
        "evidence_records": validated,

        "result_count": len(publications),

        "search_status": research.get(
            "search_status",
            (
                "sources_found"
                if publications
                else "no_suitable_match_found"
            )
        ),

        "requires_evidence_review": any(
            record.get("manual_review_required", True)
            for record in validated
        ),

        "reaction_confirmed": any(
            record.get("reaction_confirmed") is True
            for record in validated
        ),

        "evidence_summary": summary
    }
