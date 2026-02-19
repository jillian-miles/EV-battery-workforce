#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Sep 23 16:17:21 2025

@author: jillianmiles
"""

##### 


import pandas as pd


# Load Excel file with FIPS and MSA data
msa_data = pd.read_excel("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/area_definitions_m2023.xlsx", dtype=str)

county_data = pd.read_excel("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/county-level-pop-data.xlsx", dtype=str)

df_area = msa_data
df_pop = county_data

ct_zip_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/ct-town-to-planning-region.csv"
zip_data = pd.read_csv(ct_zip_path)

# --- Prep FIPS codes for merge ---
df_area["State FIPS"] = df_area["FIPS code"].astype(str).str.zfill(2)
df_area["County FIPS"] = df_area["County code"].astype(str).str.zfill(3)
df_pop["State FIPS"] = df_pop["STATE"].astype(str).str.zfill(2)
df_pop["County FIPS"] = df_pop["COUNTY"].astype(str).str.zfill(3)

# --- Merge non-CT counties with population ---
df_nonct = df_area[df_area["State abbreviation"] != "CT"].copy()
df_nonct = pd.merge(
    df_nonct,
    df_pop[df_pop["STATE"] != 9],  # CT has STATE=9
    on=["State FIPS", "County FIPS"],
    how="left"
)

# --- Clean column names ---
df_nonct.columns = df_nonct.columns.str.strip()
df_nonct["POPESTIMATE2023"] = pd.to_numeric(df_nonct["POPESTIMATE2023"], errors="coerce")

# --- Compute MSA totals and shares ---
df_nonct["MSA total pop"] = df_nonct.groupby("May 2023 MSA code")["POPESTIMATE2023"].transform("sum")
df_nonct["percent_of_msa"] = df_nonct["POPESTIMATE2023"] / df_nonct["MSA total pop"] * 100

# --- Build result df for non-CT ---
result_counties = df_nonct[[
    "State FIPS","County FIPS","State","State abbreviation",
    "County name (or Township name for the New England states)",
    "May 2023 MSA code","May 2022 MSA name",
    "POPESTIMATE2023","MSA total pop","percent_of_msa"
]].copy()
result_counties['FIPS'] = pd.NA  # Add FIPS column












# Filter Connecticut (STATE == 9)
ct_pop = df_pop[df_pop["STATE"].astype(str) == "9"].copy()

# Rename columns to match result
ct_pop = ct_pop.rename(columns={
    "STNAME": "State",
    "CTYNAME": "County name (or Township name for the New England states)"
})

# Add missing columns
ct_pop["State abbreviation"] = "CT"
ct_pop["POPESTIMATE2023"] = pd.to_numeric(ct_pop["POPESTIMATE2023"], errors="coerce")
ct_pop["May 2023 MSA code"] = "CT_nonMSA"
ct_pop["May 2022 MSA name"] = ct_pop["County name (or Township name for the New England states)"]
ct_pop["MSA total pop"] = ct_pop["POPESTIMATE2023"]
ct_pop["percent_of_msa"] = 100

# Build full 5-digit FIPS (State + County)
ct_pop["FIPS"] = ct_pop["State FIPS"].astype(str).str.zfill(2) + ct_pop["County FIPS"].astype(str).str.zfill(3)

# Keep only columns in the same order as result
ct_pop = ct_pop[result_counties.columns]

# Append CT to result
result = pd.concat([result_counties, ct_pop], ignore_index=True)

resultupd = result[~((result['County FIPS'] == '000') | (result['State abbreviation'] == 'PR'))]

# sort alphabetically by state abbreviation
resultupd = resultupd.sort_values(by="State")

# reset the index
resultupd = resultupd.reset_index(drop=True)
