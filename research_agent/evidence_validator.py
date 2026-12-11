
from copy import deepcopy


def validate_evidence_record(record):
    """
    Validate the completeness of an evidence record.

    This function does not independently determine whether
    a chemical reaction occurred. Human review is required.
    """
    if not isinstance(record, dict):
        raise TypeError(
            "Evidence record must be a dictionary."
        )

    validated = deepcopy(record)

    reactants = validated.get("reactants") or []
    products = validated.get("products") or []
    supporting_text = (
        validated.get("supporting_text") or []
    )

    human_reviewed = (
        validated.get("human_reviewed") is True
    )

    experimental_confirmation = (
        validated.get("experimental_confirmation") is True
    )

    reasons = []

    if not validated.get("title"):
        reasons.append("Publication title is missing.")

    if not validated.get("abstract"):
        reasons.append("Publication abstract is missing.")

    if not reactants:
        reasons.append(
            "Specific reactants have not been identified."
        )

    if not products:
        reasons.append(
            "Specific reaction products have not been identified."
        )

    if not supporting_text:
        reasons.append(
            "Supporting experimental text is missing."
        )

    if not human_reviewed:
        reasons.append(
            "Human evidence review has not been completed."
        )

    if not experimental_confirmation:
        reasons.append(
            "Experimental confirmation has not been established."
        )

    can_confirm = (
        human_reviewed
        and experimental_confirmation
        and bool(reactants)
        and bool(products)
        and bool(supporting_text)
    )

    if can_confirm:
        validated["reaction_confirmed"] = True
        validated["evidence_type"] = "experimental"
        validated["evidence_status"] = (
            "experimentally_supported"
        )
        validated["manual_review_required"] = False
        validated["review_reasons"] = []

    else:
        validated["reaction_confirmed"] = False
        validated["evidence_type"] = "unreviewed"
        validated["evidence_status"] = "requires_review"
        validated["manual_review_required"] = True
        validated["review_reasons"] = reasons

    return validated


def validate_evidence_records(records):
    """
    Validate a list of evidence records.
    """
    if records is None:
        return []

    if not isinstance(records, list):
        raise TypeError(
            "records must be a list."
        )

    return [
        validate_evidence_record(record)
        for record in records
    ]


def summarize_evidence(records):
    """
    Produce counts of evidence statuses.
    """
    records = records or []

    confirmed = sum(
        record.get("reaction_confirmed") is True
        for record in records
    )

    review_required = sum(
        record.get("manual_review_required") is True
        for record in records
    )

    return {
        "total_sources": len(records),
        "experimentally_supported": confirmed,
        "requires_review": review_required,
        "no_automatic_confirmation": True
    }
