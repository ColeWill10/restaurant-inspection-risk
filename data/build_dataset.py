#### Builds data/chicago_inspections_2011_2014.csv from the files the City of Chicago published with its model.
#### You don't run this in Databricks. It's here so anyone can see how the modeling table was made.
#### To rerun it on a laptop: pip install rdata pandas, then git clone https://github.com/Chicago/food-inspections-evaluation
#### and run: python build_dataset.py path/to/food-inspections-evaluation

import sys
import warnings

import pandas as pd
import rdata

warnings.filterwarnings("ignore")

REPO = sys.argv[1] if len(sys.argv) > 1 else "food-inspections-evaluation"
OUT = "chicago_inspections_2011_2014.csv"


def read_rds(name):
    return rdata.conversion.convert(rdata.parser.parse_file(f"{REPO}/DATA/{name}.Rds"))


food = read_rds("23_food_insp_features")
business = read_rds("24_bus_features")
inspectors = read_rds("19_inspector_assignments")
weather = read_rds("17_mongo_weather_update")
burglary = read_rds("22_burglary_heat")
garbage = read_rds("22_garbageCarts_heat")
sanitation = read_rds("22_sanitationComplaints_heat")

#### Every file joins on the inspection ID. The inspector file spells it differently.
for table in (food, business, inspectors, burglary, garbage, sanitation):
    id_col = "inspectionID" if "inspectionID" in table else "Inspection_ID"
    table["Inspection_ID"] = table[id_col].astype(float).astype("int64")

#### Weather: average of the 3 days before each inspection, the same way the city did it.
weather = weather.sort_values("date", ascending=False).reset_index(drop=True)
weather_cols = [c for c in weather if c != "date"]
three_day = (weather[weather_cols].shift(-1) + weather[weather_cols].shift(-2) + weather[weather_cols].shift(-3)) / 3
three_day["Inspection_Date"] = weather["date"].astype(int)
three_day = three_day.dropna()

business_cols = ["Inspection_ID", "LICENSE_DESCRIPTION", "ageAtInspection", "consumption_on_premises_incidental_activity", "tobacco"]
d = food.merge(business[business_cols], on="Inspection_ID").merge(inspectors[["Inspection_ID", "sanitarian"]], on="Inspection_ID")
d["Inspection_Date"] = d["Inspection_Date"].astype(int)
d = d.merge(three_day, on="Inspection_Date")
for heat, name in [(burglary, "heat_burglary"), (garbage, "heat_garbage"), (sanitation, "heat_sanitation")]:
    d = d.merge(heat[["Inspection_ID", "heat_values"]].dropna().rename(columns={"heat_values": name}), on="Inspection_ID")

#### Keep restaurants and other retail food places, the same filter the city used.
d = d[d["LICENSE_DESCRIPTION"] == "Retail Food Establishment"].sort_values("Inspection_ID").reset_index(drop=True)


def num(col):
    return d[col].astype(float)


#### Dates are stored as days since 1970. Heat values are capped the way the city capped them.
out = pd.DataFrame({
    "inspection_id": d["Inspection_ID"],
    "license": num("License").astype("int64"),
    "inspection_date": pd.to_datetime(d["Inspection_Date"], unit="D").dt.strftime("%Y-%m-%d"),
    "facility_type": d["Facility_Type_Clean"].astype(str),
    "zip": num("Zip").astype("Int64"),
    "critical_found": (num("criticalCount") > 0).astype(int),
    "past_critical": num("pastCritical").clip(upper=1).astype(int),
    "past_serious": num("pastSerious").clip(upper=1).astype(int),
    "years_since_last": num("timeSinceLast").round(4),
    "over_4_years_old": (num("ageAtInspection") > 4).astype(int),
    "serves_alcohol": num("consumption_on_premises_incidental_activity").astype(int),
    "sells_tobacco": num("tobacco").astype(int),
    "temp_max_3day": num("temperatureMax").round(2),
    "burglary_nearby": num("heat_burglary").clip(upper=70).round(3),
    "sanitation_complaints_nearby": num("heat_sanitation").clip(upper=70).round(3),
    "garbage_complaints_nearby": num("heat_garbage").clip(upper=50).round(3),
    "inspector_group": d["sanitarian"].astype(str),
})
out = out.sort_values(["inspection_date", "inspection_id"])
out.to_csv(OUT, index=False)
print(f"wrote {OUT}: {len(out):,} inspections at {out['license'].nunique():,} businesses")
