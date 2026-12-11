
import pytest

from research_agent.dailymed_retrieval import (
    search_dailymed,
    search_spls,
    get_spl,
    extract_ingredients,
    retrieve_medication,
    DailyMedError
)


class MockResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self.data


def test_search_dailymed_success(monkeypatch):
    def mock_request(url, params=None):
        return MockResponse({
            "data": [
                {
                    "drug_name": "ACETAMINOPHEN",
                    "name_type": "G"
                }
            ]
        })

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval._request_json",
        mock_request
    )

    result = search_dailymed("Acetaminophen")

    assert result["status"] == "success"
    assert result["result_count"] == 1
    assert result["matches"][0]["drug_name"] == "ACETAMINOPHEN"


def test_search_dailymed_no_match(monkeypatch):
    def mock_request(url, params=None):
        return MockResponse({"data": []})

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval._request_json",
        mock_request
    )

    result = search_dailymed("Unknown Medication")

    assert result["status"] == "no_match"
    assert result["result_count"] == 0


def test_search_dailymed_empty_query():
    result = search_dailymed("")

    assert result["status"] == "invalid_query"


def test_search_spls_success(monkeypatch):
    def mock_request(url, params=None):
        return MockResponse({
            "data": [
                {
                    "setid": "example-set-id",
                    "title": "Example Medication",
                    "drug_name": "Example Medication",
                    "labeler": "Example Manufacturer"
                }
            ]
        })

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval._request_json",
        mock_request
    )

    result = search_spls("Example Medication")

    assert result["status"] == "success"
    assert result["matches"][0]["setid"] == "example-set-id"


def test_get_spl_success(monkeypatch):
    def mock_request(url, params=None):
        return MockResponse({
            "data": [
                {
                    "setid": "example-set-id",
                    "title": "Example Medication"
                }
            ]
        })

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval._request_json",
        mock_request
    )

    result = get_spl("example-set-id")

    assert result["status"] == "success"
    assert result["label"]["setid"] == "example-set-id"


def test_get_spl_rejects_empty_setid():
    result = get_spl("")

    assert result["status"] == "invalid_setid"


def test_extract_ingredients():
    label = {
        "sections": [
            {
                "title": "Active ingredients",
                "text": "Acetaminophen 500 mg"
            },
            {
                "title": "Inactive ingredients",
                "text": "Cellulose, starch"
            }
        ]
    }

    result = extract_ingredients(label)

    assert result["active_section_found"] is True
    assert result["inactive_section_found"] is True
    assert len(result["active_ingredients"]) > 0
    assert len(result["inactive_ingredients"]) > 0
    assert result["requires_user_confirmation"] is True


def test_retrieve_medication(monkeypatch):
    def mock_search(drug_name, limit=10):
        return {
            "query": drug_name,
            "result_count": 1,
            "matches": [
                {
                    "setid": "example-set-id",
                    "title": "Example Medication"
                }
            ],
            "status": "success"
        }

    def mock_get_spl(setid):
        return {
            "status": "success",
            "setid": setid,
            "label": {
                "sections": [
                    {
                        "title": "Active ingredient",
                        "text": "Acetaminophen 500 mg"
                    }
                ]
            }
        }

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval.search_spls",
        mock_search
    )

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval.get_spl",
        mock_get_spl
    )

    result = retrieve_medication("Example Medication")

    assert result["status"] == "success"
    assert result["result_count"] == 1
    assert result["requires_user_confirmation"] is True


def test_dailymed_connection_error(monkeypatch):
    def mock_request(url, params=None):
        raise DailyMedError("Connection failed")

    monkeypatch.setattr(
        "research_agent.dailymed_retrieval._request_json",
        mock_request
    )

    result = search_dailymed("Acetaminophen")

    assert result["status"] == "source_unavailable"
