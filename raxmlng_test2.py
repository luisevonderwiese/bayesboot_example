import os


res_super_dir = "raxmlng_test2"
msa_dir = "msa_dedup"

for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    print(msa_name)
    msa_path = os.path.join(msa_dir, msa_fn)
    res_dir = os.path.join(res_super_dir, msa_name)
    if not os.path.isdir(res_dir):
        os.makedirs(res_dir)
    prefix = os.path.join(res_dir, "bootstrap")
    command = "./raxml-ng-bsbayes --all --extra seq-dup-remove --bs-bayes on --bs-trees 100 --model GTR+G --adaptive off --force msa_allgaps --threads 1 --seed 1  --msa " + msa_path + " --prefix " + prefix
    os.system(command)
