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
- **Most of the gain comes from who inspects, not which restaurant it is.** Inspector groups record critical violations at rates from about 3% to 41%, so the model partly learns to send the stricter inspectors first. A city would need to know that before relying on it.

## How it works

1. **Data:** 18,781 routine inspections at 9,729 businesses (September 2011 to October 2014), from the files the city released with its model.
2. **Features:** past violations, time since the last visit, business age, alcohol and tobacco licenses, recent temperature, nearby burglaries, and nearby sanitation and garbage complaints. All of them are known before the visit.
3. **Split by time:** train on 17,116 inspections through April 2014, test on September–October 2014. Nothing is shuffled, so the model never sees the future.
4. **Model choice:** logistic regression, chosen over gradient boosting with time-series cross-validation on the training data (AUC 0.732 vs. 0.727). It's also easier to explain.
5. **Replay:** keep the same number of inspections per day, reorder them by predicted risk, and measure how much sooner critical violations are found.

## Files

- `notebooks/01_load_data`: loads the modeling table into Databricks as `workspace.restaurant_inspections.inspections_2011_2014`
- `notebooks/02_train_model`: picks the model, runs the replay, and saves `model_results` and `test_risk_scores`
- `data/chicago_inspections_2011_2014.csv`: the modeling table
- `data/build_dataset.py`: how the modeling table was built from the city's files

Tools: Python, pandas, scikit-learn, Databricks, GitHub.

## Next

- [ ] Retrain on current Chicago data (July 2018 to today, after the city changed its inspection rules)
- [ ] Move the cleaning steps into dbt with tests
- [ ] Tableau dashboard with a weekly "inspect these first" list
- [ ] Check results by area of the city, and write an A/B test plan

## Credit

Data and original model: [City of Chicago, food-inspections-evaluation](https://github.com/Chicago/food-inspections-evaluation), copyright 2014 City of Chicago, used under its MIT-style license. Built with help from Claude Code.
