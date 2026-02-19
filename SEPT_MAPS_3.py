#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct  6 11:51:49 2025

@author: jillianmiles
"""


# SEPT NEW MAPS - 
# SECOND - MAP With MSAs and Non-MSA data included, but done at county level for Non-MSAs (assume occupation numbers distributed evenly with population in non-metro areas)
# THIRD - Map by county overall... 

import geopandas as gpd
counties_gdf = gpd.read_file("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/tl_2024_us_county/tl_2024_us_county.shp")
msas_and_counties_gdf = gpd.read_file("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/msa_plus_county_nonmsa.shp")


from county_scaled_populations import resultupd
import pandas as pd
import os
from thresholding_new_july import threshold_tables, similarity_merged
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm

from SEPT_MAPS_janbaseline import threshold_table_q25, threshold_table_q50, threshold_table_q75, threshold_table_q90 
from SEPT_MAPS_janbaseline import qualified_jobs_q25, qualified_jobs_q50, qualified_jobs_q75, qualified_jobs_q90



# Load Labor Demand Sample Excel file
labor_demand_file = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/august/plant_2_percentiles_new.csv'
labor_demand_distributions_plant2 = pd.read_csv(labor_demand_file)

# Load Labor Demand Sample Excel file
labor_demand_file_ultium = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/august/plant_1_percentiles_new.csv'
labor_demand_distributions_plant1 = pd.read_csv(labor_demand_file_ultium)


# Load all files in the directory (adjust the path as necessary)
path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/MSA Data/'
all_files = [os.path.join(path, f) for f in os.listdir(path)]

# Combine all non-msg Excel files into a single dataframe
dfs = [pd.read_excel(file) for file in all_files]
MSAandNonOccData = pd.concat(dfs, ignore_index=True)
MSA_data = MSAandNonOccData

from newenglandmsa import NE_county_msa





def filter_msa_non_msa_data_no_col_fix(msa_non_occ_data, threshold_table):
    """
    Filters MSA and non-MSA data based on threshold_table, including placeholder rows for missing SOCs.

    Parameters:
    - msa_non_occ_data (DataFrame): Labor supply data for MSAs/non-MSAs.
    - threshold_table (DataFrame): DataFrame with 'soc2', 'soc1', 'threshold_type', 'threshold'.

    Returns:
    - msa_and_non_threshold_filtered (DataFrame): Filtered and filled DataFrame.
    """

    # Create a mapping from soc2 to list of qualified soc1 jobs
    #qualified_jobs_by_soc = threshold_table.groupby('soc2')['soc1'].unique().to_dict()

    # Get all unique qualified soc1 codes
    all_qualified_soc_codes = set(threshold_table['soc1'].unique())

    # Filter the main MSA/non-MSA data to just those rows with a matching OCC_CODE
    msa_and_non_threshold_filtered = msa_non_occ_data[msa_non_occ_data['OCC_CODE'].isin(all_qualified_soc_codes)]

    # Get unique AREA_TITLE values
    unique_areas = msa_and_non_threshold_filtered['AREA_TITLE'].unique()

    # Collect rows for missing OCC_CODEs per area
    missing_rows = []
    for area in unique_areas:
        area_data = msa_and_non_threshold_filtered[msa_and_non_threshold_filtered['AREA_TITLE'] == area]
        existing_occ_codes = area_data['OCC_CODE'].unique()

        # Identify missing codes in this area
        missing_occ_codes = all_qualified_soc_codes - set(existing_occ_codes)

        for missing_occ_code in missing_occ_codes:
            new_row = {
                'AREA_TITLE': area_data['AREA_TITLE'].iloc[0],
                'OCC_CODE': missing_occ_code,
                '# qualified jobs': np.nan,
                'AREA': area_data['AREA'].iloc[0],
                'AREA_TYPE': area_data['AREA_TYPE'].iloc[0],
                'PRIM_STATE': area_data['PRIM_STATE'].iloc[0],
                'TOT_EMP': '***'
            }
            missing_rows.append(new_row)

    # Append missing rows
    if missing_rows:
        missing_rows_df = pd.DataFrame(missing_rows, columns=msa_non_occ_data.columns)
        msa_and_non_threshold_filtered = pd.concat([msa_and_non_threshold_filtered, missing_rows_df], ignore_index=True)

    return msa_and_non_threshold_filtered


counties_population_percentage = resultupd

msa_and_non_threshold_filtered_q25 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q25)
msa_and_non_threshold_filtered_q50 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q50)
msa_and_non_threshold_filtered_q75 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q75)
msa_and_non_threshold_filtered_q90 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q90)

# in each of the msa_and_non_threshold_filtered_qXX above, can you go through and make a new df where each row where AREA_TYPE = 6, we identify all the 
# corresponding counties from counties_population_percentage and make a row for each of them, where the TOT_EMP is now the one from the original df
# multiplied by the percent_of_msa column in the other? 

# i actually want to do this for only Non-MSAs once, and then for both Non-MSAs and MSAs in another set. can you try and help?


datasets = {
    "q25": msa_and_non_threshold_filtered_q25,
    "q50": msa_and_non_threshold_filtered_q50,
    "q75": msa_and_non_threshold_filtered_q75,
    "q90": msa_and_non_threshold_filtered_q90
}


def expand_and_clean_non_msa(df, counties_population_df):
    df = df.copy()
    df['AREA'] = df['AREA'].astype(str).str.strip()
    counties_population_df['May 2023 MSA code'] = counties_population_df['May 2023 MSA code'].astype(str).str.strip()

    print("next df")  

    # Ensure TOT_EMP numeric
    df['TOT_EMP'] = pd.to_numeric(df['TOT_EMP'], errors='coerce')

    expanded_rows = []

    for idx, row in df.iterrows():
        if row['AREA_TYPE'] == 6:  # Non-MSA rows
            area_code = row['AREA'].zfill(7)  # match counties dataset
            counties_in_area = counties_population_df[counties_population_df['May 2023 MSA code'] == area_code]

            for _, county in counties_in_area.iterrows():
                new_row = row.copy()
                new_row['FIPS'] = str(county['State FIPS']).zfill(2) + str(county['County FIPS']).zfill(3)
                new_row['AREA_NAME'] = county['County name (or Township name for the New England states)']
                if pd.notna(row['TOT_EMP']):
                    new_row['TOT_EMP'] = row['TOT_EMP'] * (county['percent_of_msa'] / 100)
                expanded_rows.append(new_row)
        else:
            area_code = row['AREA']  # match counties dataset
            counties_in_area = counties_population_df[counties_population_df['May 2023 MSA code'] == area_code]

            for _, county in counties_in_area.iterrows():
                new_row = row.copy()
                new_row['FIPS'] = str(county['State FIPS']).zfill(2) + str(county['County FIPS']).zfill(3)
                new_row['AREA_NAME'] = county['County name (or Township name for the New England states)']
                if pd.notna(row['TOT_EMP']):
                    new_row['TOT_EMP'] = row['TOT_EMP'] * (county['percent_of_msa'] / 100)
                expanded_rows.append(new_row)


    df_expanded = pd.DataFrame(expanded_rows)

    # Reorder columns: AREA, FIPS, AREA_TITLE, AREA_NAME, rest...
    cols = df_expanded.columns.tolist()
    new_order = []
    for col in ['AREA', 'FIPS', 'AREA_TITLE', 'AREA_NAME']:
        if col in cols:
            new_order.append(col)
            cols.remove(col)
    new_order += cols
    df_expanded = df_expanded[new_order]

    return df_expanded

# Run for all four datasets
expanded_q90 = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q90, counties_population_percentage)
expanded_q75 = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q75, counties_population_percentage)
expanded_q50 = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q50, counties_population_percentage)
expanded_q25 = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q25, counties_population_percentage)

'''
def expand_and_merge_ne(df_threshold, counties_population_df, NE_county_msa, new_england_states=None):
    """
    Expand a threshold dataset to counties, handling NE and non-NE separately.
    
    Parameters
    ----------
    df_threshold : pd.DataFrame
        Threshold dataset with columns AREA, TOT_EMP, AREA_TYPE, SOC Code, PRIM_STATE
    counties_population_df : pd.DataFrame
        Non-NE counties with MSA population shares (percent_of_msa)
    NE_county_msa : pd.DataFrame
        NE county × MSA shares with percent_of_msa
    new_england_states : list, optional
        List of NE state abbreviations
    
    Returns
    -------
    pd.DataFrame
        Expanded dataset: one row per county × state × occupation
    """
    
    if new_england_states is None:
        new_england_states = ["ME", "MA", "NH", "VT", "CT", "RI"]
    
    df_threshold = df_threshold.copy()
    
    # Ensure TOT_EMP is numeric
    df_threshold['TOT_EMP'] = pd.to_numeric(df_threshold['TOT_EMP'], errors='coerce')
    
    # Split NE vs non-NE
    non_ne_df = df_threshold[~df_threshold['PRIM_STATE'].isin(new_england_states)].copy()
    ne_df = df_threshold[df_threshold['PRIM_STATE'].isin(new_england_states)].copy()
    
    # --- 1️⃣ Non-NE expansion using existing function ---
    expanded_non_ne = expand_and_clean_non_msa(non_ne_df, counties_population_df)
    
    # --- 2️⃣ NE expansion ---
    expanded_rows_ne = []
    for idx, row in ne_df.iterrows():
        area_code = str(row['AREA']).zfill(7)
        counties_in_area = NE_county_msa[NE_county_msa['May 2023 MSA code '] == area_code]

        for _, county in counties_in_area.iterrows():
            new_row = row.copy()  # preserves SOC Code and other columns
            new_row['FIPS'] = str(county['State FIPS']).zfill(2) + str(county['County FIPS']).zfill(3)
            new_row['County'] = county['County']
            if pd.notna(row['TOT_EMP']):
                new_row['TOT_EMP'] = float(row['TOT_EMP']) * (county['percent_of_msa'] / 100)
            expanded_rows_ne.append(new_row)
    
    expanded_ne_df = pd.DataFrame(expanded_rows_ne)
    
    # --- Aggregate NE to one row per County × State × Occupation ---
    #occupation_cols = [col for col in df_threshold.columns if col not in ['AREA', 'AREA_TYPE', 'TOT_EMP', 'PRIM_STATE']]
    #group_cols = ['FIPS', 'County', 'PRIM_STATE'] + occupation_cols
    #expanded_ne_df = expanded_ne_df.groupby(group_cols, as_index=False)['TOT_EMP'].sum()
    #print(expanded_ne_df.head())

    
    # --- 3️⃣ Combine NE + non-NE ---
    final_expanded = pd.concat([expanded_non_ne, expanded_ne_df], ignore_index=True)
    
    return final_expanded



final_q90 = expand_and_merge_ne(
    msa_and_non_threshold_filtered_q90,
    counties_population_percentage,
    NE_county_msa
)

final_q75 = expand_and_merge_ne(
    msa_and_non_threshold_filtered_q75,
    counties_population_percentage,
    NE_county_msa
)
# Similarly for q50, q25


'''




# Now datasets['q25'], datasets['q50'], datasets['q75'], datasets['q90']
# are fully cleaned, expanded, and nicely reordered


# New column "Area Match" which should be "Area Title" for any where fips col empty or else "Area Name"


# List of expanded datasets
expanded_dfs = [expanded_q25, expanded_q50, expanded_q75]

for df in expanded_dfs:
    # Create the 'Area Match' column
    df['Area Match'] = df.apply(
        lambda row: row['AREA_TITLE'] if pd.isna(row.get('FIPS')) or row.get('FIPS') == '' else row.get('AREA_NAME'),
        axis=1
    )
    
    # Move 'Area Match' right after 'AREA_NAME'
    cols = df.columns.tolist()
    if 'AREA_NAME' in cols and 'Area Match' in cols:
        cols.insert(cols.index('AREA_NAME') + 1, cols.pop(cols.index('Area Match')))
        df = df[cols]
    
    # Assign back to the same variable if needed
    # If you want the names preserved:
    if df.equals(expanded_q25):
        expanded_q25 = df
    elif df.equals(expanded_q50):
        expanded_q50 = df
    elif df.equals(expanded_q75):
        expanded_q75 = df
    elif df.equals(expanded_q90):
        expanded_q90 = df




def linear_percent_below(value, percentiles):
    """
    Estimate the proportion (0.0 to 1.0) of workers in a salary distribution earning below a given value,
    using linear interpolation between known percentiles.
    """
    required_keys = ['A_PCT10', 'A_PCT25', 'A_MEDIAN', 'A_PCT75', 'A_PCT90']
    for key in required_keys:
        if key not in percentiles or pd.isna(percentiles[key]):
            return 0.7  # or np.nan, or skip depending on your use case

    percentiles = {k: float(v) for k, v in percentiles.items()}

    ordered_percentiles = [
        ('A_PCT10', 0.10),
        ('A_PCT25', 0.25),
        ('A_MEDIAN', 0.50),
        ('A_PCT75', 0.75),
        ('A_PCT90', 0.90),
    ]

    for i in range(len(ordered_percentiles) - 1):
        low_key, low_frac = ordered_percentiles[i]
        high_key, high_frac = ordered_percentiles[i + 1]
        low_sal = percentiles[low_key]
        high_sal = percentiles[high_key]

        if value <= low_sal:
            return low_frac
        if low_sal <= value <= high_sal:
            # Linear interpolation
            slope = (high_frac - low_frac) / (high_sal - low_sal)
            return low_frac + slope * (value - low_sal)

    return 1.0  # If value > A_PCT90



def count_qualified_jobs(msa_non_threshold_filtered, qualified_jobs_by_soc):
    import pandas as pd
    import numpy as np

    rows = []
    unique_areas = msa_non_threshold_filtered['Area Match'].unique()

    for area_title in unique_areas:
        area_group = msa_non_threshold_filtered[msa_non_threshold_filtered['Area Match'] == area_title]
        area = str(area_group['AREA'].iloc[0]) if not area_group.empty else None
        area_type = area_group['AREA_TYPE'].iloc[0] if not area_group.empty else None
        area_match = area_group['Area Match'].iloc[0] if not area_group.empty else None
        fips = area_group['FIPS'].iloc[0] if not area_group.empty else None

        prim_state = area_group['PRIM_STATE'].iloc[0] if not area_group.empty else None

        for occ_code, qualified_jobs in qualified_jobs_by_soc.items():
            area_occ_incomplete_flag = 'N'

            # Get median salary of the target job (occ_code) in this area
            target_row = area_group[area_group['OCC_CODE'] == occ_code]
            if target_row.empty or pd.isna(target_row['A_MEDIAN'].iloc[0]):
                continue  # Skip if we have no data for the target occupation
            target_median_salary = target_row['A_MEDIAN'].iloc[0]

            # Filter soc1s that are qualified for soc2 (target occ_code)
            filtered_df = area_group[area_group['OCC_CODE'].isin(qualified_jobs)].copy()

            if '**' in filtered_df['TOT_EMP'].values:
                area_occ_incomplete_flag = 'Y'
            if '***' in filtered_df['TOT_EMP'].values:
                area_occ_incomplete_flag = 'YC'

            filtered_df['TOT_EMP'] = filtered_df['TOT_EMP'].replace({'**': 0, '***': 0})
            filtered_df['TOT_EMP'] = pd.to_numeric(filtered_df['TOT_EMP'], errors='coerce').fillna(0)

            scaled_total = 0

            for _, row in filtered_df.iterrows():
                percentiles = {
                    'A_PCT10': row.get('A_PCT10', np.nan),
                    'A_PCT25': row.get('A_PCT25', np.nan),
                    'A_PCT50': row.get('A_MEDIAN', np.nan),
                    'A_PCT75': row.get('A_PCT75', np.nan),
                    'A_PCT90': row.get('A_PCT90', np.nan)
                }

                # If any percentiles are missing, just assume full contribution (conservative)
                if any(pd.isna(v) for v in percentiles.values()):
                    proportion = 1.0
                else:
                    proportion = linear_percent_below(target_median_salary, percentiles)

                scaled_total += row['TOT_EMP'] * proportion

            rows.append({
                'AREA': area,
                'AREA_TYPE': area_type,
                'PRIM_STATE': prim_state,
                'AREA_TITLE': area_title,
                'AREA_MATCH': area_match,
                'FIPS': fips,
                'OCC_CODE': occ_code,
                '# qualified jobs': int(round(scaled_total)),
                'Area-OCC Incomplete': area_occ_incomplete_flag
            })

    output_df = pd.DataFrame(rows, columns=['AREA', 'AREA_TYPE', 'PRIM_STATE', 'AREA_TITLE', 'AREA_MATCH', 'FIPS', 'OCC_CODE', '# qualified jobs', 'Area-OCC Incomplete'])

    return output_df


output_df25_scaled = count_qualified_jobs(expanded_q25, qualified_jobs_q25)
print('next')
output_df50_scaled = count_qualified_jobs(expanded_q50, qualified_jobs_q50)
print('next')

output_df75_scaled = count_qualified_jobs(expanded_q75, qualified_jobs_q75)
print('next')

output_df90_scaled = count_qualified_jobs(expanded_q90, qualified_jobs_q90)
print('next')


# Folder path where you want to save the CSVs
save_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Processed County Level/'

# Dictionary of DataFrames and filenames
dfs = {
    'output_df25_scaled': output_df25_scaled,
    'output_df50_scaled': output_df50_scaled,
    'output_df75_scaled': output_df75_scaled,
    'output_df90_scaled': output_df90_scaled
}

# Loop to save each DataFrame
for name, df in dfs.items():
    df.to_csv(f'{save_path}{name}CountyOnly.csv', index=False)




def compare_to_labor_demand(output_df, labor_demand_dists):
    # Make a copy of output_df
    output_with_metrics = output_df.copy()

    # Merge labor_demand_dists with output_df on 'OCC_CODE'
    output_with_metrics = pd.merge(output_with_metrics, labor_demand_dists, left_on='OCC_CODE', right_on='SOC Code', how='left')

    # Calculate metrics for each distribution point
    distribution_points = ['50th', '90th']
    for point in distribution_points:
        metric_name = f'{point} demand met (%)'
        output_with_metrics[metric_name] = (output_with_metrics['# qualified jobs'] / output_with_metrics[point]) * 100

    # Add columns to indicate if demand is met
    for point in distribution_points:
        demand_met_col = f'{point} demand met'
        output_with_metrics[demand_met_col] = output_with_metrics['# qualified jobs'] >= output_with_metrics[point]
        
    for point in distribution_points:
        metric_name = f'{point} supply needed (%)'
        output_with_metrics[metric_name] = (output_with_metrics[point] / output_with_metrics['# qualified jobs'] ) * 100

    return output_with_metrics

# Example usage:
output_with_metrics25_SKBA = compare_to_labor_demand(output_df25_scaled, labor_demand_distributions_plant2)
output_with_metrics50_SKBA = compare_to_labor_demand(output_df50_scaled, labor_demand_distributions_plant2)
output_with_metrics75_SKBA = compare_to_labor_demand(output_df75_scaled, labor_demand_distributions_plant2)
output_with_metrics90_SKBA = compare_to_labor_demand(output_df90_scaled, labor_demand_distributions_plant2)

output_with_metrics25_ultium = compare_to_labor_demand(output_df25_scaled, labor_demand_distributions_plant1)
output_with_metrics50_ultium = compare_to_labor_demand(output_df50_scaled, labor_demand_distributions_plant1)
output_with_metrics75_ultium = compare_to_labor_demand(output_df75_scaled, labor_demand_distributions_plant1)
output_with_metrics90_ultium = compare_to_labor_demand(output_df90_scaled, labor_demand_distributions_plant1)



#Debugging - no machinist demand from SKBA ??
output_with_metrics25_SKBA = output_with_metrics25_SKBA[output_with_metrics25_SKBA['OCC_CODE'] != '51-4041']
output_with_metrics50_SKBA = output_with_metrics50_SKBA[output_with_metrics50_SKBA['OCC_CODE'] != '51-4041']
output_with_metrics75_SKBA = output_with_metrics75_SKBA[output_with_metrics75_SKBA['OCC_CODE'] != '51-4041']
output_with_metrics90_SKBA = output_with_metrics90_SKBA[output_with_metrics90_SKBA['OCC_CODE'] != '51-4041']



def percentagethresholdexactmatch(output_metrics):
    # Initialize a list to store dictionaries of data
    readiness_data = []

    # Get unique AREA_TITLE values
    unique_areas = output_metrics['AREA_TITLE'].unique()

    # Loop through each unique area
    for area in unique_areas:
        # Filter output_metrics for the current area
        area_data = output_metrics[output_metrics['AREA_TITLE'] == area]

        # Initialize variables to track readiness level
        beginning_percentages = 0
        highest_percentages = 0
        
        beginning_percentages90 = 0
        highest_percentages90 = 0
        counter = 0 

        # Initialize lists for SOC Codes meeting >10 threshold
        soc_codes_50 = []
        soc_codes_90 = []

        # Loop through each row in area_data
        for index, row in area_data.iterrows():
            # Determine readiness level for the current row                        
            percent_needed = row['50th supply needed (%)']
            percent_needed90 = row['90th supply needed (%)']

            # Check and handle infinity for 50th percentile
            if np.isinf(percent_needed):
                percent_needed = 1000
            else:
                beginning_percentages += row['50th supply needed (%)']
                if row['50th supply needed (%)'] > highest_percentages:
                    highest_percentages = row['50th supply needed (%)']
                    highest_percentages_soc_name = row['SOC Name']
                    highest_percentages_soc_code = row['SOC Code']

            # Check threshold >10 for 50th percentile
            if row['50th supply needed (%)'] > 10:
                soc_codes_50.append(row['SOC Code'])

            # Check and handle infinity for 90th percentile
            if np.isinf(percent_needed90):
                percent_needed90 = 1000
            else:
                beginning_percentages90 += row['90th supply needed (%)']
                if row['90th supply needed (%)'] > highest_percentages90:
                    highest_percentages90 = row['90th supply needed (%)']
                    highest_percentages90_soc_name = row['SOC Name']
                    highest_percentages90_soc_code = row['SOC Code']

            # Check threshold >10 for 90th percentile
            if row['90th supply needed (%)'] > 10:
                soc_codes_90.append(row['SOC Code'])

            counter += 1

        # Calculate averages
        avg_val = beginning_percentages / counter
        avg_val90 = beginning_percentages90 / counter

        # Append data for the current area to readiness_data list
        readiness_data.append({
            'AREA': area_data['AREA'].iloc[0],
            'AREA_TYPE': area_data['AREA_TYPE'].iloc[0],
            'PRIM_STATE': area_data['PRIM_STATE'].iloc[0],
            'AREA_TITLE': area,
            'AREA_MATCH': area_data['AREA_MATCH'].iloc[0],
            'FIPS': area_data['FIPS'].iloc[0],
            'Average Percent of Occupation Needed at 50': avg_val,
            'Max Percent of Any Occupation Needed at 50': highest_percentages,
            'SOC Name at Max Percent 50': highest_percentages_soc_name,
            'SOC Code at Max Percent 50': highest_percentages_soc_code,
            'Average Percent of Occupation Needed at 90': avg_val90,
            'Max Percent of Any Occupation Needed at 90': highest_percentages90,
            'SOC Name at Max Percent 90': highest_percentages90_soc_name,
            'SOC Code at Max Percent 90': highest_percentages90_soc_code,
            # New columns
            'Count SOC >10 at 50': len(soc_codes_50),
            'SOC Codes >10 at 50': soc_codes_50,
            'Count SOC >10 at 90': len(soc_codes_90),
            'SOC Codes >10 at 90': soc_codes_90,
        })

    # Create the DataFrame from readiness_data
    readiness_df = pd.DataFrame(readiness_data)

    return readiness_df


MSA_Scores_25_SKBA = percentagethresholdexactmatch(output_with_metrics25_SKBA)
print("next")
MSA_Scores_50_SKBA = percentagethresholdexactmatch(output_with_metrics50_SKBA)
print("next")

MSA_Scores_75_SKBA = percentagethresholdexactmatch(output_with_metrics75_SKBA)
print("next")

MSA_Scores_90_SKBA = percentagethresholdexactmatch(output_with_metrics90_SKBA)
print("next")

MSA_Scores_25_ultium = percentagethresholdexactmatch(output_with_metrics25_ultium)
print("next")

MSA_Scores_50_ultium = percentagethresholdexactmatch(output_with_metrics50_ultium)
print("next")

MSA_Scores_75_ultium = percentagethresholdexactmatch(output_with_metrics75_ultium)
print("next")

MSA_Scores_90_ultium = percentagethresholdexactmatch(output_with_metrics90_ultium)
print("donr")





# Create the mapping dictionary for GEOIDs with string keys
msa_to_geoid = {
    '79600': '49340',  # Worcester, MA-CT
    '78700': '47930',  # Waterbury, CT
    '78100': '44140',  # Springfield, MA-CT
    '77200': '39300',  # Providence-Warwick, RI-MA
    '76750': '38860',  # Portland-South Portland, ME
    '76600': '38340',  # Pittsfield, MA
    '76450': '35980',  # Norwich-New London-Westerly, CT-RI
    '75700': '35300',  # New Haven, CT
    '75550': '35100',  # New Bedford, MA
    '74950': '31700',  # Manchester, NH
    '74650': '30340',  # Lewiston-Auburn, ME
    '73450': '25540',  # Hartford-West Hartford-East Hartford, CT
    '72400': '15540',  # Burlington-South Burlington, VT
    '71950': '14860',  # Bridgeport-Stamford-Norwalk, CT
    '71650': '14460',  # Boston-Cambridge-Nashua, MA-NH
    '70900': '12700',  # Barnstable Town, MA
    '70750': '12620'   # Bangor, ME
}


# Replace values in 'AREA' column with their corresponding GEOID values using .loc

MSA_Scores_25_SKBA.loc[:, 'AREA'] = MSA_Scores_25_SKBA['AREA'].replace(msa_to_geoid)
MSA_Scores_50_SKBA.loc[:, 'AREA'] = MSA_Scores_50_SKBA['AREA'].replace(msa_to_geoid)
MSA_Scores_75_SKBA.loc[:, 'AREA'] = MSA_Scores_75_SKBA['AREA'].replace(msa_to_geoid)
MSA_Scores_90_SKBA.loc[:, 'AREA'] = MSA_Scores_90_SKBA['AREA'].replace(msa_to_geoid)

MSA_Scores_25_ultium.loc[:, 'AREA'] = MSA_Scores_25_ultium['AREA'].replace(msa_to_geoid)
MSA_Scores_50_ultium.loc[:, 'AREA'] = MSA_Scores_50_ultium['AREA'].replace(msa_to_geoid)
MSA_Scores_75_ultium.loc[:, 'AREA'] = MSA_Scores_75_ultium['AREA'].replace(msa_to_geoid)
MSA_Scores_90_ultium.loc[:, 'AREA'] = MSA_Scores_90_ultium['AREA'].replace(msa_to_geoid)




merged_SKBA_25 = counties_gdf.merge(MSA_Scores_25_SKBA, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_SKBA_50 = counties_gdf.merge(MSA_Scores_50_SKBA, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_SKBA_75 = counties_gdf.merge(MSA_Scores_75_SKBA, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_SKBA_90 = counties_gdf.merge(MSA_Scores_90_SKBA, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')

merged_Ultium_25 = counties_gdf.merge(MSA_Scores_25_ultium, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_Ultium_50 = counties_gdf.merge(MSA_Scores_50_ultium, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_Ultium_75 = counties_gdf.merge(MSA_Scores_75_ultium, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')
merged_Ultium_90 = counties_gdf.merge(MSA_Scores_90_ultium, left_on='NAMELSAD', right_on='AREA_MATCH', how='left')



import geopandas as gpd
import matplotlib.colorbar as colorbar
import geopandas as gpd

def generate_all_maps():
    # Parameters for the maps
    datasets = {
        'merged_SKBA_25': {'data': merged_SKBA_25, 'match_type': 'Low Similarity Threshold (25%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_50': {'data': merged_SKBA_50, 'match_type': 'Mid Similarity Threshold (50%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_75': {'data': merged_SKBA_75, 'match_type': 'High Similarity Threshold (75%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_90': {'data': merged_SKBA_90, 'match_type': 'Very High Similarity Threshold (90%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_Ultium_25': {'data': merged_Ultium_25, 'match_type': 'Low Similarity Threshold (25%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_50': {'data': merged_Ultium_50, 'match_type': 'Mid Similarity Threshold (50%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_75': {'data': merged_Ultium_75, 'match_type': 'High Similarity Threshold (75%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_90': {'data': merged_Ultium_90, 'match_type': 'Very High Similarity Threshold (90%)', 'Company': 'Plant 1 Engineering Intensive'},
    }

    column_types = [
        'Average Percent of Occupation Needed at',
        'Max Percent of Any Occupation Needed at'
    ]
    type_labels = {
        'Average Percent of Occupation Needed at': 'Average Labor Supply Strain %',
        'Max Percent of Any Occupation Needed at': 'Max Labor Supply Strain %'
    }
    demands = [50, 90]
    vmin = 0
    vmax = 200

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

    # Load state shapefile
    states = counties_gdf
    excluded_fips = ['60', '66', '69', '78', '02', '15']
    states = states[~states['STATEFP'].isin(excluded_fips)]

    # Loop over all combinations of parameters
    for dataset_name, dataset_info in datasets.items():
        print('boom another')
        dataset = dataset_info['data']
        match_type = dataset_info['match_type']
        company = dataset_info['Company']

        for column_type in column_types:
            strain_type = type_labels[column_type]

            for demand in demands:
                print('ONE')
                # Set demand label
                demand_label = "Baseline" if demand == 50 else "High"

                column_to_map = f"{column_type} {demand}"
                fig, ax = plt.subplots(1, 1, figsize=(15, 15))

                # Plot the data
                dataset.plot(
                    column=column_to_map,
                    ax=ax,
                    cmap=cmap,
                    norm=norm,
                    edgecolor='k'
                )

                # Plot state boundaries
                states.boundary.plot(ax=ax, linewidth=1, edgecolor='black')

                # Add manual colorbar
                cax = fig.add_axes([0.92, 0.25, 0.02, 0.5])
                cb = colorbar.ColorbarBase(
                    cax,
                    cmap=cmap,
                    norm=norm,
                    orientation='vertical',
                    ticks=[0, 10, 20, 40, 60, 100, 150, 200]
                )
                # Rotated label top-to-bottom, inward
                cb.set_label(f"{strain_type}", rotation=270, labelpad=20)

                # Set title with three lines
                title = f"{strain_type}\n{demand_label} Demand based on {company} model\n{match_type}"
                ax.set_title(title, fontsize=16, loc='center')

                ax.set_xlim([-130, -60])
                ax.set_ylim([20, 50])

                # Extract similarity threshold from match_type
                threshold_percent = match_type.split('(')[-1].replace(')', '')

                # Create concise filename: Avg_Plant1_Baseline_25%.png
                short_type = "Avg" if "Average" in column_type else "Max"
                short_company = company.replace("Plant ", "Plant")
                save_path = f"/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/county-maps/{short_type}_{short_company}_{demand_label}_{threshold_percent}.png"
                plt.savefig(save_path, bbox_inches='tight')
                plt.close(fig)

    print("All maps generated and saved!")


# Call the function
generate_all_maps()

