
# MediChem AI

MediChem AI identifies active ingredients from medication packaging and investigates potential chemical reactions between ingredients from different medications. Using OCR, chemical databases, and scientific literature, it searches for documented reactions and predicts possible new molecular compounds.

## **Features**

- **Medication Identification:** Extracts medication information from OTC medication boxes and prescription bottles using OpenCV and Tesseract OCR.
- **Ingredient Retrieval:** Uses DailyMed to retrieve medication labeling information, including active and inactive ingredients, when a matching record is available.
- **Chemical Information Retrieval:** Retrieves molecular structures and chemical information from databases such as PubChem.
- **Reaction Research:** Searches scientific literature and reaction databases for documented chemical reactions.
- **Reaction Prediction:** Uses Chemformer to generate potential reaction products.
- **Molecular Validation:** Uses RDKit to validate molecular structures and analyze chemical properties.
- **Evidence Assessment:** Uses an LLM-powered research agent to extract and evaluate scientific evidence.
- **Temporary Image Storage:** Stores uploaded medication images temporarily and automatically deletes them after 10 minutes to reduce unnecessary image retention.

## **Technologies**

- Python
- FastAPI
- OpenCV
- Tesseract OCR
- DailyMed
- PubChem
- RDKit
- Chemformer
- LLM
- SQLite

## **Project Structure**

```text
MediChem-AI/
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
├── vision/
│   ├── __init__.py
│   ├── image_processing.py
│   ├── ocr.py
│   └── ingredient_extraction.py
├── research_agent/
│   ├── __init__.py
│   ├── dailymed_retrieval.py
│   ├── literature_search.py
│   ├── evidence_extractor.py
│   ├── evidence_validator.py
│   ├── reaction_search.py
│   └── research_agent.py
├── chemistry/
│   ├── __init__.py
│   ├── chemical_retrieval.py
│   ├── molecular_validation.py
│   └── reaction_prediction.py
├── database/
│   ├── __init__.py
│   └── database.py
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── storage/
│   ├── __init__.py
│   ├── image_cleanup.py
│   └── scheduler.py
├── tests/
│   ├── __init__.py
│   ├── test_reactions.py
│   ├── test_ingredients.py
│   ├── test_dailymed.py
│   └── test_evidence.py
└── uploads/
```

## **Development Status**

MediChem AI is currently under development. Initial development focuses on identifying medications from packaging using OCR and retrieving their ingredients.

The initial version will support OTC medication boxes and prescription medication bottles through image processing and OCR.

Future development may incorporate YOLO object detection to support individual pill recognition. This would allow users to submit images of loose pills in addition to medication packaging, expanding the application's medication identification capabilities.

## **Disclaimer**

MediChem AI is an experimental chemical research application. AI-generated reaction predictions do not establish that a reaction will occur or that a predicted product can be experimentally produced. Results require appropriate scientific validation.

A valid molecular structure does not independently establish that a reaction between two ingredients has occurred. Documented experimental evidence and reaction conditions are important when evaluating potential reactions.

This application is not intended to provide medical advice, medication interaction assessments, or recommendations about combining or consuming medications.

## **License**

This project is licensed under the MIT License. See the `LICENSE` file for details.
