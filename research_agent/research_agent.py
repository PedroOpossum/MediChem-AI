
from itertools import product

from database.database import (
    get_medication_ingredients,
    save_reaction_pair,
    save_research_sources
)

from research_agent.reaction_search import (
    search_documented_reactions
)


PAIR_CATEGORIES = [
    ("active", "active", "active_active"),
    ("active", "inactive", "active_inactive"),
    ("inactive", "active", "inactive_active"),
    ("inactive", "inactive", "inactive_inactive")
]


def investigate_medication_pair(
    medication_a_id,
    medication_b_id
):
    medication_a = get_medication_ingredients(medication_a_id)
    medication_b = get_medication_ingredients(medication_b_id)

    if medication_a is None or medication_b is None:
        raise ValueError("One or both medications were not found.")

    results = []

    ingredients_a = {
        "active": medication_a["active_ingredients"],
        "inactive": medication_a["inactive_ingredients"]
    }

    ingredients_b = {
        "active": medication_b["active_ingredients"],
        "inactive": medication_b["inactive_ingredients"]
    }

    for type_a, type_b, category in PAIR_CATEGORIES:
        group_a = ingredients_a[type_a]
        group_b = ingredients_b[type_b]

        category_result = {
            "category": category,
            "ingredient_pairs": [],
            "pair_count": 0,
            "search_status": "not_evaluated"
        }

        if not group_a or not group_b:
            category_result["search_status"] = (
                "unable_to_evaluate_missing_ingredients"
            )
            results.append(category_result)
            continue

        for ingredient_a, ingredient_b in product(
            group_a, group_b
        ):
            name_a = ingredient_a["ingredient_name"]
            name_b = ingredient_b["ingredient_name"]

            pair_id = save_reaction_pair(
                medication_a_id=medication_a_id,
                medication_b_id=medication_b_id,
                ingredient_a_id=ingredient_a["id"],
                ingredient_b_id=ingredient_b["id"],
                pair_category=category
            )

            try:
                research = search_documented_reactions(
                    name_a,
                    name_b
                )

                save_research_sources(
                    pair_id,
                    research["sources"],
                    research["search_status"]
                )

                pair_result = {
                    "pair_id": pair_id,
                    "ingredient_a": name_a,
                    "ingredient_b": name_b,
                    "search_status": research["search_status"],
                    "source_count": research["result_count"],
                    "sources": research["sources"],
                    "confirmed_reaction": False
                }

            except Exception as exc:
                save_research_sources(
                    pair_id,
                    [],
                    "source_unavailable"
                )

                pair_result = {
                    "pair_id": pair_id,
                    "ingredient_a": name_a,
                    "ingredient_b": name_b,
                    "search_status": "source_unavailable",
                    "error": str(exc),
                    "source_count": 0,
                    "sources": [],
                    "confirmed_reaction": False
                }

            category_result["ingredient_pairs"].append(
                pair_result
            )

        category_result["pair_count"] = len(
            category_result["ingredient_pairs"]
        )

        category_result["search_status"] = "completed"

        results.append(category_result)

    return {
        "medication_a_id": medication_a_id,
        "medication_b_id": medication_b_id,
        "categories": results,
        "all_categories_searched": True,
        "confirmed_reactions": False,
        "overall_status": "research_completed_requires_review"
    }
