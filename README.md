# lap-shear-analysis

**Is one adhesive batch weaker than the other?** You glue 16 test pieces, 8 with batch A and 8 with batch B, and pull them apart. The numbers differ a bit every time, even within one batch. So how do you know whether batch B is really weaker, or whether you were just unlucky?

This small project answers that question in Python. All data are made up for practice. They are not real measurements and do not describe any real product.

![Strength of all 16 specimens with mean and standard deviation per batch](figures/strength.png)

**Short answer:** yes. In this data set, batch B is 10.5 % weaker than batch A, and chance is a very unlikely explanation (t-test, p = 0.00013).

| Batch | Specimens | Mean ± SD (MPa) |
|---|---|---|
| A | 8 | 18.68 ± 0.67 |
| B | 8 | 16.72 ± 0.83 |

## What is a lap shear test?

Two strips are glued together so that they overlap a little. A machine pulls on both ends until the joint breaks and records the highest force, F.

![Sketch of a lap shear specimen from the side and from the top](figures/specimen.png)

A bigger glued area can carry more force. To compare specimens fairly, divide the force by the area:

```
strength = maximum force / (width × overlap)
```

Force in N and lengths in mm give the strength in N/mm², which is the same as MPa. The specimen size, about 25 mm × 12.5 mm, is the one used in the standard DIN EN 1465.

## Is it just chance?

Here is a simple way to think about it. If both batches were equally strong, the labels "A" and "B" would mean nothing. We could mix all 16 results, deal them into two new groups of 8, and get a similar difference.

So let's try every possible way to do that. There are 12,870 of them:

![Histogram of the differences from all possible shuffles, with the measured difference far to the right](figures/chance.png)

Most shuffles give a difference close to 0. Only 6 of the 12,870 give one as large as the measured 1.96 MPa, in either direction. The t-test in the notebook asks the same kind of question with a formula and comes to the same conclusion.

**What this does not tell us:** *why* batch B is weaker. The adhesive, the surface preparation or the curing could all be the reason. That needs more lab work, not more statistics.

## The code

The whole analysis is a few lines of pandas and SciPy:

```python
data = pd.read_csv("../data/lap_shear_data.csv")
area = data["width_mm"] * data["overlap_mm"]
data["strength_MPa"] = data["max_force_N"] / area

data.groupby("batch")["strength_MPa"].mean()
data.groupby("batch")["strength_MPa"].std()

stats.ttest_ind(strength_a, strength_b)
```

| File | What it is |
|---|---|
| `notebooks/analysis.ipynb` | the analysis, step by step |
| `data/lap_shear_data.csv` | the made-up measurements |
| `scripts/make_figures.py` | draws the figures on this page |

## Run it yourself

```
pip install -r requirements.txt
python scripts/make_figures.py
```

To follow the analysis, open `notebooks/analysis.ipynb` in VS Code or Jupyter and run all cells.

## About

I work in an adhesives lab and built this project to learn Python for evaluating test data. I wrote the analysis in the notebook myself. 

