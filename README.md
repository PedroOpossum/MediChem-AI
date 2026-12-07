# MediChem AI

MediChem AI identifies active ingredients from medication packaging and investigates potential chemical reactions between them. Using AI, chemical databases, and scientific literature, it searches for documented reactions and predicts possible new molecular compounds.

## Features

- **Medication Identification:** Extracts active ingredients from medication packaging using computer vision and OCR.
- **Chemical Information Retrieval:** Retrieves molecular structures and chemical information from chemical databases.
- **Reaction Research:** Searches scientific literature and reaction databases for documented chemical reactions.
- **Reaction Prediction:** Uses Chemformer to generate potential reaction products.
- **Molecular Validation:** Uses RDKit to validate molecular structures and analyze chemical properties.
- **Evidence Assessment:** Uses an LLM-powered research agent to extract and evaluate scientific evidence.

## Technologies

- Python
- FastAPI
- YOLO
- OpenCV
- Tesseract OCR
- PubChem
- RDKit
- Chemformer
- LLM
- SQLite

## Project Structure

```text
medication_ai/
├── main.py
├── requirements.txt
├── research_agent/
├── chemistry/
├── database/
└── tests/
```

## Development Status

MediChem AI is currently under development. Components will be implemented and tested incrementally, beginning with chemical information retrieval and documented reaction research.

## Disclaimer

MediChem AI is an experimental chemical research application. AI-generated reaction predictions do not establish that a reaction will occur or that a predicted product can be experimentally produced. Results require appropriate scientific validation.

This application is not intended to provide medical advice, medication interaction assessments, or recommendations about combining or consuming medications.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
