# Restaurant Inspection Risk Model

**If a city can only inspect so many restaurants a day, which ones should it visit first?**

I rebuilt the City of Chicago's published food inspection model in Python and tested it the way the city did: train on the past, then replay two months of inspections as if the riskiest places had been visited first.

## Results

Test period: 1,665 routine inspections from September to October 2014, 263 of them with a critical violation (the kind that can make people sick).

| Visit order | Critical violations found in the first half | Found sooner, on average |
|---|---|---|
| City's actual order | 55% | n/a |
| Simple rule: past critical violation first | 53% | 0.4 days |
| Model without knowing the inspector | 57% | 2.2 days |
| **Model with the inspector** | **69%** | **7.6 days** |

- **The rebuild matches the city's own result.** Chicago's pilot reported 69% versus 55%, and violations found about 7.5 days sooner.
- **The simple rule doesn't help.** Going back to places with a past critical violation does no better than the city's order.
- **Most of the gain comes from who inspects, not which restaurant it is.** Inspector groups record critical violations at rates from about 3% to 41%, so the model partly learns to send the stricter inspectors first. The city's own report also calls the inspector the model's largest influence, and says its daily version leaves the inspector out. That makes the 57% row closer to what a city would get day to day.

## How it works

1. **Data:** 18,781 routine inspections at 9,729 businesses (September 2011 to October 2014), from the files the city released with its model.
2. **Features:** past violations, time since the last visit, business age, alcohol and tobacco licenses, recent temperature, nearby burglaries, nearby sanitation and garbage complaints, and which of six inspector groups is assigned. All of them are known before the visit.
3. **Split by time:** train on 17,116 inspections through April 2014, test on September–October 2014. Nothing is shuffled, so the model never sees the future.
4. **Model choice:** logistic regression, chosen over gradient boosting with time-series cross-validation on the training data (AUC 0.732 vs. 0.727). It's also easier to explain.
5. **Replay:** keep the same number of inspections per day, reorder them by predicted risk, and measure how much sooner critical violations are found.

## Limits

- **The data is from 2011–2014 on purpose.** It's the version the city released with its own model, so there is a real result to check against. The city changed its inspection rules in July 2018, so this shows the method works, not which restaurants are risky today.
- **The replay is a simplification.** It puts every inspection in one line, as if any group could do more visits early on. Real inspectors have fixed workloads, so the gain in practice would likely be smaller.
- **The inspector groups aren't neutral.** The city built the six groups from each inspector's effect in an early version of its model, so they already carry some information about how strict each inspector is.
- **The inspector effect is a known issue.** The [city's report](https://github.com/Chicago/food-inspections-evaluation/blob/master/REPORTS/forecasting-restaurants-with-critical-violations-in-Chicago.pdf) and [Kannan, Shapiro and Bilgic (2019)](https://arxiv.org/abs/1910.04906) both found that the inspector was the biggest influence in the model. [Singh et al. (2022)](https://arxiv.org/abs/2108.05523) showed it can mean slower detection in some parts of the city.

## How to run it

1. In Databricks, add this repo as a Git folder.
2. Run [`01_load_data`](notebooks/01_load_data.ipynb), then [`02_train_model`](notebooks/02_train_model.ipynb), on serverless compute.

## Files

- [`notebooks/01_load_data`](notebooks/01_load_data.ipynb): loads the modeling table into Databricks as `workspace.restaurant_inspections.inspections_2011_2014`
- [`notebooks/02_train_model`](notebooks/02_train_model.ipynb): picks the model, runs the replay, and saves `model_results` and `test_risk_scores`
- [`data/chicago_inspections_2011_2014.csv`](data/chicago_inspections_2011_2014.csv): the modeling table
- [`data/build_dataset.py`](data/build_dataset.py): how the modeling table was built from the city's files

Tools: Python, pandas, scikit-learn, Databricks, GitHub.

## Next

- [ ] Rank visits within each inspector group's own list, for a more realistic test
- [ ] Retrain on current Chicago data (July 2018 to today), which doesn't include the inspector
- [ ] Move the cleaning steps into dbt with tests
- [ ] Tableau dashboard with a weekly "inspect these first" list
- [ ] Check results by area of the city, and write an A/B test plan

## Credit

Data and original model: [City of Chicago, food-inspections-evaluation](https://github.com/Chicago/food-inspections-evaluation), copyright 2014 City of Chicago, used under [its license](data/LICENSE-City-of-Chicago.md). Built with help from Claude Code.
