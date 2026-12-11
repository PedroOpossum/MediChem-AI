
from research_agent.literature_search import search_literature
from research_agent.evidence_extractor import extract_all_evidence


def search_documented_reactions(ingredient_a, ingredient_b):
    search_result = search_literature(
        ingredient_a,
        ingredient_b
    )

    evidence = extract_all_evidence(
        search_result["articles"]
    )

    return {
        "ingredient_a": ingredient_a,
        "ingredient_b": ingredient_b,
        "search_status": search_result["search_status"],
        "result_count": search_result["result_count"],
        "sources": evidence,
        "reaction_status": "requires_evidence_review",
        "confirmed_reaction": False
    }
