import pandas as pd


def time_folds(snapshot_dates, valid_dates, horizon_days=90):
    """Return a list of (train_dates, valid_date) pairs.

    A training date is allowed only if its label window
    has ended by the validation date.
    """
    horizon = pd.Timedelta(days=horizon_days)
    folds = []

    for valid in pd.to_datetime(valid_dates):
        train = [d for d in snapshot_dates if d + horizon <= valid]
        if not train:
            raise ValueError(f"No training data for {valid.date()}")

        # Safety check: no label window may run past the validation date
        assert max(train) + horizon <= valid, "label leakage"
        folds.append((train, valid))

    return folds


if __name__ == "__main__":
    dates = pd.date_range("2010-06-01", "2011-09-01", freq="MS")
    valid_dates = ["2010-12-01", "2011-03-01", "2011-06-01"]

    for train, valid in time_folds(dates, valid_dates):
        print(f"valid {valid.date()} | train {train[0].date()} to "
              f"{train[-1].date()} | {len(train)} snapshots")