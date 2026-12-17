import os
from Bio import AlignIO
from Bio.Align import MultipleSeqAlignment
from Bio.AlignIO.PhylipIO import RelaxedPhylipWriter
import sys

msa_dir = "msa"
dedup_dir = "msa_dedup"
if not os.path.isdir(dedup_dir):
    os.makedirs(dedup_dir)
for msa in os.listdir(msa_dir):
    msa_path = os.path.join(msa_dir, msa)
    align = AlignIO.read(msa_path, "phylip-relaxed")
    seq_map = {}
    for rec in align:
        s = rec.seq
        if not s in seq_map:
            seq_map[s] = []
        seq_map[s].append(rec)
    remaining_records = [l[0] for _,l in seq_map.items()]
    align = MultipleSeqAlignment(remaining_records, annotations={}, column_annotations={})
    with open(os.path.join(dedup_dir, msa), "w+") as f:
        writer = RelaxedPhylipWriter(f)
        writer.write_alignment(align)

