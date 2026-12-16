# DoorDash Delivery Time Prediction

Predicting how many minutes a food delivery will take, and explaining what makes deliveries slow.

**Result:** mean absolute error (MAE) of **3.22 minutes** in 5-fold cross-validation, **59% lower** than always predicting the average (7.79 minutes).

## The Problem

A flat average delivery estimate is often far off, and late deliveries lead to refunds and bad reviews. The goal is a better estimate for each order.

Project brief and data: [DataCareerSchool, Delivery Time Prediction](https://www.datacareerschool.com/datalabs/delivery-time-prediction). The data covers 8,000 training orders and 2,000 test orders from March to August 2025.

## Workflow

```mermaid
flowchart LR
    A[Raw orders] --> B[Exploration]
    B --> C[Feature engineering]
    C --> D[Model comparison]
    D --> E[Explanation and error analysis]
    E --> F[predictions.csv]
```

## Data Exploration

- The median delivery takes 31 minutes. The longest took 139.
- Distance (correlation 0.53) and restaurant prep time (0.41) have the strongest straight-line links with delivery time.
- Suburb orders are slowest (38 to 39 minutes median) and downtown fastest (28).
- Heavy rain has a median of 35 minutes, against 30 in clear weather.
- Lunch and dinner hours are slower than most other hours.

![Delivery time distribution](outputs/figures/delivery_time_distribution.png)

## Data Handling Choices

| Issue | Choice | Reason |
|---|---|---|
| 37 orders over 90 minutes (0.46%) | Kept | Plausible real delays, and late orders matter to the business |
| Missing weather (228 rows) | Labelled `unknown` | Keeps the rows without guessing |
| Missing courier trips (329 rows) | Median fill inside the model pipeline, plus a missing flag | The median is learned from training folds only |
| Very large courier trip counts (up to 45,151) | Log transform | Compresses the long tail |

## Features

- **Time:** order hour, day of week, weekend flag, lunch and dinner peak flag
- **Physical estimate:** travel minutes from distance and vehicle speed, and prep time plus travel time
- **Assumed speeds:** bike 15 km/h, scooter 22 km/h, car 28 km/h. These are assumptions, not values from the data.

No feature is calculated from the delivery time.

## Validation and Models

5-fold cross-validation with a fixed random seed.

| Model | MAE (minutes) |
|---|---|
| Baseline (predict the average) | 7.79 |
| Random Forest | 3.55 |
| Linear Regression | 3.32 |
| **Gradient Boosting (chosen)** | **3.22** |

Gradient Boosting is only slightly ahead of Linear Regression (0.10 minutes).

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

City zone and cuisine add little once distance and prep time are known. Suburb orders travel farther (6.2 to 6.8 km median, against 1.9 km downtown), and Indian and sushi restaurants take longer to prepare (about 18 minutes).

![Feature importance](outputs/figures/feature_importance.png)

## Where the Model Makes Its Largest Errors

| Actual delivery time | Average error (minutes) |
|---|---|
| 0 to 25 | 2.78 |
| 26 to 35 | 2.57 |
| 36 to 45 | 2.41 |
| 46 to 60 | 3.55 |
| Over 60 | 50.89 |

Rare, very long delays are the main weakness: the model underpredicts every hold-out order over 60 minutes. The worst case took 137 minutes against a prediction of 30. The available columns do not explain these delays.

## Limitations and Next Steps

- Live data such as courier assignment delays or restaurant order queues might help predict long delays.
- Courier vehicle and experience are treated as known at order time, as the dataset describes an assigned courier. In a live system, assignment may happen later.
- The test period matches the training period, so performance on future months is untested.

## Repository Structure

```
notebooks/
  01_data_exploration.ipynb
  02_cleaning_features.ipynb
  03_modelling.ipynb
  04_explain_predict.ipynb
outputs/
  figures/
  model_comparison.csv
predictions.csv
requirements.txt
```

## How to Run

1. Download the datasets from the project page and place both CSV files in `data/raw/`.
2. Create the folders `data/processed/` and `outputs/figures/`.
3. Install the libraries: `pip install -r requirements.txt`
4. Run the notebooks in order, 01 to 04.

## Author

Harshvardhan Singh · [GitHub](https://github.com/CryptedBlade) · [LinkedIn](https://linkedin.com/in/harshhhhhh) · [Portfolio](https://harshhhhhdata.lovable.app)
