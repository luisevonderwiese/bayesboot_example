import os
from ete3 import Tree
from sklearn.metrics import mean_absolute_error
import numpy as np

rax_super_dir = "raxmlng_results"
phy_super_dir = "phyml_results"
msa_dir = "msa"

def get_bipartition(node, all_leaves):
    leaves = set([leaf.name for leaf in node.iter_leaves()])
    others = all_leaves.difference(leaves)
    return (leaves, others)

def bipartition_in_tree(bip, tree_other):
    all_leaves_other = set([l.name for l in tree_other.iter_leaves()])
    for node_other in tree_other.traverse():
        if node_other.is_leaf():
            continue
        bip_other = get_bipartition(node_other, all_leaves_other)
        if ((bip[0] == bip_other[0]) and (bip[1] == bip_other[1])) or \
            ((bip[0] == bip_other[1]) and (bip[1] == bip_other[0])):
            return True
    return False

def print_all_bips(tree):
    all_leaves = set([l.name for l in tree.iter_leaves()])
    for node_other in tree.traverse():
        if node_other.is_leaf():
            continue
        bip_other = get_bipartition(node_other, all_leaves)
        print(bip_other)

def check_bipartition(b, bs_trees_path):
    print(b)
    with open(bs_trees_path, "r") as infile:
        trees = [Tree(line) for line in infile.readlines()]
    for tree in trees:
        if not bipartition_in_tree(b, tree):
            return False
    return True


def get_support_vectors(tree_path1, tree_path2):
    try:
        t1 = Tree(tree_path1)
    except Exception as e:
        print(e)
        return
    try:
        t2 = Tree(tree_path2)
    except Exception as e:
        print(e)
        return
    all_leaves1 = set([l.name for l in t1.iter_leaves()])
    all_leaves2 = set([l.name for l in t2.iter_leaves()])
    assert(all_leaves1 == all_leaves2)
    supports1 = []
    supports2 = []
    for node1 in t1.traverse():
        if node1.is_leaf():
            continue
        b1 = get_bipartition(node1, all_leaves1)
        for node2 in t2.traverse():
            if node2.is_leaf():
                continue
            b2 = get_bipartition(node2, all_leaves2)
            if ((b1[0] == b2[0]) and (b1[1] == b2[1])) or ((b1[0] == b2[1]) and (b1[1] == b2[0])):
                supports1.append(node1.support)
                supports2.append(node2.support)
                break
    #print(supports1)
    #print(supports2)
    return (supports1, supports2)

maes = []
for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    rax_tree_path = os.path.join(rax_super_dir, msa_name, "bootstrap.raxml.support")
    phy_tree_path = os.path.join(phy_super_dir, msa_name, "bootstrap.raxml.support")
    #rax_tree_path = os.path.join(phy_super_dir, msa_name, "bootstrap_recompute.raxml.support")
    #phy_tree_path = os.path.join(phy_super_dir, msa_name, msa_name + ".phy_phyml_tree.txt")

    if not os.path.isfile(phy_tree_path):
        print("phyml missing")
        continue
    if not os.path.isfile(rax_tree_path):
        print("raxml missing")
        continue
    #print(msa_name)
    #print(Tree(rax_tree_path))
    #print(Tree(phy_tree_path))
    rax_supports, phy_supports, = get_support_vectors(rax_tree_path, phy_tree_path)
    try:
        mae = mean_absolute_error(phy_supports,rax_supports)
        print(mae)
        maes.append(mae)
    except Exception as e:
        print(e)
        continue
print(len(maes))
print(np.mean(maes))
