# Tests for Bayesian Bootstrap in RAxML-NG
## Datasets
Selection of datasets from TreeBase with Pythia Difficulty < 0.1, all datasets in `msa_all`.
Duplicates must be removed first, so run
```
python remove_duplicates.py
```
## Binaries
`phyml`: Modified version of phyml which prints the weights of Bayesian bootstrapping <br>
`raxml-ng-bsbayes`: Version of RAxML-NG 2 with implementation of Bayesian bootstrapping, to be tested
## Test 1
In this test, we take a single replicate tree resulting from Bayesian bootstrap with PhyML. We use the corresponding model and weights as an input for RAxML-NG and determine the likelihood.
We compare it to the likelihood resulting from PhyML. The difference of the likelihoods should be close to 0.
```
python phyml_test1.py
python phyml_processing_test1.py
python raxmlng_test1.py
python test1.py
```
## Test 2
In this test, we conduct Bayesian bootstrapping with PhyML and RAxML-NG. We use the replicate trees resulting from PhyML and calculate the branch supports for the maximum likelihood tree inferred with RAxML-NG.
We compare them to the branch supports resulting from Bayesian bootstrapping with RAxML-NG ifself. We compute the MAE (mean absolute error) and compare it to the MAE obtained with a RAxML-version from which we expect bayesian bootstrapping to work.
```
python phyml_test2.py
python raxmlng_test2.py
python test2.py
```
