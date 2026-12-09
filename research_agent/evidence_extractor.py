
def create_evidence_record():
    """
    Standard structure for evidence extracted
    from a scientific publication.
    """

    return {
        "source_title": None,
        "doi": None,
        "reactants": [],
        "products": [],
        "reaction_conditions": {
            "temperature": None,
            "solvent": None,
            "catalyst": None,
            "pH": None,
            "reaction_time": None
        },
        "experimental_confirmation": None,
        "evidence_type": "unreviewed",
        "supporting_text": None
    }
