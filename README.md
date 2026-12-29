# lap-shear-analysis

**Is one adhesive batch weaker than the other?** You glue 16 test pieces, 8 with batch A and 8 with batch B, and pull them apart. The numbers differ a bit every time, even within one batch. So how do you know whether batch B is really weaker, or whether you were just unlucky?

This small project answers that question in Python. All data are made up for practice. They are not real measurements and do not describe any real product.

![Strength of all 16 specimens with mean and standard deviation per batch](figures/strength.png)

**Short answer:** yes. In this data set, batch B is 10.5 % weaker than batch A, and chance is a very unlikely explanation (t-

test, p = 0.00013). The broken surfaces show where to look for the cause: in batch B, the adhesive often came off the surface.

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

The t-test does not say *why* batch B is weaker. For that, we have to look at the broken specimens.

## Why is batch B weaker?

A glued joint can break in two ways:

- **Cohesive failure:** the crack runs through the adhesive, so both strips are still covered with it. The bond to the surface held.
- **Adhesive failure:** the adhesive comes off one strip and leaves it bare. The bond to the surface was the weak point.

Most specimens show a mix of both. So each one gets a number: how much of the bonded area failed cohesively, in percent.

![Strength against cohesive failure for all 16 specimens, coloured by batch](figures/failure_pattern.png)

The more cohesive the failure, the stronger the joint. Batch A failed cohesively on 92 % of the bonded area on average, batch B on only 53 %. In batch B, the adhesive came off the surface on almost half of the area.

This points to the bond between adhesive and surface. In the lab, I would check three things first:

1. Was the surface pretreated, if the material needs it?
2. Was the surface cleaned properly before the adhesive was applied?
3. Were the parts joined within the open time of the adhesive?

**What this does not tell us:** which of the three it was. To find out, you would run a new test series and change these conditions on purpose.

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
| `notebooks/analysis.ipynb` | part 1: is batch B weaker? |
| `notebooks/02_failure_patterns.ipynb` | part 2: why is it weaker? |
| `data/lap_shear_data.csv` | the made-up measurements |
| `scripts/make_figures.py` | draws the first three figures on this page |

## Run it yourself

```
pip install -r requirements.txt
python scripts/make_figures.py
```

To follow the analysis, open the two notebooks in VS Code or Jupyter and run all cells.

## About

I work in an adhesives lab and built this project to learn Python for evaluating test data. I wrote the analysis in the notebooks myself. 

