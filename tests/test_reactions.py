
import pytest

from chemistry.reaction_prediction import (
    predict_reaction,
    validate_reactants,
    ChemformerUnavailableError
)

from research_agent.reaction_search import (
    search_documented_reactions
)


def test_validate_reactants():
    reactants = ["CCO", "O"]

    result = validate_reactants(reactants)

    assert result == ["CCO", "O"]


def test_validate_reactants_requires_two():
    with pytest.raises(ValueError):
        validate_reactants(["CCO"])


def test_validate_reactants_rejects_empty_values():
    with pytest.raises(ValueError):
        validate_reactants(["CCO", ""])


def test_prediction_requires_configured_model():
    with pytest.raises(ChemformerUnavailableError):
        predict_reaction(["CCO", "O"])


def test_prediction_with_mock_model():
    def mock_predictor(reactants):
        assert reactants == ["CCO", "O"]
        return ["CC=O"]

    result = predict_reaction(
        ["CCO", "O"],
        predictor=mock_predictor
    )

    assert result["prediction_status"] == "success"
    assert result["candidate_count"] == 1
    assert result["evidence_type"] == "computational"
    assert result["experimental_confirmation"] is None


def test_prediction_does_not_claim_experimental_confirmation():
    def mock_predictor(reactants):
        return ["CC=O"]

    result = predict_reaction(
        ["CCO", "O"],
        predictor=mock_predictor
    )

    candidate = result["candidates"][0]

    assert candidate["experimental_confirmation"] is None
    assert candidate["reaction_confirmed"] is False


def test_documented_reaction_search_returns_review_status(monkeypatch):
    def mock_search(ingredient_a, ingredient_b):
        return {
            "query": f"{ingredient_a} AND {ingredient_b}",
            "result_count": 1,
            "results": [
                {
                    "title": "Example publication",
                    "abstract": "Example abstract"
                }
            ],
            "status": "success"
        }

    monkeypatch.setattr(
        "research_agent.reaction_search.search_literature",
        mock_search
    )

    result = search_documented_reactions(
        "Ingredient A",
        "Ingredient B"
    )

    assert result["result_count"] == 1
    assert result["requires_evidence_review"] is True
