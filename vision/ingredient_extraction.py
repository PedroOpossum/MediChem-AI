
import re


ACTIVE_HEADER = re.compile(
    r"^\s*active\s+ingredients?\b",
    re.IGNORECASE
)

INACTIVE_HEADER = re.compile(
    r"^\s*(inactive\s+ingredients?|other\s+ingredients?)\b",
    re.IGNORECASE
)

STOP_HEADERS = re.compile(
    r"^\s*(purpose|uses|warnings|directions|"
    r"other\s+information|questions|dosage|"
    r"storage|keep\s+out\s+of\s+reach|"
    r"do\s+not\s+use)\b",
    re.IGNORECASE
)


def clean_line(line: str) -> str:
    line = re.sub(r"\s+", " ", line)
    return line.strip(" :|-•\t")


def split_ingredients(text: str) -> list:
    """
    OCR fallback only.

    Commas can occur inside complex ingredient names, so
    these results must be reviewed before being treated
    as confirmed ingredient identities.
    """
    parts = re.split(r"[,;]", text)

    return [
        clean_line(part)
        for part in parts
        if clean_line(part)
    ]


def extract_sections(ocr_text: str) -> dict:
    active = []
    inactive = []

    current_section = None

    for raw_line in ocr_text.splitlines():
        line = clean_line(raw_line)

        if not line:
            continue

        if ACTIVE_HEADER.search(line):
            current_section = "active"

            remainder = ACTIVE_HEADER.sub("", line, count=1)
            remainder = clean_line(remainder)

            if remainder:
                active.extend(split_ingredients(remainder))

            continue

        if INACTIVE_HEADER.search(line):
            current_section = "inactive"

            remainder = INACTIVE_HEADER.sub("", line, count=1)
            remainder = clean_line(remainder)

            if remainder:
                inactive.extend(split_ingredients(remainder))

            continue

        if STOP_HEADERS.search(line):
            current_section = None
            continue

        if current_section == "active":
            active.extend(split_ingredients(line))

        elif current_section == "inactive":
            inactive.extend(split_ingredients(line))

    active = list(dict.fromkeys(active))
    inactive = list(dict.fromkeys(inactive))

    return {
        "active_ingredients": [
            {
                "name": name,
                "strength": "",
                "unii": "",
                "source": "OCR",
                "verified": False
            }
            for name in active
        ],
        "inactive_ingredients": [
            {
                "name": name,
                "strength": "",
                "unii": "",
                "source": "OCR",
                "verified": False
            }
            for name in inactive
        ],

        "active_section_found": bool(active),
        "inactive_section_found": bool(inactive),

        # Compatibility with existing tests and modules
        "active_ingredient_section_found": bool(active),
        "inactive_ingredient_section_found": bool(inactive),

        "source": "OCR",
        "requires_user_confirmation": True
    }


def extract_active_ingredients(ocr_text: str) -> dict:
    # Retained for compatibility with existing imports.
    return extract_sections(ocr_text)
