# General tools

Notebooks that are not tied to one station, listed in DFME Amber under Lab tools › Own tools ›
Notebooks (D-476). One folder per tool, with made-up example data only (this repository is public).

To add one: open a pull request with `tools/<name>/<name>.ipynb`, then in AMBER press **New notebook**
and paste its GitHub link (`https://github.com/dfme-lab/amber-notebooks/blob/main/tools/<name>/<name>.ipynb`).

- `arrhenius/arrhenius_fit.ipynb`: Arrhenius plot of ln(σT) against 1000/T and the activation energy.
- `ht_oxidation/ht_oxidation.ipynb`: a high-temperature oxidation test in AMBER (D-561): read the weighings,
  add one (dry run first), Δm/A against time per piece and the mean ± sd per sample set, kp from
  (Δm/A)² against t. Runs on made-up example data (`demo_weighings.csv`) when no test is given.
  Opened from the test page in AMBER (Notebook › Open in Colab / Open in Jupyter).
