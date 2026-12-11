
from research_agent.evidence_extractor import (
    extract_publication_evidence,
    extract_evidence_from_results
)


def test_extract_publication_evidence():
    publication = {
        "title": "Example Chemical Study",
        "abstract": (
            "This study investigated the chemical properties "
            "of two example compounds."
        ),
        "doi": "10.0000/example"
    }

    result = extract_publication_evidence(publication)

    assert result["title"] == "Example Chemical Study"
    assert result["doi"] == "10.0000/example"


def test_publication_does_not_automatically_confirm_reaction():
    publication = {
        "title": "Example Chemical Study",
        "abstract": (
            "This publication discusses two chemical compounds."
        ),
        "doi": "10.0000/example"
    }

    result = extract_publication_evidence(publication)

    assert result["reaction_confirmed"] is False


def test_missing_abstract_requires_review():
    publication = {
        "title": "Example Chemical Study",
        "abstract": None,
        "doi": "10.0000/example"
    }

    result = extract_publication_evidence(publication)

    assert result["manual_review_required"] is True


def test_extract_evidence_from_results():
    results = [
        {
            "title": "Publication One",
            "abstract": "Example abstract one.",
            "doi": "10.0000/one"
        },
        {
            "title": "Publication Two",
            "abstract": "Example abstract two.",
            "doi": "10.0000/two"
        }
    ]

    extracted = extract_evidence_from_results(results)

    assert len(extracted) == 2

    for publication in extracted:
        assert publication["reaction_confirmed"] is False


def test_no_results_returns_empty_list():
    result = extract_evidence_from_results([])

    assert result == []
