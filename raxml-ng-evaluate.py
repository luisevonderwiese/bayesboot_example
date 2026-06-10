import os


res_super_dir = "raxmlng_evaluate"
phyml_super_dir = "phyml_processed"
msa_dir = "msa"

for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    phyml_dir = os.path.join(phyml_super_dir, msa_name)
    if not os.path.isdir(phyml_dir):
        continue
    print(msa_name)
    msa_path = os.path.join(msa_dir, msa_fn)
    tree_path = os.path.join(phyml_dir, "phyml.tree")
    model_path = os.path.join(phyml_dir, "phyml.model")
    weights_path = os.path.join(phyml_dir, "phyml.weights")
    if not os.path.isfile(model_path):
        continue
    res_dir = os.path.join(res_super_dir, msa_name)
    if not os.path.isdir(res_dir):
        os.makedirs(res_dir)
    prefix = os.path.join(res_dir, "evaluate")
    command = "./raxml-ng --evaluate --opt-branches off --opt-model off --pat-comp off --model " + model_path + " --tree " + tree_path + " --site-weights " + weights_path + " --msa " + msa_path + " --prefix " + prefix + " --log debug --threads 1 --redo --force msa_allgaps"
    os.system(command)
