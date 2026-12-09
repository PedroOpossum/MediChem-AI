
from chemistry.molecular_validation import validate_smiles
from research_agent.evidence_validator import classify_evidence


def test_valid_smiles():
    result = validate_smiles("CCO")

    assert result["valid"] is True
    assert result["molecular_formula"] == "C2H6O"


def test_invalid_smiles():
    result = validate_smiles("not_a_smiles")

    assert result["valid"] is False


def test_documented_reaction_classification():
    result = classify_evidence(
        documented_matches=[{"product": "example"}]
    )

    assert result["classification"] == "documented_reaction"


def test_unverified_prediction_classification():
    result = classify_evidence(
        documented_matches=[],
        prediction_available=True
    )

    assert result["classification"] == "unverified_prediction"


def test_no_suitable_match():
    result = classify_evidence(
        documented_matches=[],
        prediction_available=False
    )

    assert result["classification"] == "no_suitable_match"
