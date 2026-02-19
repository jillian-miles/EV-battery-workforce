#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Oct 26 12:55:48 2025

@author: jillianmiles
"""

## OCT ANALYSIS OF AREAS


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Feb 19 16:29:41 2025

@author: jillianmiles
"""
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import geopandas as gpd
import os

from OCT_County_Maps import county_output_with_metrics25_SKBA, county_output_with_metrics50_SKBA, county_output_with_metrics75_SKBA, county_output_with_metrics90_SKBA
from OCT_County_Maps import county_output_with_metrics25_ultium, county_output_with_metrics50_ultium, county_output_with_metrics75_ultium, county_output_with_metrics90_ultium
#from OCT_County_Maps import # SOMETHING ELSE HERE   MSAandNonOccData

from SEPT_MAPS import output_with_metrics25_SKBA, output_with_metrics50_SKBA, output_with_metrics75_SKBA, output_with_metrics90_SKBA
from SEPT_MAPS import output_with_metrics25_ultium, output_with_metrics50_ultium, output_with_metrics75_ultium, output_with_metrics90_ultium
from SEPT_MAPS import MSAandNonOccData

from SEPT_MAPS import labor_demand_distributions_plant2, labor_demand_distributions_plant1

labor_demand_distributions_SKBA = labor_demand_distributions_plant2
labor_demand_distributions_ultium = labor_demand_distributions_plant1



# Define file path
file_path_argonne_MSA = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Argonne - with MSAs - OCT 26 update.xlsx"




# Read the Excel file (assuming MSA Code is in a sheet named 'Sheet1', adjust if necessary)
Gigafactory_only_MSAs = pd.read_excel(file_path_argonne_MSA, sheet_name="Filtered - all giga new", dtype={"MSA Code (based on city/state)": str})
All_Battery_Investments_MSAs = pd.read_excel(file_path_argonne_MSA, sheet_name="Filtered - no mines", dtype={"MSA Code (based on city/state)": str})

# Extract unique MSA Codes, drop NaNs, and ensure they are strings (if necessary)
MSA_codes_to_include = Gigafactory_only_MSAs['MSA Code (based on city/state)'].dropna().unique().tolist()
msa_all_occ = MSAandNonOccData[MSAandNonOccData["OCC_CODE"] == "00-0000"]
msa_all_occ_announcements = msa_all_occ[msa_all_occ['AREA'].astype(str).isin(MSA_codes_to_include)]



# Read the Excel file (assuming MSA Code is in a sheet named 'Sheet1', adjust if necessary)
Gigafactory_only_COUNTYs = pd.read_excel(file_path_argonne_MSA, sheet_name="Filtered - all giga new", dtype={"County State": str})

# Extract unique MSA Codes, drop NaNs, and ensure they are strings (if necessary)
COUNTY_codes_to_include = Gigafactory_only_MSAs['County State'].dropna().unique().tolist()


#come back here and get county population data? 



# Filter the first DataFrame
announcements_data_25_SKBA = output_with_metrics25_SKBA[output_with_metrics25_SKBA['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_50_SKBA = output_with_metrics50_SKBA[output_with_metrics50_SKBA['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_75_SKBA = output_with_metrics75_SKBA[output_with_metrics75_SKBA['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_90_SKBA = output_with_metrics90_SKBA[output_with_metrics90_SKBA['AREA'].astype(str).isin(MSA_codes_to_include)]

announcements_data_25_ultium = output_with_metrics25_ultium[output_with_metrics25_ultium['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_50_ultium = output_with_metrics50_ultium[output_with_metrics50_ultium['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_75_ultium = output_with_metrics75_ultium[output_with_metrics75_ultium['AREA'].astype(str).isin(MSA_codes_to_include)]
announcements_data_90_ultium = output_with_metrics90_ultium[output_with_metrics90_ultium['AREA'].astype(str).isin(MSA_codes_to_include)]

# Convert AREA columns to strings for consistency
output_area_values_25_SKBA = announcements_data_25_SKBA['AREA'].astype(str).unique()
output_area_values_50_SKBA = announcements_data_50_SKBA['AREA'].astype(str).unique()
output_area_values_75_SKBA = announcements_data_75_SKBA['AREA'].astype(str).unique()
output_area_values_90_SKBA = announcements_data_90_SKBA['AREA'].astype(str).unique()

output_area_values_25_ultium = announcements_data_25_ultium['AREA'].astype(str).unique()
output_area_values_50_ultium = announcements_data_50_ultium['AREA'].astype(str).unique()
output_area_values_75_ultium = announcements_data_75_ultium['AREA'].astype(str).unique()
output_area_values_90_ultium = announcements_data_90_ultium['AREA'].astype(str).unique()





# Filter the first DataFrame
county_announcements_data_25_SKBA = county_output_with_metrics25_SKBA[county_output_with_metrics25_SKBA['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_50_SKBA = county_output_with_metrics50_SKBA[county_output_with_metrics50_SKBA['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_75_SKBA = county_output_with_metrics75_SKBA[county_output_with_metrics75_SKBA['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_90_SKBA = county_output_with_metrics90_SKBA[county_output_with_metrics90_SKBA['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]

county_announcements_data_25_ultium = county_output_with_metrics25_ultium[county_output_with_metrics25_ultium['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_50_ultium = county_output_with_metrics50_ultium[county_output_with_metrics50_ultium['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_75_ultium = county_output_with_metrics75_ultium[county_output_with_metrics75_ultium['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]
county_announcements_data_90_ultium = county_output_with_metrics90_ultium[county_output_with_metrics90_ultium['AREA_MATCH_2'].astype(str).isin(COUNTY_codes_to_include)]

# Convert AREA columns to strings for consistency
county_output_area_values_25_SKBA = county_announcements_data_25_SKBA['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_50_SKBA = county_announcements_data_50_SKBA['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_75_SKBA = county_announcements_data_75_SKBA['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_90_SKBA = county_announcements_data_90_SKBA['AREA_MATCH_2'].astype(str).unique()

county_output_area_values_25_ultium = county_announcements_data_25_ultium['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_50_ultium = county_announcements_data_50_ultium['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_75_ultium = county_announcements_data_75_ultium['AREA_MATCH_2'].astype(str).unique()
county_output_area_values_90_ultium = county_announcements_data_90_ultium['AREA_MATCH_2'].astype(str).unique()












'''
# Find missing MSA codes
missing_MSA_codes = [code for code in MSA_codes_to_include if code not in announcements_data_25_SKBA and code not in announcements_data_75_ultium]

# Print missing MSA codes
print("MSA codes not found in either dataset:", missing_MSA_codes)



#save those to csv
#high_sim_announcements_all_data.to_csv("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/high_sim_all_data_all_investments.csv", index=False)
#low_sim_announcements_all_data.to_csv("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/low_sim_all_data_all_investments.csv", index=False)
'''




# for both high and low sim all data I want to do the following:
    
    # make a new df called "summary stats" or something like that
    # for each individual AREA Code there should be several lines, I want to pull the following for each AREA and include in new DF
        # number of rows where col '# qualified occupations' is 0, and the related OCC_Code for those rows
        # highest 'Median Posterior Supply Needed (%)' and the associated OCC_Code for that row (not including infs)
        # highest '90th Percentile Posterior Supply Needed (%)' and the associated OCC_Code for that row (not including infs)
        # average Median Posterior Supply Needed (%) across all rows in that Area not including INFs
        # average 90th Percentile Posterior Supply Needed (%) across all rows in that Area not including INFs
        # a new column where if every (non-inf) % needed for Median is below 20% has Y, otherwise N
        # a new column where if every (non-inf) % needed for Median is below 10% has Y, otherwise N
        # a new column where if every (non-inf) % needed for 90th is below 20% has Y, otherwise N
        # a new column where if every (non-inf) % needed for 90th is below 10% has Y, otherwise N

def generate_summary_stats(df):
    def safe_max(series):
        """Return max value excluding 'inf', or NaN if no valid values exist."""
        finite_values = series.replace([np.inf, -np.inf], np.nan).dropna()
        return finite_values.max() if not finite_values.empty else np.nan

    def safe_mean(series):
        """Return mean excluding 'inf', or NaN if no valid values exist."""
        finite_values = series.replace([np.inf, -np.inf], np.nan).dropna()
        return finite_values.mean() if not finite_values.empty else np.nan

    summary_list = []

    for area, group in df.groupby("AREA"):
        # Rows where '# qualified occupations' is 0
        zero_qual_rows = group[group['# qualified jobs'] == 0]
        num_zero_qual = len(zero_qual_rows)
        occ_codes_zero_qual = zero_qual_rows['OCC_CODE'].unique().tolist()

        # Highest 'Median Posterior Supply Needed (%)' & associated OCC_Code (excluding inf)
        max_median_supply = safe_max(group['50th supply needed (%)'])
        occ_max_median = group.loc[group['50th supply needed (%)'] == max_median_supply, 'OCC_CODE'].values[0] if pd.notna(max_median_supply) else None

        # Highest '90th Percentile Posterior Supply Needed (%)' & associated OCC_Code (excluding inf)
        max_90th_supply = safe_max(group['90th supply needed (%)'])
        occ_max_90th = group.loc[group['90th supply needed (%)'] == max_90th_supply, 'OCC_CODE'].values[0] if pd.notna(max_90th_supply) else None

        # Averages excluding inf
        avg_median_supply = safe_mean(group['50th supply needed (%)'])
        avg_90th_supply = safe_mean(group['90th supply needed (%)'])

        # Counts of jobs over 20%
        count_median_over_20 = (group['50th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() > 20).sum()
        count_90th_over_20 = (group['90th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() > 20).sum()

        # Flags for thresholds
        all_median_below_20 = count_median_over_20 == 0
        all_median_below_10 = (group['50th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() < 10).all()
        all_90th_below_20 = count_90th_over_20 == 0
        all_90th_below_10 = (group['90th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() < 10).all()

        summary_list.append({
            "AREA": area,
            "Num Zero Qual Occ": num_zero_qual,
            "OCC Codes Zero Qual": occ_codes_zero_qual,
            "Max Median Supply Needed (%)": max_median_supply,
            "OCC Code Max Median": occ_max_median,
            "Max 90th Supply Needed (%)": max_90th_supply,
            "OCC Code Max 90th": occ_max_90th,
            "Avg Median Supply Needed (%)": avg_median_supply,
            "Avg 90th Supply Needed (%)": avg_90th_supply,
            "Count Median > 20%": count_median_over_20,
            "Count 90th > 20%": count_90th_over_20,
            "All Median < 20%": "Y" if all_median_below_20 else "N",
            "All Median < 10%": "Y" if all_median_below_10 else "N",
            "All 90th < 20%": "Y" if all_90th_below_20 else "N",
            "All 90th < 10%": "Y" if all_90th_below_10 else "N"
        })

    return pd.DataFrame(summary_list)

# Generate summary stats for high and low similarity datasets
summary_stats_announcements_25_SKBA = generate_summary_stats(announcements_data_25_SKBA)
summary_stats_announcements_50_SKBA = generate_summary_stats(announcements_data_50_SKBA)
summary_stats_announcements_75_SKBA = generate_summary_stats(announcements_data_75_SKBA)
summary_stats_announcements_90_SKBA = generate_summary_stats(announcements_data_90_SKBA)

summary_stats_announcements_25_ultium = generate_summary_stats(announcements_data_25_ultium)
summary_stats_announcements_50_ultium = generate_summary_stats(announcements_data_50_ultium)
summary_stats_announcements_75_ultium = generate_summary_stats(announcements_data_75_ultium)
summary_stats_announcements_90_ultium = generate_summary_stats(announcements_data_90_ultium)





def generate_summary_stats_county(df):
    def safe_max(series):
        """Return max value excluding 'inf', or NaN if no valid values exist."""
        finite_values = series.replace([np.inf, -np.inf], np.nan).dropna()
        return finite_values.max() if not finite_values.empty else np.nan

    def safe_mean(series):
        """Return mean excluding 'inf', or NaN if no valid values exist."""
        finite_values = series.replace([np.inf, -np.inf], np.nan).dropna()
        return finite_values.mean() if not finite_values.empty else np.nan

    summary_list = []

    for area, group in df.groupby("AREA_MATCH_2"):
        # Rows where '# qualified occupations' is 0
        zero_qual_rows = group[group['# qualified jobs'] == 0]
        num_zero_qual = len(zero_qual_rows)
        occ_codes_zero_qual = zero_qual_rows['OCC_CODE'].unique().tolist()

        # Highest 'Median Posterior Supply Needed (%)' & associated OCC_Code (excluding inf)
        max_median_supply = safe_max(group['50th supply needed (%)'])
        occ_max_median = group.loc[group['50th supply needed (%)'] == max_median_supply, 'OCC_CODE'].values[0] if pd.notna(max_median_supply) else None

        # Highest '90th Percentile Posterior Supply Needed (%)' & associated OCC_Code (excluding inf)
        max_90th_supply = safe_max(group['90th supply needed (%)'])
        occ_max_90th = group.loc[group['90th supply needed (%)'] == max_90th_supply, 'OCC_CODE'].values[0] if pd.notna(max_90th_supply) else None

        # Averages excluding inf
        avg_median_supply = safe_mean(group['50th supply needed (%)'])
        avg_90th_supply = safe_mean(group['90th supply needed (%)'])

        # Counts of jobs over 20%
        count_median_over_20 = (group['50th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() > 20).sum()
        count_90th_over_20 = (group['90th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() > 20).sum()

        # Flags for thresholds
        all_median_below_20 = count_median_over_20 == 0
        all_median_below_10 = (group['50th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() < 10).all()
        all_90th_below_20 = count_90th_over_20 == 0
        all_90th_below_10 = (group['90th supply needed (%)'].replace([np.inf, -np.inf], np.nan).dropna() < 10).all()

        summary_list.append({
            "AREA": area,
            "Num Zero Qual Occ": num_zero_qual,
            "OCC Codes Zero Qual": occ_codes_zero_qual,
            "Max Median Supply Needed (%)": max_median_supply,
            "OCC Code Max Median": occ_max_median,
            "Max 90th Supply Needed (%)": max_90th_supply,
            "OCC Code Max 90th": occ_max_90th,
            "Avg Median Supply Needed (%)": avg_median_supply,
            "Avg 90th Supply Needed (%)": avg_90th_supply,
            "Count Median > 20%": count_median_over_20,
            "Count 90th > 20%": count_90th_over_20,
            "All Median < 20%": "Y" if all_median_below_20 else "N",
            "All Median < 10%": "Y" if all_median_below_10 else "N",
            "All 90th < 20%": "Y" if all_90th_below_20 else "N",
            "All 90th < 10%": "Y" if all_90th_below_10 else "N"
        })

    return pd.DataFrame(summary_list)




summary_stats_announcements_25_SKBA_county = generate_summary_stats_county(county_announcements_data_25_SKBA)
summary_stats_announcements_50_SKBA_county = generate_summary_stats_county(county_announcements_data_50_SKBA)
summary_stats_announcements_75_SKBA_county = generate_summary_stats_county(county_announcements_data_75_SKBA)
summary_stats_announcements_90_SKBA_county = generate_summary_stats_county(county_announcements_data_90_SKBA)

summary_stats_announcements_25_ultium_county = generate_summary_stats_county(county_announcements_data_25_ultium)
summary_stats_announcements_50_ultium_county = generate_summary_stats_county(county_announcements_data_50_ultium)
summary_stats_announcements_75_ultium_county = generate_summary_stats_county(county_announcements_data_75_ultium)
summary_stats_announcements_90_ultium_county = generate_summary_stats_county(county_announcements_data_90_ultium)





#save those to csv
#high_sim_summary_stats.to_csv("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/high_sim_summary_stats_all_investments.csv", index=False)
#low_sim_summary_stats.to_csv("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/low_sim_summary_stats_all_investments.csv", index=False)


# Shapefile path
shapefile_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/msa_groups_48_updateCT.shp"

# Output directories
map_output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-aug-25/announcement maps"
heatmap_output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/heatmaps-msa"

os.makedirs(map_output_dir, exist_ok=True)
os.makedirs(heatmap_output_dir, exist_ok=True)


from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import os
import textwrap

# Define custom blue → white → red gradient
colors = [
    (0.0, 0.0, 0.3),
    (0.4, 0.6, 1.0),
    (1.0, 1.0, 1.0),
    (1.0, 0.6, 0.6),
    (1.0, 0.3, 0.3),
    (1.0, 0.0, 0.0),
    (0.6, 0.0, 0.0),
    (0.4, 0.0, 0.0),
]
cmap = LinearSegmentedColormap.from_list("custom_blue_white_red", colors, N=256)
norm = TwoSlopeNorm(vmin=0, vcenter=20, vmax=200)

def plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col, value_label):
    # Determine correct labor demand dataset
    if label_clean.lower() == "skba":
        labor_demand_data = labor_demand_distributions_SKBA
        plant_model = "Plant 2 Labor Intensive Model"
    else:
        labor_demand_data = labor_demand_distributions_ultium
        plant_model = "Plant 1 Engineering Intensive Model"

    # === 1. Prepare MSA ordering (Y-axis) ===
    msa_pop = msa_all_occ_announcements[["AREA_TITLE", "TOT_EMP"]].drop_duplicates()
    heatmap_data = announcement_data.pivot(index="AREA_TITLE", columns="OCC_CODE", values=value_col)
    heatmap_data = heatmap_data.merge(msa_pop, left_index=True, right_on="AREA_TITLE", how="left")
    heatmap_data = heatmap_data.sort_values(by="TOT_EMP", ascending=False).set_index("AREA_TITLE")
    heatmap_data = heatmap_data.drop(columns="TOT_EMP")

    # === 2. Build occupation labels with demand stats ===
    occ_labels_df = announcement_data[["OCC_CODE", "SOC Name"]].drop_duplicates()

    def wrap_text(text, width=15, max_lines=5):
        lines = textwrap.wrap(text, width=width)[:max_lines]
        return '\n'.join(lines)

    demand_stats = labor_demand_data[["SOC Code", "50th", "90th"]].rename(columns={"SOC Code": "OCC_CODE"})
    occ_labels_df = occ_labels_df.merge(demand_stats, on="OCC_CODE", how="left")
    occ_labels_df["wrapped_desc"] = occ_labels_df["SOC Name"].apply(lambda x: wrap_text(x))

    if "50th supply needed (%)" in value_col:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["50th"].astype(int).astype(str) + ")"
        )
    else:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["90th"].astype(int).astype(str) + ")"
        )

    label_map = dict(zip(occ_labels_df["OCC_CODE"], occ_labels_df["label"]))

    # === 3. Order X-axis by demand ===
    if "50th supply needed (%)" in value_col:
        demand_order = occ_labels_df.sort_values("50th", ascending=False)["OCC_CODE"].tolist()
    else:
        demand_order = occ_labels_df.sort_values("90th", ascending=False)["OCC_CODE"].tolist()

    heatmap_data = heatmap_data[[col for col in demand_order if col in heatmap_data.columns]]
    heatmap_data.columns = [label_map.get(col, col) for col in heatmap_data.columns]
    cmap.set_bad(color='lightgray')  # light gray for NaNs

    # === Plot heatmap ===
    plt.figure(figsize=(max(14, len(heatmap_data.columns) * 0.8), 8))
    ax = sns.heatmap(
        heatmap_data,
        cmap=cmap,
        norm=norm,
        linewidths=0.5,
        annot=False,
        cbar_kws={
            "label": "Labor Supply Strain (%)",
            "ticks": [0, 10, 20, 50, 100, 150, 200],  # add tick at 10
            "orientation": "vertical"
        }
    )
    # Rotate colorbar label to face inward
    cbar = ax.collections[0].colorbar
    cbar.set_label("Labor Supply Strain (%)", rotation=270, labelpad=15)  # 270° makes it face inward
    

    plt.xlabel("Occupation (with Demand)")
    plt.ylabel("Location (MSA, sorted by population)")
    
    threshold_map = {25: "Low", 50: "Medium", 75: "High", 90: "Very High"}
    threshold_text = threshold_map.get(int(threshold_code), f"{threshold_code}%")  # ensure it's int

    
    # Dynamic multi-line title
    demand_type = "Baseline" if "50th supply needed (%)" in value_col else "High"
    plt.title(
        f"Heatmaps of Labor Supply Strain for Occupations of Interest at Prospective Gigafactory Sites\n"
        f"{demand_type} Demand based on {plant_model}\n"
        f"{threshold_text} Similarity Threshold ({threshold_code}%)"
    )
    
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0, ha='center', fontsize=7)
    plt.subplots_adjust(bottom=0.3)

    suffix = "Baseline Demand" if "50th supply needed (%)" in value_col else "High Demand"
    heatmap_save_path = os.path.join(
        heatmap_output_dir,
        f"UPDATED_heatmap_{suffix}_{threshold_code}_{label_clean}-NEW.png"
    )
    plt.tight_layout()
    plt.savefig(heatmap_save_path, bbox_inches="tight")
    plt.close()



# Threshold label mapping
similarity_label_map = {
    "25": "low similarity threshold (25%)",
    "50": "medium similarity threshold (50%)",
    "75": "high similarity threshold (75%)",
    "90": "very high similarity threshold (90%)"
}


datasets = [
    ("25_SKBA", summary_stats_announcements_25_SKBA, announcements_data_25_SKBA),
    ("50_SKBA", summary_stats_announcements_50_SKBA, announcements_data_50_SKBA),
    ("75_SKBA", summary_stats_announcements_75_SKBA, announcements_data_75_SKBA),
    ("90_SKBA", summary_stats_announcements_90_SKBA, announcements_data_90_SKBA),
    ("25_ultium", summary_stats_announcements_25_ultium, announcements_data_25_ultium),
    ("50_ultium", summary_stats_announcements_50_ultium, announcements_data_50_ultium),
    ("75_ultium", summary_stats_announcements_75_ultium, announcements_data_75_ultium),
    ("90_ultium", summary_stats_announcements_90_ultium, announcements_data_90_ultium),
]


# Run everything
for full_label, summary_stats, announcement_data in datasets:
    threshold_code, dataset_code = full_label.split("_")
    similarity_desc = similarity_label_map.get(threshold_code, "unknown similarity threshold")
    label_clean = dataset_code  # e.g. "SKBA" or "ultium"

    print(f"Generating plots for: {label_clean} ({similarity_desc})")

    #plot_high_sim_map(shapefile_path, summary_stats, label_clean, similarity_desc)

    plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="50th supply needed (%)",
                 value_label="Baseline")

    plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="90th supply needed (%)",
                 value_label="High")




from county_scaled_populations import resultupd

#Make new column which combines "County Name" with "State Abbreviation" to look like ZZ County, YY, call it "AREA_MATCH_2"

#make new df with only cols  "AREA_MATCH_2" and "Population Estimate" where "AREA_MATCH_2" is in COUNTY_codes_to_include


# 1. Create a new column combining County Name and State Abbreviation
resultupd['AREA_MATCH_2'] = resultupd['County name'] + ', ' + resultupd['State abbreviation']

# 2. Filter to only include counties in COUNTY_codes_to_include
county_pop_announcements = resultupd[resultupd['AREA_MATCH_2'].isin(COUNTY_codes_to_include)]

# 3. Keep only the relevant columns
county_pop_announcements = county_pop_announcements[['AREA_MATCH_2', 'Population Estimate']]







# Output directories
heatmap_output_dir_new_county = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/heatmaps-county"

os.makedirs(heatmap_output_dir_new_county, exist_ok=True)


from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import os
import textwrap

# Define custom blue → white → red gradient
colors = [
    (0.0, 0.0, 0.3),
    (0.4, 0.6, 1.0),
    (1.0, 1.0, 1.0),
    (1.0, 0.6, 0.6),
    (1.0, 0.3, 0.3),
    (1.0, 0.0, 0.0),
    (0.6, 0.0, 0.0),
    (0.4, 0.0, 0.0),
]
cmap = LinearSegmentedColormap.from_list("custom_blue_white_red", colors, N=256)
norm = TwoSlopeNorm(vmin=0, vcenter=20, vmax=200)

def plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col, value_label):
    # Determine correct labor demand dataset
    if label_clean.lower() == "skba":
        labor_demand_data = labor_demand_distributions_SKBA
        plant_model = "Plant 2 Labor Intensive Model"
    else:
        labor_demand_data = labor_demand_distributions_ultium
        plant_model = "Plant 1 Engineering Intensive Model"

    # === 1. Prepare MSA ordering (Y-axis) ===
    county_pop = county_pop_announcements[["AREA_MATCH_2", "Population Estimate"]].drop_duplicates()
    heatmap_data = announcement_data.pivot(index="AREA_MATCH_2", columns="OCC_CODE", values=value_col)
    heatmap_data = heatmap_data.merge(county_pop, left_index=True, right_on="AREA_MATCH_2", how="left")
    heatmap_data = heatmap_data.sort_values(by="Population Estimate", ascending=False).set_index("AREA_MATCH_2")
    heatmap_data = heatmap_data.drop(columns="Population Estimate")

    # === 2. Build occupation labels with demand stats ===
    occ_labels_df = announcement_data[["OCC_CODE", "SOC Name"]].drop_duplicates()

    def wrap_text(text, width=15, max_lines=5):
        lines = textwrap.wrap(text, width=width)[:max_lines]
        return '\n'.join(lines)

    demand_stats = labor_demand_data[["SOC Code", "50th", "90th"]].rename(columns={"SOC Code": "OCC_CODE"})
    occ_labels_df = occ_labels_df.merge(demand_stats, on="OCC_CODE", how="left")
    occ_labels_df["wrapped_desc"] = occ_labels_df["SOC Name"].apply(lambda x: wrap_text(x))

    if "50th supply needed (%)" in value_col:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["50th"].astype(int).astype(str) + ")"
        )
    else:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["90th"].astype(int).astype(str) + ")"
        )

    label_map = dict(zip(occ_labels_df["OCC_CODE"], occ_labels_df["label"]))

    # === 3. Order X-axis by demand ===
    if "50th supply needed (%)" in value_col:
        demand_order = occ_labels_df.sort_values("50th", ascending=False)["OCC_CODE"].tolist()
    else:
        demand_order = occ_labels_df.sort_values("90th", ascending=False)["OCC_CODE"].tolist()

    heatmap_data = heatmap_data[[col for col in demand_order if col in heatmap_data.columns]]
    heatmap_data.columns = [label_map.get(col, col) for col in heatmap_data.columns]
    cmap.set_bad(color='lightgray')  # light gray for NaNs

    # === Plot heatmap ===
    plt.figure(figsize=(max(14, len(heatmap_data.columns) * 0.8), 8))
    ax = sns.heatmap(
        heatmap_data,
        cmap=cmap,
        norm=norm,
        linewidths=0.5,
        annot=False,
        cbar_kws={
            "label": "Labor Supply Strain (%)",
            "ticks": [0, 10, 20, 50, 100, 150, 200],  # add tick at 10
            "orientation": "vertical"
        }
    )
    # Rotate colorbar label to face inward
    cbar = ax.collections[0].colorbar
    cbar.set_label("Labor Supply Strain (%)", rotation=270, labelpad=15)  # 270° makes it face inward
    

    plt.xlabel("Occupation (with Demand)")
    plt.ylabel("Location (MSA, sorted by population)")
    
    threshold_map = {25: "Low", 50: "Medium", 75: "High", 90: "Very High"}
    threshold_text = threshold_map.get(int(threshold_code), f"{threshold_code}%")  # ensure it's int

    
    # Dynamic multi-line title
    demand_type = "Baseline" if "50th supply needed (%)" in value_col else "High"
    plt.title(
        f"Heatmaps of Labor Supply Strain for Occupations of Interest at Prospective Gigafactory Sites\n"
        f"{demand_type} Demand based on {plant_model}\n"
        f"{threshold_text} Similarity Threshold ({threshold_code}%)"
    )
    
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0, ha='center', fontsize=7)
    plt.subplots_adjust(bottom=0.3)

    suffix = "Baseline Demand" if "50th supply needed (%)" in value_col else "High Demand"
    heatmap_save_path = os.path.join(
        heatmap_output_dir_new_county,
        f"UPDATED_heatmap_{suffix}_{threshold_code}_{label_clean}-County.png"
    )
    plt.tight_layout()
    plt.savefig(heatmap_save_path, bbox_inches="tight")
    plt.close()



# Threshold label mapping
similarity_label_map = {
    "25": "low similarity threshold (25%)",
    "50": "medium similarity threshold (50%)",
    "75": "high similarity threshold (75%)",
    "90": "very high similarity threshold (90%)"
}


datasets_county = [
    ("25_SKBA", summary_stats_announcements_25_SKBA_county, county_announcements_data_25_SKBA),
    ("50_SKBA", summary_stats_announcements_50_SKBA_county, county_announcements_data_50_SKBA),
    ("75_SKBA", summary_stats_announcements_75_SKBA_county, county_announcements_data_75_SKBA),
    ("90_SKBA", summary_stats_announcements_90_SKBA_county, county_announcements_data_90_SKBA),
    ("25_ultium", summary_stats_announcements_25_ultium_county, county_announcements_data_25_ultium),
    ("50_ultium", summary_stats_announcements_50_ultium_county, county_announcements_data_50_ultium),
    ("75_ultium", summary_stats_announcements_75_ultium_county, county_announcements_data_75_ultium),
    ("90_ultium", summary_stats_announcements_90_ultium_county, county_announcements_data_90_ultium),
]


# Run everything
for full_label, summary_stats, announcement_data in datasets_county:
    threshold_code, dataset_code = full_label.split("_")
    similarity_desc = similarity_label_map.get(threshold_code, "unknown similarity threshold")
    label_clean = dataset_code  # e.g. "SKBA" or "ultium"

    print(f"Generating plots for: {label_clean} ({similarity_desc})")

    #plot_high_sim_map(shapefile_path, summary_stats, label_clean, similarity_desc)

    plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="50th supply needed (%)",
                 value_label="Baseline")

    plot_heatmap(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="90th supply needed (%)",
                 value_label="High")





















'''
def plot_heatmap_wide(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col, value_label):
    # Determine correct labor demand dataset
    if label_clean.lower() == "skba":
        labor_demand_data = labor_demand_distributions_SKBA
        plant_model = "Plant 2 Labor Intensive Model"
    else:
        labor_demand_data = labor_demand_distributions_ultium
        plant_model = "Plant 1 Engineering Intensive Model"

    # === 1. Prepare MSA ordering (Y-axis) ===
    msa_pop = msa_all_occ_announcements[["AREA_TITLE", "TOT_EMP"]].drop_duplicates()
    heatmap_data = announcement_data.pivot(index="AREA_TITLE", columns="OCC_CODE", values=value_col)
    heatmap_data = heatmap_data.merge(msa_pop, left_index=True, right_on="AREA_TITLE", how="left")
    heatmap_data = heatmap_data.sort_values(by="TOT_EMP", ascending=False).set_index("AREA_TITLE")
    heatmap_data = heatmap_data.drop(columns="TOT_EMP")

    # === 2. Build occupation labels with demand stats ===
    occ_labels_df = announcement_data[["OCC_CODE", "SOC Name"]].drop_duplicates()

    def wrap_text(text, width=15, max_lines=5):
        lines = textwrap.wrap(text, width=width)[:max_lines]
        return '\n'.join(lines)

    demand_stats = labor_demand_data[["SOC Code", "50th", "90th"]].rename(columns={"SOC Code": "OCC_CODE"})
    occ_labels_df = occ_labels_df.merge(demand_stats, on="OCC_CODE", how="left")
    occ_labels_df["wrapped_desc"] = occ_labels_df["SOC Name"].apply(lambda x: wrap_text(x))

    if "50th supply needed (%)" in value_col:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["50th"].astype(int).astype(str) + ")"
        )
    else:
        occ_labels_df["label"] = (
            occ_labels_df["OCC_CODE"] + "\n" +
            occ_labels_df["wrapped_desc"] + "\n" +
            "(In Dem: " + occ_labels_df["90th"].astype(int).astype(str) + ")"
        )

    label_map = dict(zip(occ_labels_df["OCC_CODE"], occ_labels_df["label"]))

    # === 3. Order X-axis by demand ===
    if "50th supply needed (%)" in value_col:
        demand_order = occ_labels_df.sort_values("50th", ascending=False)["OCC_CODE"].tolist()
    else:
        demand_order = occ_labels_df.sort_values("90th", ascending=False)["OCC_CODE"].tolist()

    heatmap_data = heatmap_data[[col for col in demand_order if col in heatmap_data.columns]]
    heatmap_data.columns = [label_map.get(col, col) for col in heatmap_data.columns]
    cmap.set_bad(color='lightgray')  # light gray for NaNs
    
    # Drop Machinists from Ultium to match SKBA
    if label_clean.lower() != "skba":
        machinist_cols = [c for c in heatmap_data.columns if "Machinists" in c]
        heatmap_data = heatmap_data.drop(columns=machinist_cols, errors="ignore")


    # === Plot heatmap ===
    # Wider figure size for slide (much wider than tall)
    plt.figure(figsize=(19, 8))  

    ax = sns.heatmap(
        heatmap_data,
        cmap=cmap,
        norm=norm,
        linewidths=0.5,
        annot=False,
        cbar_kws={
            "label": "Labor Supply Strain (%)",
            "ticks": [0, 10, 20, 50, 100, 150, 200],
            "orientation": "vertical"
        }
    )

    # Rotate colorbar label to face inward
    cbar = ax.collections[0].colorbar
    cbar.set_label("Labor Supply Strain (%)", rotation=270, labelpad=15)

    plt.xlabel("Occupation (with Demand)", fontsize=14)
    plt.ylabel("Location (MSA, sorted by population)", fontsize=14)

    threshold_map = {25: "Low", 50: "Medium", 75: "High", 90: "Very High"}
    threshold_text = threshold_map.get(int(threshold_code), f"{threshold_code}%")

    # Dynamic multi-line title
    demand_type = "Baseline" if "50th supply needed (%)" in value_col else "High"
    plt.title(
        f"Heatmaps of Labor Supply Strain for Occupations of Interest at Prospective Gigafactory Sites\n"
        f"{demand_type} Demand based on {plant_model}\n"
        f"{threshold_text} Similarity Threshold ({threshold_code}%)",
        fontsize=16,
        pad=20
    )

    # Make job labels larger & readable
    ax.set_xticklabels(ax.get_xticklabels(), fontsize=10)
    ax.set_yticklabels(ax.get_yticklabels(), fontsize=10)

    # Adjust spacing so labels fit
    plt.subplots_adjust(bottom=0.35)

    suffix = "Baseline Demand" if "50th supply needed (%)" in value_col else "High Demand"
    heatmap_save_path = os.path.join(
        heatmap_output_dir,
        f"WIDE_heatmap_{suffix}_{threshold_code}_{label_clean} - NEW.png"
    )
    plt.tight_layout()
    plt.savefig(heatmap_save_path, bbox_inches="tight")
    plt.close()





# Run everything
for full_label, summary_stats, announcement_data in datasets:
    threshold_code, dataset_code = full_label.split("_")
    similarity_desc = similarity_label_map.get(threshold_code, "unknown similarity threshold")
    label_clean = dataset_code  # e.g. "SKBA" or "ultium"

    print(f"Generating plots for: {label_clean} ({similarity_desc})")

    #plot_high_sim_map(shapefile_path, summary_stats, label_clean, similarity_desc)

    plot_heatmap_wide(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="50th supply needed (%)",
                 value_label="Baseline")

    plot_heatmap_wide(announcement_data, label_clean, threshold_code, similarity_desc,
                 value_col="90th supply needed (%)",
                 value_label="High")



'''










'''

import geopandas as gpd
import matplotlib.pyplot as plt

def plot_high_sim_map(shapefile_path, summary_stats):
    # Load MSA shapefile
    msa_shapes = gpd.read_file(shapefile_path)

    # Merge with summary stats
    msa_shapes = msa_shapes.merge(summary_stats, left_on='May 2023 M', right_on='AREA', how='left')

    # Handle NaN values in the 'All Median < 20%' column by replacing them with a default color (white)
    msa_shapes["color"] = msa_shapes["All Median < 20%"].map({
        "Y": "#2ca02c",  # Green
        "N": "#d62728",  # Red
        None: "#ffffff"  # White for rows that don't match summary_stats
    })
    msa_shapes["color"] = msa_shapes["color"].fillna("#ffffff")


    # Plot the map
    fig, ax = plt.subplots(figsize=(15, 10))
    msa_shapes.boundary.plot(ax=ax, linewidth=0.5, color="grey")  # Borders
    msa_shapes.plot(ax=ax, color=msa_shapes["color"], edgecolor="grey", linewidth=0.5)

    # Title and layout
    plt.title("MSAs by Median Posterior Supply Needed < 20%")
    plt.axis("off")

    # Save figure
    save_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-jan/high_sim_msa_map.png"
    plt.savefig(save_path, bbox_inches="tight")
    plt.show()

# Example usage
shapefile_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/msa_groups_48_updateCT.shp"
plot_high_sim_map(shapefile_path, summary_stats_announcements_25_SKBA)




# Pivot the data for heatmap format (rows: locations, columns: occupations, values: Median Posterior supply needed %)
heatmap_data = announcements_data_25_SKBA.pivot(index="AREA_TITLE", columns="OCC_CODE", values="Median Posterior supply needed (%)")
heatmap_data = heatmap_data.drop(columns="51-9199", errors="ignore")

# Create the heatmap
plt.figure(figsize=(12, 8))
sns.heatmap(heatmap_data, cmap="Spectral_r", linewidths=0.5, annot=False, vmin=0, vmax=50)  

# Labels and title
plt.xlabel("Occupation")
plt.ylabel("Location (MSA or County)")
plt.title("Heatmap of Percent Existing Supply Needed for Median Occupational Demand \n and Strict Occupational Qualifications by Occupation and Location")

# Save the figure
#plt.savefig("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-feb/heatmap_supply_needed_highsim_50_1_labels_new_28.png", bbox_inches="tight")

# Show the plot
plt.show()
'''


