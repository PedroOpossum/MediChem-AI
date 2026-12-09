
from research_agent.reaction_search import (
    search_documented_reactions
)

from research_agent.literature_search import (
    search_literature
)

from research_agent.evidence_validator import (
    classify_evidence
)


def investigate_reaction(ingredient_a, ingredient_b):

    # Search structured reaction databases.
    reaction_results = search_documented_reactions(
        ingredient_a,
        ingredient_b
    )

    # Search scientific literature.
    literature_results = search_literature(
        ingredient_a,
        ingredient_b
    )

    # Do not treat literature mentions as reaction evidence.
    documented_matches = reaction_results["matches"]

    evidence = classify_evidence(
        documented_matches=documented_matches
    )

    return {
        "reactants": [
            ingredient_a,
            ingredient_b
        ],
        "reaction_database": reaction_results,
        "literature": literature_results,
        "evidence": evidence,
        "prediction": {
            "status": "not_implemented",
            "candidate_products": []
        }
    }
