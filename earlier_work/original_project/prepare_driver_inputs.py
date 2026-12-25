"""Convert the source GPCC NetCDF subset and WAPDA workbook into analysis CSVs.

Usage: python3 prepare_driver_inputs.py precipitation.nc river_flow.xls
Requires scipy, numpy and xlrd. The exact source links appear in report.html.
"""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file
import xlrd

ROOT = Path(__file__).resolve().parent
REGIONS = {
    "lower_indus": ((24.5, 29.5), (67.5, 71.5)),
    "upper_indus": ((31.5, 35.5), (71.5, 75.5)),
}


def extract_gpcc(path):
    with netcdf_file(path, mmap=False) as source, (ROOT / "gpcc_monthly.csv").open("w", newline="") as output:
        variables = source.variables
        dates = variables["time"]
        assert dates.units.startswith(b"days since ")
        base = date(*map(int, dates.units.decode().split()[2].split("-")))
        lat, lon = variables["lat"][:], variables["lon"][:]
        rain = variables["precip"][:]
        assert variables["precip"].dimensions == ("time", "lat", "lon")
        areas = {}
        for name, ((ymin, ymax), (xmin, xmax)) in REGIONS.items():
            rows = np.flatnonzero((lat >= ymin) & (lat <= ymax))
            cols = np.flatnonzero((lon >= xmin) & (lon <= xmax))
            assert len(rows) and len(cols)
            subset = rain[:, rows][:, :, cols]
            assert np.isfinite(subset).all() and np.min(subset) >= 0
            areas[name] = np.average(subset.mean(axis=2), axis=1, weights=np.cos(np.deg2rad(lat[rows])))
        writer = csv.writer(output)
        writer.writerow(["year", "month", "lower_indus_mm", "upper_indus_mm"])
        for index, t in enumerate(dates[:]):
            day = base + timedelta(days=float(t))
            writer.writerow([day.year, day.month, *(f"{areas[name][index]:.5f}" for name in REGIONS)])


def extract_wapda(path):
    workbook = xlrd.open_workbook(path)
    sheet = workbook.sheet_by_name("GHRAPH")
    assert sheet.cell_value(2, 1) == "INDUS AT TARBELA" and "MANGLA" in sheet.cell_value(2, 5)
    assert sheet.cell_value(3, 3) == sheet.cell_value(3, 7) == "OUTFLOW"
    records = {}
    for row in range(4, sheet.nrows):
        source_date = sheet.cell(row, 0)
        if source_date.ctype != xlrd.XL_CELL_DATE:
            continue
        day = xlrd.xldate_as_datetime(source_date.value, workbook.datemode).date()
        if not date(2023, 10, 1) <= day <= date(2024, 12, 19):
            continue
        assert day not in records
        values = [sheet.cell(row, col) for col in (3, 7)]
        assert all(cell.ctype == xlrd.XL_CELL_NUMBER and cell.value >= 0 for cell in values)
        records[day] = [round(cell.value * 1000, 2) for cell in values]
    assert sorted(records) == [date(2023, 10, 1) + timedelta(days=i) for i in range(446)]
    with (ROOT / "wapda_reservoir_daily.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["date", "tarbela_outflow_cusecs", "mangla_outflow_cusecs"])
        for day, values in sorted(records.items()):
            writer.writerow([day.isoformat(), *values])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gpcc", type=Path)
    parser.add_argument("wapda", type=Path)
    args = parser.parse_args()
    extract_gpcc(args.gpcc)
    extract_wapda(args.wapda)
