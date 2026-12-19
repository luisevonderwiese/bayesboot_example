import os
import re
import shutil
from Bio import AlignIO
from pathlib import Path

FLOAT_PATTERN = r"[-+]?(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?"
FLOAT_RE = re.compile(FLOAT_PATTERN)
BASES = ("A", "C", "G", "T")
RATE_ORDER = (("A", "C"), ("A", "G"), ("A", "T"), ("C", "G"), ("C", "T"), ("G", "T"))


def _number_pattern() -> str:
    return r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def _parse_sequence_file(text: str) -> str | None:
    match = re.search(r"Sequence file\s*:\s*\[([^\]]+)\]", text)
    if match:
        return match.group(1)
    return None


def _parse_model_name(text: str) -> str:
    match = re.search(r"Model of nucleotides substitution\s*:\s*(\S+)", text)
    if not match:
        raise ValueError("could not find substitution model name")
    return match.group(1)


def _parse_gamma_shape(text: str) -> float | None:
    table_line = _first_data_line(text)
    if table_line is None:
        raise ValueError("could not find data row")
    fields = table_line.split()
    if len(fields) < 7:
        raise ValueError("data row does not contain a gamma shape value")
    gamma_model = fields[3]
    gamma_categories = int(fields[4])
    gamma_shape = float(fields[5])
    if gamma_model.lower() != "yes":
        return None
    return gamma_categories, gamma_shape


def _first_data_line(text: str) -> str | None:
    for line in text.splitlines():
        if line.strip().startswith("#"):
            return line
    return None


def _parse_frequencies(text: str) -> dict[str, float]:
    table_line = _first_data_line(text)
    if table_line is None:
        raise ValueError("could not find data row")
    fields = table_line.split()
    if len(fields) < 11:
        raise ValueError("data row does not contain four nucleotide frequencies")
    values = [float(value) for value in fields[7:11]]
    return dict(zip(BASES, values))


def _parse_rate_matrix(text: str) -> dict[str, dict[str, float]]:
    number_re = _number_pattern()
    rows = []
    for line in text.splitlines():
        numbers = [float(value) for value in re.findall(number_re, line)]
        if len(numbers) >= 4:
            rows.append(numbers[-4:])

    if len(rows) < 4:
        raise ValueError("could not find four rows for the instantaneous rate matrix")

    matrix_rows = rows[-4:]
    return {
        row_base: dict(zip(BASES, values))
        for row_base, values in zip(BASES, matrix_rows)
    }


def _exchangeabilities(
    matrix: dict[str, dict[str, float]],
    frequencies: dict[str, float],
) -> list[float]:
    rates = []
    for source, target in RATE_ORDER:
        forward = matrix[source][target] / frequencies[target]
        reverse = matrix[target][source] / frequencies[source]
        rates.append((forward + reverse) / 2)

    scale = rates[-1]
    if scale == 0:
        raise ValueError("cannot normalize GTR rates because the G-T rate is zero")
    return [rate / scale for rate in rates]


def _alignment_range(input_path: Path, sequence_file: str | None) -> str:
    if sequence_file is None:
        raise ValueError("could not find the MSA file name in the tool output")

    sequence_path = Path(sequence_file)
    if not sequence_path.is_absolute():
        sequence_path = input_path.parent / sequence_path
    if not sequence_path.exists():
        raise FileNotFoundError(f"could not find MSA file: {sequence_path}")

    with sequence_path.open() as handle:
        first_line = handle.readline().split()
    if len(first_line) < 2 or not first_line[1].isdigit():
        raise ValueError(f"could not read alignment length from {sequence_path}")
    return f"1-{first_line[1]}"

def _alignment_range(msa_path: str) -> str:
    alignment = AlignIO.read(msa_path, "phylip-relaxed")
    return f"1-{alignment.get_alignment_length()}"

def convert_model(input_path, msa_path):
    with open(input_path, "r") as infile:
        text = infile.read()

    model_name = _parse_model_name(text)
    if model_name != "GTR":
        raise ValueError(f"only GTR output is currently supported, got {model_name!r}")

    frequencies = _parse_frequencies(text)
    matrix = _parse_rate_matrix(text)
    rates = _exchangeabilities(matrix, frequencies)
    gamma = _parse_gamma_shape(text)
    sequence_file = _parse_sequence_file(text)
    range_text = _alignment_range(msa_path)

    rate_text = "/".join(f"{rate:.6f}" for rate in rates)
    frequency_text = "/".join(f"{frequencies[base]:.6f}" for base in BASES)
    parts = [f"GTR{{{rate_text}}}", f"FU{{{frequency_text}}}"]
    if gamma is not None:
        categories, shape = gamma
        parts.append(f"G{categories}m{{{shape:.6f}}}")
    return "+".join(parts) + f", noname = {range_text}"


def write_model(input_path, output_path, msa_path):
    """Write the converted model file and return the converted model string."""
    converted = convert_model(input_path, msa_path)
    with open(output_path, "w+") as outfile:
        outfile.write(converted + "\n")


def extract_weights(input_path):
    with open(input_path, "r") as infile:
        text = infile.read()
    block_match = re.search(
        rf"\[\s*(?P<first>{FLOAT_PATTERN})(?P<body>.*?)\]",
        text,
        re.DOTALL,
    )
    if block_match is None:
        raise ValueError("could not find a bracketed floating-point block")

    block = block_match.group("first") + block_match.group("body")
    return [str(float(el)) for el in FLOAT_RE.findall(block)]


def write_weights(input_path, output_path):
    weights = extract_weights(input_path)
    #print(weights)
    with open(output_path, "w+") as outfile:
        outfile.write(" ".join(weights) + "\n")

res_super_dir = "phyml_test1"
out_super_dir = "phyml_processed_test1"
msa_dir = "msa_dedup"

for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    res_dir = os.path.join(res_super_dir, msa_name)
    bs_stats_path = os.path.join(res_dir, msa_fn + "_phyml_boot_stats.txt")
    if not os.path.isfile(bs_stats_path):
        continue
    outdir = os.path.join(out_super_dir, msa_name)
    if not os.path.isdir(outdir):
        os.makedirs(outdir)

    model_dest_path = os.path.join(outdir,  "phyml.model")
    try:
        write_model(bs_stats_path, model_dest_path, os.path.join(msa_dir, msa_fn))
    except Exception as e:
        print(e)


    weights_dest_path = os.path.join(outdir,  "phyml.weights")
    weights_path = os.path.join(res_dir, msa_fn + "_phyml_weights.txt")
    try:
       # write_weights(command_out_path, weights_dest_path)
       shutil.copy(weights_path, weights_dest_path)
    except Exception as e:
        print(e)

    bs_trees_path = os.path.join(res_dir, msa_fn + "_phyml_boot_trees.txt")
    tree_dest_path = os.path.join(outdir,  "phyml.tree")
    try:
        shutil.copy(bs_trees_path, tree_dest_path)
    except Exception as e:
        print(e)
        continue
    print(msa_fn)
