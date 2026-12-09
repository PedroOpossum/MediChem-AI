
from rdkit import Chem
from rdkit.Chem import Descriptors
from rdkit.Chem import rdMolDescriptors


def validate_smiles(smiles: str):
    molecule = Chem.MolFromSmiles(smiles)

    if molecule is None:
        return {
            "valid": False,
            "message": "Invalid molecular structure."
        }

    return {
        "valid": True,
        "message": "SMILES successfully parsed and sanitized.",
        "canonical_smiles": Chem.MolToSmiles(molecule),
        "molecular_formula": (
            rdMolDescriptors.CalcMolFormula(molecule)
        ),
        "molecular_weight": round(
            Descriptors.MolWt(molecule), 4
        ),
        "atom_count": molecule.GetNumAtoms(),
        "bond_count": molecule.GetNumBonds()
    }
