
import pytesseract
from pytesseract import Output

from vision.image_processing import preprocess_image


def extract_text(image_path: str):
    processed_image = preprocess_image(image_path)

    config = "--oem 3 --psm 6"

    text = pytesseract.image_to_string(
        processed_image,
        config=config
    )

    data = pytesseract.image_to_data(
        processed_image,
        output_type=Output.DICT,
        config=config
    )

    confidences = []

    for confidence in data["conf"]:
        try:
            value = float(confidence)

            if value >= 0:
                confidences.append(value)

        except (ValueError, TypeError):
            continue

    average_confidence = (
        round(sum(confidences) / len(confidences), 2)
        if confidences else 0
    )

    return {
        "text": text,
        "ocr_confidence": average_confidence
    }
