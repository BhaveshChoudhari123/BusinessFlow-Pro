"""Generate both formats from the same data dictionary used by the UI."""

from pathlib import Path

from .exchange import TEMPLATES, download


def build():
    root = Path(__file__).resolve().parents[2] / "sample_data"
    for fmt, folder in [("csv", "csv"), ("xlsx", "excel")]:
        path = root / folder
        path.mkdir(exist_ok=True, parents=True)
        for k, (keys, line) in TEMPLATES.items():
            rows = [dict(zip(keys.split(), line.split("|")))]
            (path / (k + "." + fmt)).write_bytes(download(k, fmt, rows).body)
        for kind, rows in [
            (
                "expected",
                [
                    dict(
                        name="DEMO-COD",
                        gross=40000,
                        date="2025-01-01",
                        method="Cash on Delivery",
                    ),
                    dict(name="DEMO-B", gross=600000, date="2025-01-01", method="UPI"),
                    dict(
                        name="DEMO-C",
                        gross=360000,
                        date="2025-01-01",
                        method="Bank Transfer",
                    ),
                ],
            ),
            (
                "bank",
                [
                    dict(
                        name="PAYOUT-B",
                        reference="DEMO-B",
                        amount=575000,
                        date="2025-01-02",
                        fees=25000,
                    ),
                    dict(
                        name="PAYOUT-C",
                        reference="DEMO-C",
                        amount=345000,
                        date="2025-01-02",
                        fees=0,
                    ),
                ],
            ),
        ]:
            (path / ("example_" + kind + "." + fmt)).write_bytes(
                download("example", fmt, rows).body
            )


if __name__ == "__main__":
    build()
