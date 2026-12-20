# DoorDash Delivery Time Prediction

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Gradient%20Boosting-F7931E?logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![Status](https://img.shields.io/badge/MAE-3.22%20min-FF3008)

Predicting how many minutes a food delivery will take, explaining what makes deliveries slow, and designing a 3-page Power BI dashboard for the results.

| Baseline error | Model error | Improvement | Orders analysed |
|---|---|---|---|
| 7.79 min | **3.22 min** | **59% lower** | 8,000 train, 2,000 test |

## The Problem

DoorDash shows customers an estimated delivery time at checkout. A flat average estimate is often far off, and late deliveries lead to refunds and bad reviews. The goal is a model that predicts delivery time from what is known when the order is placed, and a clear explanation of what slows deliveries down.

Project brief and data: [DataCareerSchool, Delivery Time Prediction](https://www.datacareerschool.com/datalabs/delivery-time-prediction).

## Workflow

```mermaid
flowchart LR
    A[Raw orders<br/>8,000 train / 2,000 test] --> B[Exploration]
    B --> C[Cleaning and<br/>feature engineering]
    C --> D[Baseline and<br/>model comparison]
    D --> E[Explanation and<br/>error analysis]
    E --> F[predictions.csv]
    D --> G[Out-of-fold<br/>predictions]
    G --> H[Power BI<br/>dashboard]
```

## Dashboard

Three-page dashboard design on a dark canvas with the DoorDash red (`#FF3008`) as the highlight colour, with slicers for city zone, weather and courier vehicle. The Power BI build is in progress.

### 1. Delivery Overview
How long orders take and when deliveries slow down: median delivery time, order volume, share of slow orders, time by hour and weekday, and a distribution by time band.

![Delivery Overview](docs/screenshots/01_delivery_overview.png)

### 2. What Slows Deliveries
Distance, restaurant prep time, weather, vehicle and city zone, alongside the model's factor ranking.

![What Slows Deliveries](docs/screenshots/02_what_slows_deliveries.png)

### 3. Model Performance
Model comparison, accuracy bands and the weak spot: very long delays.

![Model Performance](docs/screenshots/03_model_performance.png)

The data for the dashboard is exported to `powerbi_data/` by notebook 05.

## Key Findings

- The median delivery takes **31 minutes**. 8.3% of orders take over 45 minutes and 1.1% take over an hour.
- **Distance** is the strongest driver: a median of 25 minutes under 2 km against 46 minutes beyond 8 km.
- **Suburbs are slowest** (38 to 39 minutes) and downtown fastest (28), because suburb orders travel 6 to 7 km against 1.9 km downtown.
- **Heavy rain** adds about 5 minutes compared with clear weather (35 against 30).
- **Lunch and dinner peaks** add about 3 minutes (32 against 29), and weekends run about 2 minutes slower.
- Indian and sushi restaurants have the longest prep times (about 18 minutes).

![Delivery time distribution](outputs/figures/delivery_time_distribution.png)

## Data Handling Choices

| Issue | Choice | Reason |
|---|---|---|
| 37 orders over 90 minutes (0.46%) | Kept | Plausible real delays, and late orders matter to the business |
| Missing weather (228 rows) | Labelled `unknown` | Keeps the rows without guessing |
| Missing courier trips (329 rows) | Median fill inside the model pipeline, plus a missing flag | The median is learned from training folds only, so no information leaks |
| Very large courier trip counts (up to 45,151) | Log transform | Compresses the long tail |

## Features

- **Time:** order hour, day of week, weekend flag, lunch and dinner peak flag
- **Physical estimate:** travel minutes from distance and vehicle speed, and prep time plus travel time
- **Assumed speeds:** bike 15 km/h, scooter 22 km/h, car 28 km/h. These are assumptions, not values from the data.

No feature is calculated from the delivery time, so there is no target leakage.

## Validation and Models

5-fold cross-validation with a fixed random seed. Error is measured as mean absolute error (MAE) in minutes.

| Model | MAE (minutes) |
|---|---|
| Baseline (predict the average) | 7.79 |
| Random Forest | 3.55 |
| Linear Regression | 3.32 |
| **Gradient Boosting (chosen)** | **3.22** |

Gradient Boosting is only slightly ahead of Linear Regression (0.10 minutes). 61.7% of orders are predicted within 3 minutes and 85.6% within 5 minutes.

## What Drives Delivery Time

Each factor was shuffled on a 20% hold-out set (MAE 3.08) to see how much worse the model became.

| Factor | Increase in MAE (minutes) |
|---|---|
| Distance | 5.44 |
| Restaurant prep time | 3.59 |
| Courier vehicle | 1.16 |
| Time of day | 0.56 |
| Items and order value | 0.40 |
| Weather | 0.38 |
| Courier experience | 0.12 |
| Day of week | 0.05 |
| City zone | 0.04 |
| Cuisine | 0.00 |

City zone and cuisine add little once distance and prep time are known.

![Feature importance](outputs/figures/feature_importance.png)

## Where the Model Makes Its Largest Errors

| Actual delivery time | Average error (minutes) |
|---|---|
| Up to 25 | 2.80 |
| 26 to 35 | 2.53 |
| 36 to 45 | 2.78 |
| 46 to 60 | 3.24 |
| Over 60 | 48.9 |

Rare, very long delays are the main weakness: the model underpredicts the 88 orders over 60 minutes by about 49 minutes on average. The available columns do not explain these delays.

## Limitations and Next Steps

- Live data such as courier assignment delays or restaurant order queues might help predict long delays.
- Courier vehicle and experience are treated as known at order time, as the dataset describes an assigned courier. In a live system, assignment may happen later.
- Training and test orders come from the same period, so performance on future months is untested.
- Vehicle speeds in the travel-time feature are assumptions.

## Repository Structure

```
notebooks/
  01_data_exploration.ipynb
  02_cleaning_features.ipynb
  03_modelling.ipynb
  04_explain_predict.ipynb
  05_powerbi_exports.ipynb
powerbi_data/         # CSV files read by the dashboard
docs/screenshots/     # dashboard images
outputs/
  figures/
  model_comparison.csv
predictions.csv       # predicted_minutes for all 2,000 test orders
requirements.txt
```

## How to Run

1. Download the datasets from the project page and place both CSV files in `data/raw/`.
2. Create the folders `data/processed/`, `outputs/figures/` and `powerbi_data/`.
3. Install the libraries: `pip install -r requirements.txt`
4. Run the notebooks in order, 01 to 05.

## Author

Harshvardhan Singh · [GitHub](https://github.com/CryptedBlade) · [LinkedIn](https://linkedin.com/in/harshhhhhh) · [Portfolio](https://harshhhhhdata.lovable.app)
