
from typing import Any, Callable, Dict, List, Optional


class ChemformerUnavailableError(Exception):
    """Raised when Chemformer is not configured."""


class ReactionPredictionError(Exception):
    """Raised when reaction prediction fails."""


def validate_reactants(reactants: List[str]) -> List[str]:
    """Validate the input list of reactant SMILES."""

    if not isinstance(reactants, list) or len(reactants) < 2:
        raise ValueError(
            "At least two reactant SMILES strings are required."
        )

    validated = []

    for smiles in reactants:
        if not isinstance(smiles, str) or not smiles.strip():
            raise ValueError(
                "Every reactant must contain a non-empty SMILES string."
            )

        validated.append(smiles.strip())

    return validated


def validate_product_smiles(smiles: str) -> Dict[str, Any]:
    """
    Validate product SMILES syntax using RDKit.

    A valid structure does not prove that the reaction occurs.
    """

    try:
        from rdkit import Chem

    except ImportError:
        return {
            "valid": None,
            "smiles": smiles,
            "status": "rdkit_unavailable"
        }

    molecule = Chem.MolFromSmiles(smiles)

    if molecule is None:
        return {
            "valid": False,
            "smiles": smiles,
            "status": "invalid_smiles"
        }

    return {
        "valid": True,
        "smiles": Chem.MolToSmiles(molecule),
        "status": "valid_structure"
    }


def predict_reaction(
    reactants: List[str],
    predictor: Optional[Callable] = None
) -> Dict[str, Any]:
    """
    Generate candidate products using a configured Chemformer predictor.

    The predictor must accept a list of reactant SMILES and return
    candidate product SMILES strings.

    A model adapter can be supplied once the selected Chemformer
    checkpoint and inference API are configured.
    """

    reactants = validate_reactants(reactants)

    if predictor is None:
        raise ChemformerUnavailableError(
            "Chemformer is not configured. Supply a model predictor."
        )

    try:
        predictions = predictor(reactants)

    except Exception as exc:
        raise ReactionPredictionError(
            "Chemformer prediction failed."
        ) from exc

    if isinstance(predictions, str):
        predictions = [predictions]

    if not isinstance(predictions, list):
        raise ReactionPredictionError(
            "The predictor must return a list of product SMILES."
        )

    candidates = []

    for prediction in predictions:
        if not isinstance(prediction, str) or not prediction.strip():
            continue

        validation = validate_product_smiles(prediction.strip())

        candidates.append({
            "product_smiles": prediction.strip(),
            "structure_validation": validation,
            "evidence_type": "computational",
            "experimental_confirmation": None,
            "reaction_confirmed": False
        })

    return {
        "reactants": reactants,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "prediction_status": (
            "success" if candidates else "no_candidates"
        ),
        "evidence_type": "computational",
        "experimental_confirmation": None,
        "limitations": [
            "Predicted products are computational candidates.",
            "Valid SMILES do not prove that a reaction occurs.",
            "Reaction conditions must be independently established.",
            "Experimental validation is required."
        ]
    }


def predict_reactions(
    reactants: List[str],
    predictor: Optional[Callable] = None
) -> Dict[str, Any]:
    """Compatibility wrapper for plural prediction calls."""

    return predict_reaction(
        reactants=reactants,
        predictor=predictor
    )
