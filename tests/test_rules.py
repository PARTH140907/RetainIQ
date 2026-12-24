import pandas as pd
import pytest
from retainiq.folds import time_folds
from retainiq.recommend import recommend


@pytest.mark.parametrize("probability, spend, change, expected", [
    (0.7, 500, 0, "Personalised re-engagement"),
    (0.7, 499, 0, "Low-cost re-engagement"),
    (0.4, 500, 0, "Personal check-in"),
    (0.39, 500, 0, "Loyalty programme"),
    (0.3, 100, -1, "Product recommendations"),
    (0.3, 100, 0, "No special action"),
])
def test_recommendation_boundaries(probability, spend, change, expected):
    assert recommend(probability, spend, change, high_spend=500)[0] == expected


def test_folds_never_use_unfinished_labels():
    dates = pd.date_range("2010-06-01", "2011-09-01", freq="MS")
    folds = time_folds(dates, ["2010-12-01", "2011-03-01", "2011-06-01"])
    assert [len(train) for train, _ in folds] == [4, 7, 10]
    for train, valid in folds:
        assert max(train) + pd.Timedelta(days=90) <= valid