
import requests
from urllib.parse import quote

PUBCHEM_URL = (
    "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
)


def get_compound(name: str):
    encoded_name = quote(name, safe="")

    url = (
        f"{PUBCHEM_URL}/compound/name/"
        f"{encoded_name}/property/"
        "MolecularFormula,MolecularWeight,"
        "CanonicalSMILES,IsomericSMILES/JSON"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        properties = response.json()["PropertyTable"]["Properties"]

        if not properties:
            return None

        compound = properties[0]

        return {
            "name": name,
            "pubchem_cid": compound.get("CID"),
            "molecular_formula": compound.get("MolecularFormula"),
            "molecular_weight": compound.get("MolecularWeight"),
            "canonical_smiles": compound.get("ConnectivitySMILES"),
            "isomeric_smiles": compound.get("SMILES")
        }

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            return None
        raise

    except requests.RequestException as error:
        raise RuntimeError(
            f"PubChem request failed: {error}"
        ) from error

