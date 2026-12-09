
def classify_evidence(
    documented_matches,
    prediction_available=False
):
    if documented_matches:
        return {
            "classification": "documented_reaction",
            "description": (
                "A potentially relevant documented reaction "
                "was found. Exact reactant and product matching "
                "must still be verified."
            )
        }

    if prediction_available:
        return {
            "classification": "unverified_prediction",
            "description": (
                "A candidate product was generated, "
                "but its formation has not been established."
            )
        }

    return {
        "classification": "no_suitable_match",
        "description": (
            "No suitable documented reaction or "
            "candidate prediction is currently available."
        )
    }
