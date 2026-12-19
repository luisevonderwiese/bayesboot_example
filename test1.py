import os
import re

from tabulate import tabulate

_FLOAT_RE = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"

def parse_raxml_log_likelihood(path):
    with open(path, "r") as infile:
        text = infile.read()
    matches = re.findall(
        rf"Final\s+LogLikelihood\s*:\s*({_FLOAT_RE})",
        text,
        flags=re.IGNORECASE,
    )
    if not matches:
        raise ValueError(f"Could not find a RAxML log likelihood in {path!s}")
    return float(matches[-1])


def parse_phyml_log_likelihood(path):
    with open(path, "r") as infile:
        lines = infile.readlines()
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("#"):
            continue
        fields = stripped.split()
        if len(fields) >= 3 and fields[0].startswith("#"):
            return float(fields[2])
    raise ValueError(f"Could not find a PhyML log likelihood in {path!s}")


phyml_dir = "phyml_test1"
raxml_dir = "raxmlng_test1"

res = []
for msa_name in os.listdir(phyml_dir):
    phyml_path = os.path.join(phyml_dir, msa_name, msa_name + ".phy_phyml_boot_stats.txt")
    raxml_path = os.path.join(raxml_dir, msa_name, "evaluate.raxml.log")
    if not os.path.isfile(phyml_path):
        print("skipping", msa_name)
        continue
    if not os.path.isfile(raxml_path):
        print("skipping", msa_name)
        continue
    try:
        raxml = parse_raxml_log_likelihood(raxml_path)
    except Exception as e:
        print("skipping", msa_name)
        continue
    try:
        phyml = parse_phyml_log_likelihood(phyml_path)
    except Exception as e:
        print("skipping", msa_name)
        continue
    difference = raxml - phyml
    assert abs(difference) < 0.02
    #res.append([msa_name, phyml, raxml, difference])

#headers = ["msa", "phyml", "raxml", "difference"]
#print(tabulate(res, headers = headers, tablefmt = "pipe", floatfmt = ".2f"))
