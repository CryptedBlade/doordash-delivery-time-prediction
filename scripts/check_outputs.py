"""Check the published delivery analysis using the CSVs in this repository."""
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "powerbi_data"


def check_orders():
    orders = pd.read_csv(DATA / "fact_orders.csv", parse_dates=["order_date"])
    assert len(orders) == orders.order_id.nunique() == 8000
    assert not orders.isna().any().any()
    assert orders.order_date.dt.month.unique().tolist() == [3, 4, 5, 6, 7, 8]
    error = orders.delivery_minutes - orders.predicted_minutes
    np.testing.assert_allclose(error, orders.error, atol=1e-10)
    np.testing.assert_allclose(error.abs(), orders.abs_error, atol=1e-10)
    assert orders.delivery_minutes.median() == 31
    for limit, count in [(45, 666), (60, 88)]:
        slow = orders.delivery_minutes.gt(limit)
        assert slow.sum() == count
        assert slow.eq(orders[f"is_over_{limit}"]).all()
    suburbs = orders.city_zone.isin(["suburbs_north", "suburbs_south"])
    assert orders.loc[suburbs, "is_over_45"].sum() == 440
    assert error.abs().le(3).sum() == 4939
    assert error.abs().le(5).sum() == 6850
    return error


def check_scenarios(error):
    scenarios = pd.read_csv(ROOT / "outputs/eta_scenarios.csv")
    assert scenarios.extra_minutes.tolist() == list(range(7))
    for row in scenarios.itertuples():
        adjusted = error - row.extra_minutes
        assert adjusted.gt(5).sum() == row.late_over_5
        assert adjusted.abs().le(5).sum() == row.within_5
        assert adjusted.lt(-5).sum() == row.early_over_5
        np.testing.assert_allclose(adjusted.abs().mean(), row.mae, atol=1e-10)


def check_model(error):
    models = pd.read_csv(DATA / "model_comparison.csv")
    pd.testing.assert_frame_equal(
        models[["model", "mae"]], pd.read_csv(ROOT / "outputs/model_comparison.csv")
    )
    scores = models.set_index("model").mae
    assert scores.idxmin() == "Gradient Boosting"
    assert round(error.abs().mean(), 2) == scores["Gradient Boosting"]
    assert round(100 * (1 - error.abs().mean() / scores["Baseline"]), 1) == 58.7
    drivers = pd.read_csv(ROOT / "outputs/feature_importance.csv")
    shown = drivers[drivers.mae_increase.round(2) > 0].reset_index(drop=True)
    pd.testing.assert_frame_equal(shown, pd.read_csv(DATA / "feature_importance.csv"))

    predictions = pd.read_csv(ROOT / "predictions.csv")
    assert list(predictions) == ["order_id", "predicted_minutes"]
    assert len(predictions) == predictions.order_id.nunique() == 2000
    assert np.isfinite(predictions.predicted_minutes).all()
    assert predictions.predicted_minutes.gt(0).all()
    test = ROOT / "data/raw/deliveries_test.csv"
    if test.exists():
        assert predictions.order_id.equals(pd.read_csv(test).order_id)


def check_report():
    """Check the PBIR layout saved by Power BI Desktop in this report."""
    path = ROOT / "dashboards/DoorDash_Delivery_Analytics.pbix"
    with ZipFile(path) as report:
        assert report.testzip() is None
        folder = "Report/definition/pages/"
        pages = json.loads(report.read(folder + "pages.json"))
        assert len(set(pages["pageOrder"])) == 5
        assert pages["activePageName"] == pages["pageOrder"][0]
        for page_id, title in zip(pages["pageOrder"], [
            "Delivery Overview", "What Slows Deliveries", "Model Performance",
            "Delay Hotspots", "ETA Policy Lab",
        ]):
            page = folder + page_id + "/"
            assert json.loads(report.read(page + "page.json"))["displayName"] == title
            visuals = [
                name for name in report.namelist()
                if name.startswith(page) and name.endswith("/visual.json")
            ]
            assert visuals, title
            for name in visuals:
                visual = json.loads(report.read(name))["visual"]
                query = visual.get("query", {}).get("queryState", {})
                fields = [
                    item["nativeQueryRef"].casefold()
                    for role in query.values() for item in role["projections"]
                ]
                assert len(fields) == len(set(fields)), f"Duplicate field in {name}"


if __name__ == "__main__":
    errors = check_orders()
    check_scenarios(errors)
    check_model(errors)
    check_report()
    print("Verified five report pages, 8,000 orders, seven ETA scenarios, model tables and 2,000 predictions.")

