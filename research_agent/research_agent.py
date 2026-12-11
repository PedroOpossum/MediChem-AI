
from itertools import product

from research_agent.reaction_search import (
    search_documented_reactions
)


PAIR_CATEGORIES = {
    "active_active": "primary",
    "active_inactive": "secondary",
    "inactive_active": "secondary",
    "inactive_inactive": "lower_priority"
}


def _get_ingredient_names(values):
    """
    Accept ingredient names as strings or dictionaries.
    """
    names = []

    for item in values or []:
        if isinstance(item, str):
            name = item.strip()

        elif isinstance(item, dict):
            name = (
                item.get("name")
                or item.get("ingredient_name")
                or ""
            ).strip()

        else:
            continue

        if name:
            names.append(name)

    return names


def _get_medication_ingredients(medication):
    if not isinstance(medication, dict):
        raise TypeError(
            "Each medication must be a dictionary."
        )

    return {
        "active": _get_ingredient_names(
            medication.get("active_ingredients", [])
        ),
        "inactive": _get_ingredient_names(
            medication.get("inactive_ingredients", [])
        )
    }


def generate_ingredient_pairs(
    medication_a,
    medication_b
):
    """
    Generate every cross-medication ingredient pair.

    Active-active: primary
    Active-inactive: secondary
    Inactive-active: secondary
    Inactive-inactive: lower priority
    """
    ingredients_a = _get_medication_ingredients(
        medication_a
    )

    ingredients_b = _get_medication_ingredients(
        medication_b
    )

    categories = [
        (
            "active_active",
            "active",
            "active"
        ),
        (
            "active_inactive",
            "active",
            "inactive"
        ),
        (
            "inactive_active",
            "inactive",
            "active"
        ),
        (
            "inactive_inactive",
            "inactive",
            "inactive"
        )
    ]

    pairs = []

    for category, role_a, role_b in categories:
        for ingredient_a, ingredient_b in product(
            ingredients_a[role_a],
            ingredients_b[role_b]
        ):
            pairs.append({
                "ingredient_a": ingredient_a,
                "ingredient_b": ingredient_b,
                "ingredient_a_role": role_a,
                "ingredient_b_role": role_b,
                "pair_category": category,
                "priority": PAIR_CATEGORIES[category]
            })

    return pairs


def research_ingredient_pair(
    ingredient_a,
    ingredient_b,
    page_size=10
):
    """
    Research one ingredient pair.
    """
    return search_documented_reactions(
        ingredient_a=ingredient_a,
        ingredient_b=ingredient_b,
        page_size=page_size
    )


def run_research(
    medication_a,
    medication_b,
    page_size=10
):
    """
    Run literature research for every cross-medication
    ingredient pair.

    Each pair is searched independently. A failure for
    one pair does not stop the remaining searches.
    """
    pairs = generate_ingredient_pairs(
        medication_a,
        medication_b
    )

    results = []

    for pair in pairs:
        try:
            research = research_ingredient_pair(
                ingredient_a=pair["ingredient_a"],
                ingredient_b=pair["ingredient_b"],
                page_size=page_size
            )

            result = {
                **pair,
                **research
            }

        except Exception as exc:
            result = {
                **pair,
                "articles": [],
                "evidence_records": [],
                "result_count": 0,
                "search_status": "source_unavailable",
                "requires_evidence_review": True,
                "reaction_confirmed": False,
                "error": str(exc)
            }

        results.append(result)

    total_sources = sum(
        result.get("result_count", 0)
        for result in results
    )

    confirmed_pairs = sum(
        result.get("reaction_confirmed") is True
        for result in results
    )

    return {
        "medication_a": medication_a,
        "medication_b": medication_b,

        "pair_count": len(pairs),
        "pairs": results,

        "total_sources": total_sources,
        "experimentally_supported_pairs": confirmed_pairs,

        "research_status": (
            "completed"
            if results
            else "no_ingredient_pairs_to_research"
        ),

        "requires_evidence_review": any(
            result.get(
                "requires_evidence_review",
                True
            )
            for result in results
        ),

        "disclaimer": (
            "Literature search results do not establish "
            "that a reaction occurs between the ingredients. "
            "Experimental evidence requires review."
        )
    }


def run_research_agent(
    medication_a,
    medication_b,
    page_size=10
):
    """
    Alias for the main research workflow.
    """
    return run_research(
        medication_a=medication_a,
        medication_b=medication_b,
        page_size=page_size
    )
