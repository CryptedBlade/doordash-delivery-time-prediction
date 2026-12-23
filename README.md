# DoorDash Delivery Time Prediction

**An end-to-end delivery analytics project using Python, scikit-learn and a five-page Power BI report to predict delivery times and test how a change to the quoted ETA affects customers.**

*Portfolio project by Harshvardhan Singh.*

[Download the Power BI report](dashboards/DoorDash_Delivery_Analytics.pbix) · [Explore the notebooks](notebooks) · [View the test predictions](predictions.csv)

[![Seven ETA settings compared across 8,000 orders](outputs/figures/eta_tradeoff.png)](outputs/figures/eta_tradeoff.png)

> **Would I add three minutes to every estimate?** I’d keep the original estimate. Adding three minutes would have moved 439 orders out of the late group, but 1,715 more would have arrived over five minutes early. The number within five minutes of the estimate would have fallen from 6,850 to 5,574.

---

## Table of contents

1. [Project at a glance](#1-project-at-a-glance)
2. [Business context and objectives](#2-business-context-and-objectives)
3. [Executive summary](#3-executive-summary)
4. [Dashboard tour](#4-dashboard-tour)
5. [Key findings](#5-key-findings)
6. [Recommendations](#6-recommendations)
7. [Architecture and workflow](#7-architecture-and-workflow)
8. [Source data](#8-source-data)
9. [Data audit and decisions](#9-data-audit-and-decisions)
10. [Cleaning and feature engineering](#10-cleaning-and-feature-engineering)
11. [Model selection and evaluation](#11-model-selection-and-evaluation)
12. [Understanding the predictions](#12-understanding-the-predictions)
13. [Power BI build](#13-power-bi-build)
14. [Validation and reconciliation](#14-validation-and-reconciliation)
15. [Challenges and lessons learned](#15-challenges-and-lessons-learned)
16. [Limitations and caveats](#16-limitations-and-caveats)
17. [Future work](#17-future-work)
18. [Repository structure](#18-repository-structure)
19. [How to reproduce this project](#19-how-to-reproduce-this-project)
20. [Skills demonstrated](#20-skills-demonstrated)
21. [Glossary](#21-glossary)
22. [Tools and credits](#22-tools-and-credits)
23. [Author](#23-author)

---

## 1. Project at a glance

| | |
|---|---|
| **Goal** | Estimate delivery time when an order is placed and understand where the estimates miss |
| **Dataset** | 8,000 historical orders from March to August 2025 and 2,000 unlabelled test orders |
| **Pipeline** | Python and pandas for preparation, scikit-learn for modelling, CSV exports for Power BI |
| **Model** | Gradient boosting with absolute error loss, evaluated using five-fold cross-validation |
| **Dashboard** | Five pages, 129 DAX measures, 20 embedded PNG assets and an interactive ETA Policy Lab |
| **Headline result** | **3.22 minutes** mean absolute error, down **58.7%** from the mean baseline |

---

## 2. Business context and objectives

If an order is quoted at 30 minutes and arrives in 45, the customer waits longer than planned. If it arrives in 15, they may still be on their way home. I wanted to see how often estimates missed in each direction and whether adding time would help.

| Area | Question |
|---|---|
| Operations | When do deliveries slow down? |
| Routes | How often do longer trips take more than 45 minutes? |
| Prediction | How much does an order-specific estimate improve on quoting everyone the average? |
| Customer experience | Does allowing extra time improve accuracy or just change which way estimates miss? |

## 3. Executive summary

| Metric | Result |
|---|---:|
| Median delivery time | **31 min** |
| Orders taking over 45 minutes | 666 of 8,000 (8.3%) |
| Orders taking over an hour | 88 of 8,000 (1.1%) |
| Predictions within 3 minutes | 4,939 (61.7%) |
| Predictions within 5 minutes | **6,850 (85.6%)** |
| Arrivals over 5 minutes later than estimated | 599 |
| Arrivals over 5 minutes earlier than estimated | 551 |

I use two different clocks throughout the report. **Delivery duration** measures how long the customer waited. **Prediction error** measures how far that wait was from the ETA. A 50-minute delivery quoted at 49 minutes counts as a long trip and an accurate estimate.

---

## 4. Dashboard tour

Open the [PBIX](dashboards/DoorDash_Delivery_Analytics.pbix) in Power BI Desktop. It includes the data. In edit mode, use **Ctrl + click** on a sidebar icon to change pages. Click any page image to see it at full size. Open the report to try the filters and change the ETA setting.

### Navigation map

```mermaid
flowchart LR
    R["Sidebar"] --> A["1. Delivery Overview"]
    R --> B["2. What Slows Deliveries"]
    R --> C["3. Model Performance"]
    R --> D["4. Delay Hotspots"]
    R --> E["5. ETA Policy Lab"]
```

### Page 1 · Delivery Overview

*When should a customer expect a longer wait?*

[![Delivery Overview — Hourly and weekday delivery times alongside order counts by duration](docs/screenshots/01_delivery_overview.png)](docs/screenshots/01_delivery_overview.png)

- The median was **32 minutes** during lunch and dinner, compared with **29 minutes** at other times.
- Filter by city zone, weather or vehicle to compare the hourly pattern with the weekday and duration charts.

<details>
<summary>View the standalone chart</summary>

![Median delivery time by hour, with peaks at lunch and dinner](outputs/figures/time_by_hour.png)

</details>

### Page 2 · What Slows Deliveries

*How much does the length of the trip matter?*

[![What Slows Deliveries — Route length, model inputs, city zones, weather and courier vehicles](docs/screenshots/02_what_slows_deliveries.png)](docs/screenshots/02_what_slows_deliveries.png)

- The median rose from **25 minutes** for trips up to 2 km to **46 minutes** beyond 8 km.
- Use the zone, cuisine and time-of-day filters to explore the differences. The model’s factor ranking stays fixed so it can serve as a reference.

<details>
<summary>View the standalone chart</summary>

![Delivery times plotted against restaurant-to-customer distance](outputs/figures/distance_vs_time.png)

</details>

### Page 3 · Model Performance

*How much better is the model than a single estimate for everyone?*

[![Model Performance — Model comparison and prediction errors by duration and weekday](docs/screenshots/03_model_performance.png)](docs/screenshots/03_model_performance.png)

- Gradient boosting improved on the baseline by **4.57 minutes** per order on average. Its advantage over linear regression was only **0.10 minutes**, or about six seconds.
- The model comparison covers all five folds. The error breakdowns by weekday and delivery duration respond to the selected orders.

<details>
<summary>View the standalone chart</summary>

![Mean absolute error for the baseline, random forest, linear regression and gradient boosting](outputs/figures/model_mae.png)

</details>

### Page 4 · Delay Hotspots

*Where did deliveries most often take more than 45 minutes?*

[![Delay Hotspots — Delay rates by zone and weather, long deliveries by zone and the monthly trend](docs/screenshots/04_delay_hotspots.png)](docs/screenshots/04_delay_hotspots.png)

- Use the month, vehicle and route filters to narrow the comparison. The heatmap shows the rate within each group. The doughnut shows each zone’s share of all long deliveries.
- **57.8%** stands out in the north suburbs during heavy rain. That figure comes from **26 of 45 orders**. An asterisk flags samples below 50.

<details>
<summary>View the standalone chart</summary>

![Rates of delivery over 45 minutes for five zones and five weather conditions](outputs/figures/zone_weather.png)

</details>

### Page 5 · ETA Policy Lab

*What happens if we quote a little more time on every order?*

[![ETA Policy Lab — Adjustable ETA buffer with early and late arrivals compared with the original estimate](docs/screenshots/05_eta_policy_lab.png)](docs/screenshots/05_eta_policy_lab.png)

The saved setting is **+2 minutes**. Select **0** to see the original estimates, then try **+3**. The [chart at the top](#doordash-delivery-time-prediction) compares all seven settings. Actual delivery times stay fixed.

| Added time | Over 5 min late | Within 5 min | Over 5 min early | MAE |
|---:|---:|---:|---:|---:|
| **0** | 599 | **6,850** | 551 | **3.22 min** |
| +1 | 385 | 6,668 | 947 | 3.34 min |
| +2 | 236 | 6,220 | 1,544 | 3.68 min |
| +3 | 160 | 5,574 | 2,266 | 4.22 min |
| +4 | 103 | 4,756 | 3,141 | 4.92 min |
| +5 | 78 | 3,909 | 4,013 | 5.72 min |
| +6 | 62 | 2,976 | 4,962 | 6.60 min |

[Download all seven scenarios](outputs/eta_scenarios.csv)

---

## 5. Key findings

### Most deliveries took around half an hour

![Delivery time distribution in minutes](outputs/figures/delivery_time_distribution.png)

The largest group was **26–35 minutes**, with 3,404 orders. The small group at the far right of the distribution mattered much more to prediction accuracy than its size suggests.

### Long routes accounted for a disproportionate share of long waits

![Share of orders over 45 minutes in each route length band](outputs/figures/route_delays.png)

Trips over 8 km made up **7.2% of all orders** but **44.4% of deliveries over 45 minutes**. Of 573 trips in that band, 296 crossed the threshold. For trips up to 2 km, only 22 of 2,190 did.

### The model struggled most with deliveries over an hour

![Average absolute error by actual delivery duration, reaching 48.92 minutes for trips over an hour](outputs/figures/error_by_duration.png)

The 88 deliveries over an hour accounted for **16.7% of all absolute error**. The model missed by almost 49 minutes on average in that group. This is a retrospective finding. At checkout, the actual delivery time is still unknown.

## 6. Recommendations

| Priority | What I would try | How I would evaluate it |
|---|---|---|
| 1 | Keep the original ETA as the default | Track the share within five minutes alongside both early and late arrivals |
| 2 | Review the 88 longest deliveries for missing events or unusual waits | Separate timestamp issues from genuine delays using dispatch and pickup records, if available |
| 3 | Test a route-specific adjustment on a later month | Compare it with the original estimates for the same routes and check both directions of error |

---

## 7. Architecture and workflow

```mermaid
flowchart TD
    A["Training and test CSVs"] --> B["Audit orders and prepare features"]
    B --> C["Compare models on five folds"]
    C --> D["Out-of-fold estimates for 8,000 orders"]
    C --> E["Fit on all labelled orders"]
    E --> F["predictions.csv for 2,000 test orders"]
    B --> G["Measure feature importance on a holdout"]
    D --> H["Power BI tables"]
    G --> H
    C --> H
    H --> I["Five-page Power BI report"]
    D --> J["Seven ETA scenarios"]
```

## 8. Source data

*Data note — This project uses the Delivery Time Prediction dataset from DataCareerSchool.*

| Input | Rows | Purpose |
|---|---:|---|
| `deliveries_train.csv` | 8,000 | Historical orders with a known delivery duration |
| `deliveries_test.csv` | 2,000 | Orders requiring a prediction |

Each row represents one order. The target is `delivery_minutes`. The raw files are excluded from Git. The report inputs and test predictions are included.

## 9. Data audit and decisions

| Finding in the training data | How I handled it |
|---|---|
| 228 missing weather readings | Kept the orders and assigned an `unknown` category |
| 329 missing courier trip counts | Flagged missing values and fitted median imputation inside each training fold |
| 37 deliveries over 90 minutes | Kept them in the evaluation because excluding them would hide the largest misses |
| 180 couriers with over 2,000 completed trips (maximum 45,151, against a median of 147) | Kept them and applied a log transform so a few extreme values cannot dominate the model |
| Small zone and weather groups | Marked groups with fewer than 50 orders in the heatmap |

## 10. Cleaning and feature engineering

- Extracted the order hour, weekday and weekend flag from the order timestamp. Lunch covers hours 11–13 and dinner covers 18–20, inclusive.
- Estimated travel time using assumed speeds of 15 km/h for bikes, 22 for scooters and 28 for cars. Added historical restaurant preparation time to create a second estimate.
- Applied a logarithmic transformation to courier experience and one-hot encoded cuisine, zone, vehicle and weather. The encoder accepts categories it hasn’t seen during training.

## 11. Model selection and evaluation

I used five shuffled folds with a fixed seed of 42. For each fold, the baseline predicted the average duration in the other four folds. The models used the same splits so the comparison covered the same orders.

| Model | Mean absolute error |
|---|---:|
| Mean baseline | 7.79 min |
| Random forest | 3.55 min |
| Linear regression | 3.32 min |
| **Gradient boosting** | **3.22 min** |

The selected model uses 400 boosting stages and absolute error loss. I generated one out-of-fold prediction for each historical order. For the [test submission](predictions.csv), I trained the selected model again on all 8,000 labelled orders.

## 12. Understanding the predictions

![Increase in mean absolute error after shuffling each feature group](outputs/figures/feature_importance.png)

On a separate 20% holdout, I shuffled one group of inputs at a time and measured how much the model’s error increased. Shuffling distance raised MAE by **5.44 minutes**, restaurant preparation time by **3.59** and vehicle type by **1.16**.

These numbers describe how much the model relied on each input. They cannot tell us how many minutes a change in operations would save. The [full results](outputs/feature_importance.csv) include cuisine, whose effect rounded to zero. Each input was shuffled once on one split, so small differences at the bottom of the ranking are noise.

## 13. Power BI build

| Table | Purpose |
|---|---|
| [fact_orders](powerbi_data/fact_orders.csv) | 8,000 rows with delivery duration, prediction, signed error and absolute error |
| [model_comparison](powerbi_data/model_comparison.csv) | Four model scores with a fixed display order |
| [feature_importance](powerbi_data/feature_importance.csv) | Nine factors with a positive increase in MAE at the displayed precision |
| `ETA_Buffer`, `ETA_Curve`, `ETA_Compare` | Separate the selected adjustment, the full curve and the original-versus-selected comparison |

The report uses a 1920 × 1080 canvas, a dark background and DoorDash red highlights. The left navigation stays in the same position across all five pages. DAX measures update the summaries as filters change.

For example, the following measure counts orders that arrived more than five minutes after the adjusted estimate.

```dax
Adjusted ETA - Underestimates Over 5 Minutes =
VAR B = [Selected ETA Buffer (min)]
RETURN
    COUNTROWS (
        FILTER ( fact_orders, ( fact_orders[error] - B ) > 5 )
    ) + 0
```

## 14. Validation and reconciliation

| Check | Result |
|---|---|
| Order IDs in the report | 8,000 unique IDs across 8,000 rows |
| Original ETA groups | 599 late + 6,850 within range + 551 early = 8,000 |
| Scenario totals | All seven settings account for the same 8,000 orders |
| Test predictions | 2,000 unique order IDs with positive, finite predictions |
| Power BI layout | Five pages in order, Delivery Overview active and no duplicate query field names within a visual |

The [validation script](scripts/check_outputs.py) recomputes the ETA groups from order-level predictions and checks the saved report layout.

## 15. Challenges and lessons learned

**Rounding changed which orders counted as accurate.** When I rounded predictions first, 6,852 orders appeared to be within five minutes. Using the original precision brought that down to 6,850. I now apply the threshold before formatting the result.

**A blank can mean two things.** A route filter can return no orders, or it can return orders with no delays. The report distinguishes an empty selection from a genuine zero.

## 16. Limitations and caveats

- The scores come from shuffled cross-validation. A later month may behave differently, and the supplied test orders have no actual delivery times for scoring.
- The 45-minute cutoff is an analysis threshold. A delivery over that threshold can still arrive on time.
- The simulation changes the quoted time only. It gives no evidence about customer satisfaction, cancellations or courier behaviour.
- A live deployment would need to confirm which courier and vehicle details are available when the estimate is shown.

## 17. Future work

I would train on March through July and reserve August for a time-based test. I’d compare the existing model with linear regression again and check whether the six-second advantage holds up. I’d also test a delivery window and measure how often the actual arrival falls inside it.

---

## 18. Repository structure

```text
DoorDash_Delivery_Time_Prediction/
├── dashboards/
│   └── DoorDash_Delivery_Analytics.pbix
├── docs/screenshots/          Five Power BI report pages
├── notebooks/                 Five notebooks, run in order
├── outputs/
│   ├── figures/               Charts used in this README
│   ├── eta_scenarios.csv
│   ├── feature_importance.csv
│   └── model_comparison.csv
├── powerbi_data/              Three CSV inputs for the report
├── scripts/
│   ├── build_readme_charts.py
│   └── check_outputs.py
├── predictions.csv
├── requirements.txt
└── README.md
```

## 19. How to reproduce this project

### Check the included results

I used Python 3.13. From the repository root, run the following commands in a fresh virtual environment.

```bash
python -m pip install -r requirements.txt
python scripts/check_outputs.py
```

### Rebuild from the raw orders

Place both input CSVs in `data/raw/`. Start Jupyter with `python -m jupyterlab` and run these notebooks in order from the notebooks folder.

| Notebook | Output |
|---|---|
| [01 · Data exploration](notebooks/01_data_exploration.ipynb) | Distributions and comparisons by hour and distance |
| [02 · Cleaning and features](notebooks/02_cleaning_features.ipynb) | Prepared training and test data |
| [03 · Modelling](notebooks/03_modelling.ipynb) | [Cross-validation scores](outputs/model_comparison.csv) |
| [04 · Explanation and prediction](notebooks/04_explain_predict.ipynb) | Feature importance and test predictions |
| [05 · Power BI exports](notebooks/05_powerbi_exports.ipynb) | Report tables and ETA scenarios |

From the repository root, regenerate the additional charts and run the checks again.

```bash
python scripts/build_readme_charts.py
python scripts/check_outputs.py
```

### Refresh Power BI

Open the PBIX and choose **Home → Transform data → Edit parameters**. Set `DataFolder` to the full path of the local `powerbi_data` folder. Apply the change, select **Refresh** and save the report. All three queries use that one folder.

## 20. Skills demonstrated

| Area | Skills |
|---|---|
| Python | Profiling, feature engineering, grouped analysis and plotting with pandas, NumPy and Matplotlib |
| Machine learning | Pipelines, cross-validation, regression, permutation importance and error analysis |
| Power BI | DAX measures, conditional formatting, slicers, navigation and scenario comparisons |
| Validation | Reconciliation across CSVs, threshold checks and PBIX layout tests |

## 21. Glossary

| Term | Meaning |
|---|---|
| **ETA** | The estimated wait until the order arrives |
| **MAE** | Average size of the prediction error in minutes, regardless of direction |
| **Out-of-fold prediction** | A prediction for an order made by a model trained on the other folds |
| **Signed error** | Actual duration minus estimated duration. A positive value means the order arrived later than quoted |
| **Buffer** | Extra minutes added to the original estimate |
| **Within five minutes** | An absolute error of five minutes or less, including exactly five |

## 22. Tools and credits

I used JupyterLab, pandas, NumPy, scikit-learn and Matplotlib for the analysis, and Power BI Desktop for the interactive report. The [chart script](scripts/build_readme_charts.py) and [notebooks](notebooks) reproduce the nine figures in this README.

## 23. Author

**Harshvardhan Singh**

- GitHub · [CryptedBlade](https://github.com/CryptedBlade)
- LinkedIn · [linkedin.com/in/harshhhhhh](https://www.linkedin.com/in/harshhhhhh)
- Portfolio · [harshhhhhdata.lovable.app](https://harshhhhhdata.lovable.app)

*Feedback and questions are welcome through GitHub issues.*
