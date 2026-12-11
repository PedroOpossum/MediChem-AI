
import xml.etree.ElementTree as ET

import requests


DAILYMED_BASE_URL = (
    "https://dailymed.nlm.nih.gov/dailymed/services/v2"
)

REQUEST_TIMEOUT = 30


class DailyMedError(Exception):
    """Raised when a DailyMed request or response fails."""


def _request_json(endpoint, params=None):
    url = f"{DAILYMED_BASE_URL}/{endpoint.lstrip('/')}"

    try:
        response = requests.get(
            url,
            params=params or {},
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as exc:
        raise DailyMedError(
            f"DailyMed request failed: {exc}"
        ) from exc

    except ValueError as exc:
        raise DailyMedError(
            "DailyMed returned invalid JSON."
        ) from exc


def _extract_records(payload):
    """
    Extract records from either a dictionary or
    a requests-style response object.
    """

    # Support mocked response objects and requests responses.
    if hasattr(payload, "json") and callable(payload.json):
        try:
            payload = payload.json()
        except ValueError:
            return []

    if not isinstance(payload, dict):
        return []

    data = payload.get("data", [])

    if isinstance(data, list):
        return data

    return []


def _search_result(query, matches=None, status="success"):
    matches = matches or []

    return {
        "query": query,
        "status": status,
        "result_count": len(matches),
        "matches": matches
    }


def search_dailymed(drug_name, limit=10):
    """Search DailyMed drug names."""

    if not isinstance(drug_name, str) or not drug_name.strip():
        return _search_result(
            drug_name,
            status="invalid_query"
        )

    try:
        payload = _request_json(
            "drugnames.json",
            {
                "drug_name": drug_name.strip(),
                "name_type": "both",
                "pagesize": max(1, min(int(limit), 100))
            }
        )

    except DailyMedError:
        return _search_result(
            drug_name,
            status="source_unavailable"
        )

    matches = _extract_records(payload)

    return _search_result(
        drug_name,
        matches,
        "success" if matches else "no_match"
    )


def search_spls(drug_name, limit=10, ndc=None):
    """Search DailyMed Structured Product Labels."""

    if not isinstance(drug_name, str) or not drug_name.strip():
        return _search_result(
            drug_name,
            status="invalid_query"
        )

    params = {
        "drug_name": drug_name.strip(),
        "name_type": "both",
        "pagesize": max(1, min(int(limit), 100))
    }

    if ndc:
        params["ndc"] = ndc.strip()

    try:
        payload = _request_json("spls.json", params)

    except DailyMedError:
        return _search_result(
            drug_name,
            status="source_unavailable"
        )

    matches = _extract_records(payload)

    return _search_result(
        drug_name,
        matches,
        "success" if matches else "no_match"
    )


def get_spl(setid):
    """Retrieve a DailyMed SPL record."""

    if not isinstance(setid, str) or not setid.strip():
        return {
            "status": "invalid_setid",
            "setid": setid,
            "label": None
        }

    try:
        payload = _request_json(
            f"spls/{setid.strip()}.json"
        )

    except DailyMedError:
        return {
            "status": "source_unavailable",
            "setid": setid,
            "label": None
        }

    records = _extract_records(payload)

    if not records:
        return {
            "status": "no_match",
            "setid": setid,
            "label": None
        }

    return {
        "status": "success",
        "setid": setid,
        "label": records[0]
    }


def _local_name(tag):
    return tag.split("}")[-1].lower()


def _element_text(element):
    return " ".join(
        value.strip()
        for value in element.itertext()
        if value and value.strip()
    )


def extract_ingredients(label):
    """
    Extract active and inactive ingredient section text.

    Supports dictionary-based records and SPL XML.
    Ingredient identification remains subject to review.
    """

    active = []
    inactive = []

    if isinstance(label, dict):
        sections = label.get("sections", [])

        for section in sections:
            title = str(section.get("title", "")).lower()
            content = section.get("text", "")

            if not content:
                continue

            if "inactive ingredient" in title:
                inactive.append(content)

            elif "active ingredient" in title:
                active.append(content)

    elif isinstance(label, str):
        try:
            label = ET.fromstring(label)
        except ET.ParseError:
            return {
                "active_ingredients": [],
                "inactive_ingredients": [],
                "active_section_found": False,
                "inactive_section_found": False,
                "requires_user_confirmation": True
            }

    if isinstance(label, ET.Element):
        for section in label.iter():
            if _local_name(section.tag) != "section":
                continue

            titles = [
                _element_text(child)
                for child in section
                if _local_name(child.tag) == "title"
            ]

            title = " ".join(titles).lower()
            content = _element_text(section)

            if "inactive ingredient" in title:
                inactive.append(content)

            elif "active ingredient" in title:
                active.append(content)

    return {
        "active_ingredients": active,
        "inactive_ingredients": inactive,
        "active_section_found": bool(active),
        "inactive_section_found": bool(inactive),
        "requires_user_confirmation": True
    }


def retrieve_medication(drug_name, ndc=None, limit=10):
    """Retrieve candidate medication labels and ingredient data."""

    if not isinstance(drug_name, str) or not drug_name.strip():
        return {
            "status": "invalid_query",
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "requires_user_confirmation": True
        }

    search_result = search_spls(
        drug_name,
        limit=limit
    )

    if search_result["status"] != "success":
        return {
            "status": search_result["status"],
            "query": drug_name,
            "result_count": 0,
            "matches": [],
            "requires_user_confirmation": True
        }

    results = []

    for candidate in search_result["matches"]:
        setid = candidate.get("setid")

        if not setid:
            continue

        label_result = get_spl(setid)

        ingredient_result = None

        if label_result["status"] == "success":
            ingredient_result = extract_ingredients(
                label_result["label"]
            )

        results.append({
            "setid": setid,
            "title": candidate.get("title"),
            "label": label_result.get("label"),
            "ingredients": ingredient_result,
            "match_status": "candidate_requires_confirmation"
        })

    return {
        "status": "success" if results else "no_match",
        "query": drug_name,
        "result_count": len(results),
        "matches": results,
        "requires_user_confirmation": True
    }


def retrieve_label_ingredients(setid):
    """Retrieve ingredient sections from a selected SPL."""

    label_result = get_spl(setid)

    if label_result["status"] != "success":
        return {
            "status": label_result["status"],
            "setid": setid,
            "ingredients": None,
            "requires_user_confirmation": True
        }

    return {
        "status": "success",
        "setid": setid,
        "ingredients": extract_ingredients(
            label_result["label"]
        ),
        "requires_user_confirmation": True
    }
