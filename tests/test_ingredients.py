
from vision.ingredient_extraction import extract_sections


def test_extract_active_ingredient_section():
    text = """
    Active ingredient:
    Acetaminophen 500 mg

    Purpose:
    Pain reliever

    Inactive ingredients:
    Cellulose, starch
    """

    result = extract_sections(text)

    assert result["active_ingredient_section_found"] is True
    assert result["inactive_ingredient_section_found"] is True

    assert len(result["active_ingredients"]) > 0
    assert len(result["inactive_ingredients"]) > 0


def test_extract_missing_active_section():
    text = """
    Inactive ingredients:
    Cellulose, starch
    """

    result = extract_sections(text)

    assert result["active_ingredient_section_found"] is False
    assert result["requires_user_confirmation"] is True


def test_extract_missing_inactive_section():
    text = """
    Active ingredient:
    Acetaminophen 500 mg
    """

    result = extract_sections(text)

    assert result["active_ingredient_section_found"] is True
    assert result["inactive_ingredient_section_found"] is False


def test_empty_ocr_text():
    result = extract_sections("")

    assert result["active_ingredients"] == []
    assert result["inactive_ingredients"] == []
    assert result["requires_user_confirmation"] is True


def test_ingredient_categories_are_separate():
    text = """
    Active ingredient:
    Ibuprofen 200 mg

    Inactive ingredients:
    Corn starch, cellulose
    """

    result = extract_sections(text)

    active = result["active_ingredients"]
    inactive = result["inactive_ingredients"]

    assert active is not inactive
    assert result["active_ingredient_section_found"] is True
    assert result["inactive_ingredient_section_found"] is True
