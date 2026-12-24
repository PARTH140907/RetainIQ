import pandas as pd
import pytest
from retainiq.features import make_features


def transactions(rows):
    """Build a tiny clean table from (invoice, date, amount, is_purchase)."""
    table = pd.DataFrame(rows, columns=["Invoice", "InvoiceDate",
                                        "Amount", "is_purchase"])
    table["InvoiceDate"] = pd.to_datetime(table["InvoiceDate"])
    table["Customer ID"] = 1
    return table


@pytest.fixture
def clean():
    return transactions([
        ("100", "2011-05-01", 100, True),
        ("101", "2011-05-11", 200, True),
        ("102", "2011-05-31", 300, True),
        ("C103", "2011-05-31", -50, False),
    ])


def test_known_values(clean):
    row = make_features(clean, "2011-06-01").iloc[0]
    assert row["recency"] == 1
    assert row["frequency"] == 3
    assert row["monetary"] == 550          # 600 bought, 50 cancelled
    assert row["avg_order_value"] == 200   # gross, before cancellations
    assert row["avg_gap"] == 15            # gaps of 10 and 20 days
    assert row["cancellations"] == 1


def test_future_and_prediction_day_are_ignored(clean):
    later = transactions([("104", "2011-06-01", 999, True),
                          ("105", "2011-07-01", 999, True)])
    pd.testing.assert_frame_equal(
        make_features(clean, "2011-06-01"),
        make_features(pd.concat([clean, later]), "2011-06-01"))


def test_single_purchase_uses_window_as_gap():
    one = transactions([("100", "2011-05-01", 100, True)])
    row = make_features(one, "2011-06-01").iloc[0]
    assert row["avg_gap"] == 180
    assert row["gap_std"] == 180