import os
from ete3 import Tree

rax_super_dir = "raxmlng_results"
phy_super_dir = "phyml_results"
msa_dir = "msa"

def add_implicit_root(tree):
    r = Tree()
    x = r.add_child()
    r.add_child(tree.children[0])
    x.add_child(tree.children[1])
    x.add_child(tree.children[2])
    return r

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
    #n = len([l for l in Tree(tree_path).iter_leaves()])
    #tree_path = os.path.join(phy_dir, msa_fn + "_phyml_tree.txt")
    #t = Tree(tree_path)
    #t = add_implicit_root(t)
    #tree_path = os.path.join(phy_dir, "phyml.tree")
    #t.write(outfile = tree_path)

    #bs_trees_path = os.path.join(rax_dir, "bootstrap.raxml.bootstraps")
    bs_trees_path = os.path.join(phy_dir, msa_fn + "_phyml_boot_trees_matched.txt")
    if not os.path.isfile(bs_trees_path):
        continue
    #with open(bs_trees_path, "r") as infile:
    #    trees = [Tree(line) for line in infile.readlines()]
    #trees = [add_implicit_root(tree) for tree in trees]
    #bs_trees_path = os.path.join(phy_dir, "phyml.bootTrees")
    #with open(bs_trees_path, "w+") as outfile:
    #    for tree in trees:
    #        ni = len([l for l in tree.iter_leaves()])
    #        if ni != n:
    #            print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    #        outfile.write(tree.write() + "\n")

    prefix = os.path.join(phy_dir, "bootstrap")
    command = "./raxml-ng --support --bs-metric fbp --redo"
    command += " --tree " + tree_path
    command += " --bs-trees " + bs_trees_path
    command += " --prefix " + prefix
    os.system(command)
