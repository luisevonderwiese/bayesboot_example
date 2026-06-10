import os


res_super_dir = "raxmlng_results"
msa_dir = "msa"

for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    if not os.path.isfile(os.path.join("phyml_results", msa_name, msa_fn + "_phyml_boot_trees.txt")):
        continue
    print(msa_name)
    msa_path = os.path.join(msa_dir, msa_fn)
    res_dir = os.path.join(res_super_dir, msa_name)
    if not os.path.isdir(res_dir):
        os.makedirs(res_dir)
    prefix = os.path.join(res_dir, "bootstrap")
    command = "./raxml-ng --all --extra seq-dup-remove --bayesian on --bs-trees 100 --model GTR+G --adaptive off --pat-comp off --force msa_allgaps --threads 1 --seed 1  --msa " + msa_path + " --prefix " + prefix
    os.system(command)
