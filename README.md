# Tests for Bayesian Bootstrap in RAxML-NG
## Datasets
Datasets from TreeBase with Pythia Difficulty < 0.1
## Binaries
`phyml`: Modified version of phyml which prints the weights of Bayesian bootstrapping <br>
`raxml-ng`: Version of RAxML-NG 2 with implementation of Bayesian bootstrapping, to be tested
## Test 1
In this test, we take a single replicate tree resulting from Bayesian bootstrap with PhyML. We use the corresponding model and weights as an input for RAxML-NG and determine the likelihood.
We compare it to the likelihood resulting from PhyML. The difference of the likelihoods should be close to 0.
```
python phyml2.py
python process_phyml_output.py
python raxml-ng-evaluate.py
python compare_likelihoods.py
```
## Test 2
In this test, we conduct Bayesian bootstrapping with PhyML and RAxML-NG. We use the replicate trees resulting from PhyML and calculate the branch supports for the maximum likelihood tree inferred with RAxML-NG.
We compare them to the branch supports resulting from Bayesian bootstrapping with RAxML-NG ifself. We compute the MAE (mean absolute error) of the branch supports which should be low.
```
python phyml.py
python raxml-ng.py
python match_duplicates.py
python support_phyml.py
python mae.py
```
