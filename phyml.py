import os

res_super_dir = "phyml_results"
msa_dir = "msa"

for msa_fn in os.listdir(msa_dir):
    msa_name = msa_fn.split(".")[0]
    if os.path.isfile(os.path.join("phyml_results", msa_name, msa_fn + "_phyml_boot_trees.txt")):
        continue
    msa_path = os.path.join(msa_dir, msa_fn)
    res_dir = os.path.join(res_super_dir, msa_name)
    if not os.path.isdir(res_dir):
        os.makedirs(res_dir)
    #command = "mpirun -np 8 ./phyml-mpi -n 1 --model GTR -f o --pars --search SPR -b 100 --r_seed 1 --bayesian_bootstrap -i " + msa_path
    command = "./phyml -n 1 --model GTR -f o --pars --search SPR -b 100 --r_seed 1 --bayesian_bootstrap --no_colalias -i " + msa_path
    os.system(command)
    temp_prefix = os.path.join(msa_dir, msa_fn + "_phyml*")
    move_command = "mv " + temp_prefix + " " + res_dir
    os.system(move_command)
