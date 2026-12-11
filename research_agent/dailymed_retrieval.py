
import re
import requests
from typing import Any, Dict, List, Optional


BASE_URL = "https://dailymed.nlm.nih.gov/dailymed/services/v2"

TIMEOUT = 20

HEADERS = {
    "User-Agent": "MediChem-AI/0.1.0"
}


class DailyMedError(Exception):
    """Raised when a DailyMed request cannot be completed."""


def _request_json(url: str, params: Optional[dict] = None) -> Dict[str, Any]:
    """Send a GET request and return its JSON response."""

    try:
        response = requests.get(
            url,
            params=params,
            headers=HEADERS,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as exc:
        raise DailyMedError(
            "Unable to connect to DailyMed."
        ) from exc

    except ValueError as exc:
        raise DailyMedError(
            "DailyMed returned an invalid JSON response."
        ) from exc


def _normalize_name(name: str) -> str:
    """Normalize a medication name for comparison."""

    return re.sub(
        r"\s+",
        " ",
        name.strip().lower()
    )


def _extract_records(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract records from a DailyMed API response."""

    records = data.get("data", [])

    if isinstance(records, list):
        return records

    if isinstance(records, dict):
        return [records]

    return []


def search_dailymed(
    drug_name: str,
    limit: int = 10
) -> Dict[str, Any]:
    """
    Search DailyMed for a medication name.

    Returns candidate SPL records. A candidate is not automatically
    considered an exact product match.
    """

    if not drug_name or not drug_name.strip():
        return {
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "status": "invalid_query"
        }

    limit = max(1, min(limit, 100))

    url = f"{BASE_URL}/drugnames.json"

    try:
        response = _request_json(
            url,
            params={
                "drug_name": drug_name.strip(),
                "name_type": "both",
                "pagesize": limit
            }
        )

        records = _extract_records(response)

        matches = []

        for record in records:
            name = record.get("drug_name")

            if not name:
                continue

            matches.append({
                "drug_name": name,
                "name_type": record.get("name_type"),
                "source": "DailyMed"
            })

        return {
            "query": drug_name,
            "result_count": len(matches),
            "matches": matches,
            "status": "success" if matches else "no_match"
        }

    except DailyMedError as exc:
        return {
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "status": "source_unavailable",
            "error": str(exc)
        }


def search_spls(
    drug_name: str,
    limit: int = 10
) -> Dict[str, Any]:
    """Search for Structured Product Labels associated with a drug."""

    if not drug_name or not drug_name.strip():
        return {
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "status": "invalid_query"
        }

    limit = max(1, min(limit, 100))

    url = f"{BASE_URL}/spls.json"

    try:
        response = _request_json(
            url,
            params={
                "drug_name": drug_name.strip(),
                "name_type": "both",
                "pagesize": limit
            }
        )

        records = _extract_records(response)

        matches = []

        for record in records:
            matches.append({
                "setid": record.get("setid"),
                "title": record.get("title"),
                "drug_name": record.get("drug_name"),
                "labeler": record.get("labeler"),
                "published_date": record.get("published_date"),
                "spl_version": record.get("spl_version"),
                "source": "DailyMed"
            })

        return {
            "query": drug_name,
            "result_count": len(matches),
            "matches": matches,
            "status": "success" if matches else "no_match"
        }

    except DailyMedError as exc:
        return {
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "status": "source_unavailable",
            "error": str(exc)
        }


def get_spl(setid: str) -> Dict[str, Any]:
    """Retrieve a specific Structured Product Label."""

    if not setid or not setid.strip():
        return {
            "status": "invalid_setid",
            "label": None
        }

    url = f"{BASE_URL}/spls/{setid.strip()}.json"

    try:
        response = _request_json(url)

        records = _extract_records(response)

        if records:
            label = records[0]
        else:
            label = response

        return {
            "status": "success",
            "setid": setid,
            "label": label
        }

    except DailyMedError as exc:
        return {
            "status": "source_unavailable",
            "setid": setid,
            "label": None,
            "error": str(exc)
        }


def _flatten_text(value: Any) -> List[str]:
    """Recursively collect text values from a JSON structure."""

    results = []

    if isinstance(value, str):
        results.append(value)

    elif isinstance(value, list):
        for item in value:
            results.extend(_flatten_text(item))

    elif isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in {
                "text",
                "title",
                "name",
                "content",
                "value"
            }:
                results.extend(_flatten_text(item))
            elif isinstance(item, (dict, list)):
                results.extend(_flatten_text(item))

    return results


def extract_ingredients(label: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract recognizable active and inactive ingredient sections.

    This is a conservative text-based extraction. It does not guarantee
    that every ingredient in a label has been identified.
    """

    text_values = _flatten_text(label)

    active_ingredients = []
    inactive_ingredients = []

    active_found = False
    inactive_found = False

    for text in text_values:
        normalized = re.sub(r"\s+", " ", text).strip()

        if not normalized:
            continue

        lowered = normalized.lower()

        if "active ingredient" in lowered:
            active_found = True
            active_ingredients.append(normalized)

        elif "inactive ingredient" in lowered:
            inactive_found = True
            inactive_ingredients.append(normalized)

    return {
        "active_ingredients": active_ingredients,
        "inactive_ingredients": inactive_ingredients,
        "active_section_found": active_found,
        "inactive_section_found": inactive_found,
        "requires_user_confirmation": True
    }


def retrieve_medication(
    drug_name: str,
    ndc: Optional[str] = None
) -> Dict[str, Any]:
    """
    Search DailyMed and retrieve candidate medication labels.

    If an NDC is supplied, it is retained for matching information.
    The function does not assume that a name-only match is exact.
    """

    search_result = search_spls(drug_name)

    if search_result["status"] != "success":
        return {
            "drug_name": drug_name,
            "ndc": ndc,
            "status": search_result["status"],
            "matches": [],
            "requires_user_confirmation": True
        }

    results = []

    for match in search_result["matches"]:
        setid = match.get("setid")

        if not setid:
            continue

        label_result = get_spl(setid)

        if label_result["status"] != "success":
            continue

        label = label_result["label"]

        ingredient_result = extract_ingredients(label)

        results.append({
            "setid": setid,
            "product": match,
            "ingredients": ingredient_result,
            "label": label
        })

    return {
        "drug_name": drug_name,
        "ndc": ndc,
        "result_count": len(results),
        "matches": results,
        "status": "success" if results else "no_usable_label",
        "requires_user_confirmation": True
    }
