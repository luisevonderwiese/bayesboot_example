import os
from collections import defaultdict
from Bio import AlignIO
from ete3 import Tree


def duplicate_groups_from_msa(msa_path):
    aln = AlignIO.read(msa_path, "phylip-relaxed")

    seq_to_names = defaultdict(list)
    for rec in aln:
          seq_to_names[str(rec.seq)].append(rec.id)

    return [names for names in seq_to_names.values() if len(names) > 1]


def match(tree, reference_tree, duplicate_groups):
    tree_taxa = {leaf.name for leaf in tree.iter_leaves()}
    reference_taxa = {leaf.name for leaf in reference_tree.iter_leaves()}

    rename_map = {}

    for group in duplicate_groups:
        in_tree = [taxon for taxon in group if taxon in tree_taxa]
        in_ref = [taxon for taxon in group if taxon in reference_taxa]

        if len(in_tree) == 1 and len(in_ref) == 1:
            old_name = in_tree[0]
            new_name = in_ref[0]

            if old_name != new_name:
                rename_map[old_name] = new_name

        elif len(in_tree) > 1:
            raise ValueError(f"Tree to modify contains multiple taxa from one duplicate group: {in_tree}")

        elif len(in_ref) > 1:
            raise ValueError(f"Reference tree contains multiple taxa from one duplicate group: {in_ref}")

    for leaf in tree.iter_leaves():
        if leaf.name in rename_map:
            leaf.name = rename_map[leaf.name]

    return tree


rax_super_dir = "raxmlng_results"
phy_super_dir = "phyml_results"
msa_dir = "msa"


for msa_fn in os.listdir(msa_dir):
    msa_path = os.path.join(msa_dir, msa_fn)
    msa_name = msa_fn.split(".")[0]
    phy_dir = os.path.join(phy_super_dir, msa_name)
    rax_dir = os.path.join(rax_super_dir, msa_name)
    if not os.path.isdir(rax_dir) or not os.path.isdir(phy_dir):
        continue
    tree_path = os.path.join(rax_dir, "bootstrap.raxml.bestTree")
    if not os.path.isfile(tree_path):
        continue
    bs_trees_path = os.path.join(phy_dir, msa_fn + "_phyml_boot_trees.txt")
    if not os.path.isfile(bs_trees_path):
        continue
    duplicate_groups = duplicate_groups_from_msa(msa_path)
    ml_tree = Tree(tree_path)
    with open(bs_trees_path, "r") as infile:
        bs_trees = [Tree(line) for line in infile.readlines()]
    if len(bs_trees) == 0:
        continue
    bs_trees = [match(bs_tree, ml_tree, duplicate_groups) for bs_tree in bs_trees]
    bs_trees_path = os.path.join(phy_dir, msa_fn + "_phyml_boot_trees_matched.txt")
    with open(bs_trees_path, "w+") as outfile:
        for bs_tree in bs_trees:
            outfile.write(bs_tree.write() +"\n")


