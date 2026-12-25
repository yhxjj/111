"""Check the locked environment using only generated inputs and optional public KEGG data."""
import argparse
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import pyopenms as oms
from lxml import etree
from matchms.importing import load_from_mgf
from matchms.similarity import CosineGreedy
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from scipy.stats import hypergeom


def check_spectra(out):
    # Round-trip an artificial spectrum through mzML, then compare it with
    # known positive and negative controls loaded from an MGF file.
    mz = np.array([75., 100., 150., 180., 210.])
    intensity = np.array([10., 30., 100., 40., 20.], dtype=np.float32)
    spectrum = oms.MSSpectrum()
    spectrum.setMSLevel(2)
    spectrum.setRT(15.0)
    spectrum.setNativeID("scan=1")
    precursor = oms.Precursor()
    precursor.setMZ(300.0)
    spectrum.setPrecursors([precursor])
    spectrum.set_peaks((mz, intensity))
    exp = oms.MSExperiment()
    exp.addSpectrum(spectrum)
    path = str(out / "SIMULATED.mzML")
    oms.MzMLFile().store(path, exp)
    restored = oms.MSExperiment()
    oms.MzMLFile().load(path, restored)
    assert restored.size() == 1
    scan = restored.getSpectrum(0)
    assert scan.getMSLevel() == 2 and scan.getRT() == 15
    assert scan.getPrecursors()[0].getMZ() == 300
    x, y = scan.get_peaks()
    np.testing.assert_allclose(x, mz)
    np.testing.assert_allclose(y, intensity)

    mgf = out / "SIMULATED.mgf"
    with mgf.open("w") as f:
        for title, shift in [("QUERY", 0), ("POS", .005), ("NEG", 2)]:
            print(f"BEGIN IONS\nTITLE=SIMULATED_{title}\nPEPMASS=300\nCHARGE=1+", file=f)
            for mass, abundance in zip(x, y, strict=True):
                print(mass + shift, abundance, file=f)
            print("END IONS", file=f)
    query, pos, neg = load_from_mgf(str(mgf))
    scorer = CosineGreedy(tolerance=.01, noise_cutoff=0)
    hit, miss = scorer.pair(query, pos), scorer.pair(query, neg)
    assert int(hit["matches"]) == 5 and int(miss["matches"]) == 0
    np.testing.assert_allclose([hit["score"], miss["score"]], [1., 0.], atol=1e-7)
    return {"positive": float(hit["score"]), "negative": float(miss["score"]),
            "matched_peaks": int(hit["matches"]), "tolerance_Da": .01}


def check_tables(out):
    table = pd.DataFrame({"id": ["SIM_A", "SIM_B"], "area": [12.5, 23.5]})
    xlsx = out / "SIMULATED.xlsx"
    table.to_excel(xlsx, index=False)
    pd.testing.assert_frame_equal(table, pd.read_excel(xlsx))
    xml = b'<hmdb xmlns="http://www.hmdb.ca"><metabolite><accession>SIM_A</accession></metabolite></hmdb>'
    node = etree.fromstring(xml, parser=etree.XMLParser(resolve_entities=False, no_network=True))
    assert node.findtext("{*}metabolite/{*}accession") == "SIM_A"
    mol = Chem.MolFromSmiles("CCO")
    assert rdMolDescriptors.CalcMolFormula(mol) == "C2H6O"
    # Both selected compounds are in a 3-member set out of 10 measured.
    np.testing.assert_allclose(hypergeom.sf(1, 10, 3, 2), 3 / 45)


def main():
    if not __debug__:
        raise RuntimeError("Run tests without Python optimization")
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--check-kegg", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    lock = Path(__file__).with_name("requirements.lock.txt")
    versions = {}
    for line in lock.read_text().splitlines():
        name, expected = line.split("==")
        versions[name] = version(name)
        if versions[name] != expected:
            raise RuntimeError(f"{name} expected {expected}, found {versions[name]}")
    metrics = check_spectra(args.out)
    check_tables(args.out)
    results = {"data": "SIMULATED ONLY", "versions": versions, "spectra": metrics,
               "tests": {name: "PASS" for name in [
                   "mzML_roundtrip", "MGF_cosine_controls", "Excel_roundtrip",
                   "mock_HMDB_XML", "RDKit_formula", "compound_ORA_known_value"]},
               "KEGG_public_example": "SKIPPED"}
    if args.check_kegg:
        import requests
        response = requests.get("https://rest.kegg.jp/link/pathway/cpd:C00031", timeout=20)
        response.raise_for_status()
        assert "cpd:C00031\tpath:map00010" in response.text.splitlines()
        results["KEGG_public_example"] = "PASS (C00031 -> map00010)"
    (args.out / "test_results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({k: v for k, v in results.items() if k != "versions"}, indent=2))


if __name__ == "__main__":
    main()
