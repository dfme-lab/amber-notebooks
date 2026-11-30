# OER electrocatalysis (demo)

- `oer_demo.ipynb` – two runs of SOP-OER-003 from the raw files to the numbers for the experiment: Rs at the
  start and the end (drift above 5 % flagged), polarisation vs RHE with iR correction, **overpotential at 10,
  100, 300 and 500 mA/cm²** where the run reached them, Tafel slope, Cdl and ECSA, EIS at three potentials
  (Randles fit, Rs and Rct, fit error), a summary table and figure. Open in Colab:
  https://colab.research.google.com/github/dfme-lab/amber-notebooks/blob/main/stations/oer/oer_demo.ipynb
- `demo_data/` – **fictitious** runs ST03-26r001 (NiFe LDH on Ni foam) and ST03-26r002 (Ni on 316L steel),
  1 M KOH, Hg/HgO, 1 cm², in a simple CSV layout with EC-Lab column names; `make_demo_data.py` makes them.
  Nothing there was measured.

With real data: put the run folders in `data/`, set `RUNS`. The reading of the files must be checked once
against real EC-Lab and Ivium exports.
