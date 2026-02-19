#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Sep 30 10:27:13 2025

@author: jillianmiles
"""

# SEPT NEW MAPS - 

# FIRST - MAP With JUST MSAs (no non-MSAs)
# SECOND - MAP With MSAs and Non-MSA data included, but done at county level for Non-MSAs (assume occupation numbers distributed evenly with population in non-metro areas)
# THIRD - Map by county overall... 

 
# IDENTIFYING QUALIFIED JOBS LIST NEW


import pandas as pd
import os
from thresholding_new_july import threshold_tables, similarity_merged
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm


#DATA LOADING 

# Load all files in the directory (adjust the path as necessary)
path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/MSA Data/'
all_files = [os.path.join(path, f) for f in os.listdir(path)]

# Combine all non-msg Excel files into a single dataframe
dfs = [pd.read_excel(file) for file in all_files]
MSAandNonOccData = pd.concat(dfs, ignore_index=True)

# Load Similarity Metric Data (Excel file)
similarity_metric_file = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/Similarity Metric Calculations - All SOCs SKAs copy.xlsx'
similarity_sheets = pd.read_excel(similarity_metric_file, sheet_name=None)

# Extract the first 6 sheets and save as dataframes
similarity_matrices = {sheet_name: df for sheet_name, df in list(similarity_sheets.items())[:6]}
similarity_dfs = {
    sheet_name: df.set_index(df.columns[0]).round(6) for sheet_name, df in list(similarity_sheets.items())[:6]
}

#THIS IS WHERE WE CHOOSE WHICH DEMAND SAMPLE

# Load Labor Demand Sample Excel file
labor_demand_file = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/august/plant_2_percentiles_new.csv'
labor_demand_distributions_plant2 = pd.read_csv(labor_demand_file)

# Load Labor Demand Sample Excel file
labor_demand_file_ultium = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/august/plant_1_percentiles_new.csv'
labor_demand_distributions_plant1 = pd.read_csv(labor_demand_file_ultium)


MSA_data = MSAandNonOccData



def identify_qualified_jobs_from_threshold_table(
    threshold_tables,
    similarity_df,
    quantile="q25"
):
    """
    Identify qualified source occupations for each dest SOC using actual threshold tables.

    Parameters:
    - threshold_tables: dict of {soc2 -> DataFrame} with 6x5 thresholds (each row = similarity metric, each col = quantile)
    - similarity_df: long-form DataFrame with columns: soc1, soc2, and all similarity_cols
    - quantile: string like 'q25', 'q50' — must match a column name in threshold tables

    Returns:
    - qualified_jobs_by_soc: dict of {soc2 -> list of qualifying soc1s}
    """

    qualified_jobs_by_soc = {}

    for soc2, thresh_tbl in threshold_tables.items():
        if quantile not in thresh_tbl.columns:
            print(f"⚠️  {quantile} not in threshold table for {soc2}")
            continue

        # Build threshold row for this SOC2 and quantile
        thresholds = thresh_tbl[quantile].to_dict()  # {metric: threshold}

        # Filter similarity_df for this destination
        cand_df = similarity_df[similarity_df["soc2"] == soc2].copy()

        # Apply threshold filter
        mask = (cand_df[list(thresholds.keys())] >= pd.Series(thresholds)).all(axis=1)
        qualified_soc1s = cand_df.loc[mask, "soc1"].tolist()

        qualified_jobs_by_soc[soc2] = qualified_soc1s

    return qualified_jobs_by_soc


qualified_jobs_q25 = identify_qualified_jobs_from_threshold_table(
    threshold_tables=threshold_tables,
    similarity_df=similarity_merged,
    quantile="q25"
)

qualified_jobs_q50 = identify_qualified_jobs_from_threshold_table(
    threshold_tables=threshold_tables,
    similarity_df=similarity_merged,
    quantile="q50"
)

qualified_jobs_q75 = identify_qualified_jobs_from_threshold_table(
    threshold_tables=threshold_tables,
    similarity_df=similarity_merged,
    quantile="q75"
)

qualified_jobs_q90 = identify_qualified_jobs_from_threshold_table(
    threshold_tables=threshold_tables,
    similarity_df=similarity_merged,
    quantile="q90"
)


qualified_jobs_q25['51-9199'] = qualified_jobs_q25['51-9198'] + ['51-9199']
qualified_jobs_q50['51-9199'] = qualified_jobs_q50['51-9198'] + ['51-9199']
qualified_jobs_q75['51-9199'] = qualified_jobs_q75['51-9198'] + ['51-9199']
qualified_jobs_q90['51-9199'] = qualified_jobs_q90['51-9198'] + ['51-9199']



#DO NOT RE RUN ABOVE HERE UNLESS UTTERLY NECESSARY 


def dict_to_threshold_table(qualified_jobs_dict, threshold_type_label):
    rows = []
    for soc2, soc1_list in qualified_jobs_dict.items():
        for soc1 in soc1_list:
            rows.append({
                'soc2': soc2,
                'soc1': soc1,
                'threshold_type': threshold_type_label,
                'threshold': None  # or set a meaningful value if you have one
            })
    return pd.DataFrame(rows)

threshold_table_q25 = dict_to_threshold_table(qualified_jobs_q25, 'q25')
threshold_table_q50 = dict_to_threshold_table(qualified_jobs_q50, 'q50')
threshold_table_q75 = dict_to_threshold_table(qualified_jobs_q75, 'q75')
threshold_table_q90 = dict_to_threshold_table(qualified_jobs_q90, 'q90')



def filter_msa_non_msa_data_no_col_fix(msa_non_occ_data, threshold_table):
    """
    Filters MSA and non-MSA data based on threshold_table, including placeholder rows for missing SOCs.

    Parameters:
    - msa_non_occ_data (DataFrame): Labor supply data for MSAs/non-MSAs.
    - threshold_table (DataFrame): DataFrame with 'soc2', 'soc1', 'threshold_type', 'threshold'.

    Returns:
    - msa_and_non_threshold_filtered (DataFrame): Filtered and filled DataFrame.
    """
    import numpy as np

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


msa_and_non_threshold_filtered_q25 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q25)
msa_and_non_threshold_filtered_q50 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q50)
msa_and_non_threshold_filtered_q75 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q75)
msa_and_non_threshold_filtered_q90 = filter_msa_non_msa_data_no_col_fix(MSA_data, threshold_table_q90)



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
    unique_areas = msa_non_threshold_filtered['AREA_TITLE'].unique()

    for area_title in unique_areas:
        area_group = msa_non_threshold_filtered[msa_non_threshold_filtered['AREA_TITLE'] == area_title]
        area = str(area_group['AREA'].iloc[0]) if not area_group.empty else None
        area_type = area_group['AREA_TYPE'].iloc[0] if not area_group.empty else None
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
                'OCC_CODE': occ_code,
                '# qualified jobs': int(round(scaled_total)),
                'Area-OCC Incomplete': area_occ_incomplete_flag
            })

    output_df = pd.DataFrame(rows, columns=['AREA', 'AREA_TYPE', 'PRIM_STATE', 'AREA_TITLE', 'OCC_CODE', '# qualified jobs', 'Area-OCC Incomplete'])

    return output_df


output_df25_scaled = count_qualified_jobs(msa_and_non_threshold_filtered_q25, qualified_jobs_q25)
output_df50_scaled = count_qualified_jobs(msa_and_non_threshold_filtered_q50, qualified_jobs_q50)
output_df75_scaled = count_qualified_jobs(msa_and_non_threshold_filtered_q75, qualified_jobs_q75)
output_df90_scaled = count_qualified_jobs(msa_and_non_threshold_filtered_q90, qualified_jobs_q90)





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
#output_with_metrics25_SKBA = output_with_metrics25_SKBA[output_with_metrics25_SKBA['OCC_CODE'] != '51-4041']
#output_with_metrics50_SKBA = output_with_metrics50_SKBA[output_with_metrics50_SKBA['OCC_CODE'] != '51-4041']
#output_with_metrics75_SKBA = output_with_metrics75_SKBA[output_with_metrics75_SKBA['OCC_CODE'] != '51-4041']
#output_with_metrics90_SKBA = output_with_metrics90_SKBA[output_with_metrics90_SKBA['OCC_CODE'] != '51-4041']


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
MSA_Scores_Filtered_SKBA_25 = MSA_Scores_25_SKBA[MSA_Scores_25_SKBA['AREA_TYPE'] == 4]

MSA_Scores_50_SKBA = percentagethresholdexactmatch(output_with_metrics50_SKBA)
MSA_Scores_Filtered_SKBA_50 = MSA_Scores_50_SKBA[MSA_Scores_50_SKBA['AREA_TYPE'] == 4]

MSA_Scores_75_SKBA = percentagethresholdexactmatch(output_with_metrics75_SKBA)
MSA_Scores_Filtered_SKBA_75 = MSA_Scores_75_SKBA[MSA_Scores_75_SKBA['AREA_TYPE'] == 4]

MSA_Scores_90_SKBA = percentagethresholdexactmatch(output_with_metrics90_SKBA)
MSA_Scores_Filtered_SKBA_90 = MSA_Scores_90_SKBA[MSA_Scores_90_SKBA['AREA_TYPE'] == 4]

MSA_Scores_25_ultium = percentagethresholdexactmatch(output_with_metrics25_ultium)
MSA_Scores_Filtered_ultium_25 = MSA_Scores_25_ultium[MSA_Scores_25_ultium['AREA_TYPE'] == 4]

MSA_Scores_50_ultium = percentagethresholdexactmatch(output_with_metrics50_ultium)
MSA_Scores_Filtered_ultium_50 = MSA_Scores_50_ultium[MSA_Scores_50_ultium['AREA_TYPE'] == 4]

MSA_Scores_75_ultium = percentagethresholdexactmatch(output_with_metrics75_ultium)
MSA_Scores_Filtered_ultium_75 = MSA_Scores_75_ultium[MSA_Scores_75_ultium['AREA_TYPE'] == 4]

MSA_Scores_90_ultium = percentagethresholdexactmatch(output_with_metrics90_ultium)
MSA_Scores_Filtered_ultium_90 = MSA_Scores_90_ultium[MSA_Scores_90_ultium['AREA_TYPE'] == 4]


'''
def occupation_strain_summary(output_metrics):
    # Get unique SOC codes and names
    occupations = output_metrics[['SOC Code', 'SOC Name']].drop_duplicates()
    results = []

    # Get all areas for denominator
    total_areas = output_metrics['AREA_TITLE'].nunique()

    for _, occ in occupations.iterrows():
        soc_code = occ['SOC Code']
        soc_name = occ['SOC Name']

        # Filter rows for this SOC
        occ_data = output_metrics[output_metrics['SOC Code'] == soc_code]

        # Count areas where >10% at 50th and 90th
        areas_above10_50 = occ_data.groupby('AREA_TITLE')['50th supply needed (%)'].max()
        areas_above10_90 = occ_data.groupby('AREA_TITLE')['90th supply needed (%)'].max()

        share_50 = (areas_above10_50 > 10).mean() * 100
        share_90 = (areas_above10_90 > 10).mean() * 100

        results.append({
            'SOC Code': soc_code,
            'SOC Name': soc_name,
            'Baseline (50th >10%)': share_50,
            'High (90th >10%)': share_90
        })

    return pd.DataFrame(results)



summary_SKBA_25 = occupation_strain_summary(output_with_metrics25_SKBA)
summary_SKBA_50 = occupation_strain_summary(output_with_metrics50_SKBA)
summary_SKBA_75 = occupation_strain_summary(output_with_metrics75_SKBA)
summary_SKBA_90 = occupation_strain_summary(output_with_metrics90_SKBA)

summary_ultium_25 = occupation_strain_summary(output_with_metrics25_ultium)
summary_ultium_50 = occupation_strain_summary(output_with_metrics50_ultium)
summary_ultium_75 = occupation_strain_summary(output_with_metrics75_ultium)
summary_ultium_90 = occupation_strain_summary(output_with_metrics90_ultium)

def combine_summaries(
    summary_SKBA_25, summary_SKBA_50, summary_SKBA_75, summary_SKBA_90,
    summary_ultium_25, summary_ultium_50, summary_ultium_75, summary_ultium_90
):
    # Dict of all summaries with nice labels
    summary_dict = {
        "SKBA_25": summary_SKBA_25,
        "SKBA_50": summary_SKBA_50,
        "SKBA_75": summary_SKBA_75,
        "SKBA_90": summary_SKBA_90,
        "Ultium_25": summary_ultium_25,
        "Ultium_50": summary_ultium_50,
        "Ultium_75": summary_ultium_75,
        "Ultium_90": summary_ultium_90,
    }

    merged = None
    for label, df in summary_dict.items():
        # Rename columns except SOC identifiers
        df = df.rename(columns={
            "Baseline (50th >10%)": f"{label}_Baseline",
            "High (90th >10%)": f"{label}_High"
        })

        if merged is None:
            merged = df
        else:
            merged = pd.merge(merged, df, on=["SOC Code", "SOC Name"], how="outer")

    return merged


combined_summary = combine_summaries(
    summary_SKBA_25, summary_SKBA_50, summary_SKBA_75, summary_SKBA_90,
    summary_ultium_25, summary_ultium_50, summary_ultium_75, summary_ultium_90
)

'''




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


# Load the MSA groups shapefile for contiguous states
#UPDATING HERE FOR CT
msa_groups_48 = gpd.read_file("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/msa_groups_48_updateCT.shp")


merged_SKBA_25 = msa_groups_48.merge(MSA_Scores_25_SKBA, left_on='May 2023 M', right_on='AREA', how='left')
merged_SKBA_50 = msa_groups_48.merge(MSA_Scores_50_SKBA, left_on='May 2023 M', right_on='AREA', how='left')
merged_SKBA_75 = msa_groups_48.merge(MSA_Scores_75_SKBA, left_on='May 2023 M', right_on='AREA', how='left')
merged_SKBA_90 = msa_groups_48.merge(MSA_Scores_90_SKBA, left_on='May 2023 M', right_on='AREA', how='left')

merged_Ultium_25 = msa_groups_48.merge(MSA_Scores_25_ultium, left_on='May 2023 M', right_on='AREA', how='left')
merged_Ultium_50 = msa_groups_48.merge(MSA_Scores_50_ultium, left_on='May 2023 M', right_on='AREA', how='left')
merged_Ultium_75 = msa_groups_48.merge(MSA_Scores_75_ultium, left_on='May 2023 M', right_on='AREA', how='left')
merged_Ultium_90 = msa_groups_48.merge(MSA_Scores_90_ultium, left_on='May 2023 M', right_on='AREA', how='left')


merged_SKBA_25_filtered = merged_SKBA_25[merged_Ultium_90['AREA_TYPE'] == 4]
merged_SKBA_50_filtered = merged_SKBA_50[merged_Ultium_90['AREA_TYPE'] == 4]
merged_SKBA_75_filtered = merged_SKBA_75[merged_Ultium_90['AREA_TYPE'] == 4]
merged_SKBA_90_filtered = merged_SKBA_90[merged_Ultium_90['AREA_TYPE'] == 4]


merged_Ultium_25_filtered = merged_Ultium_25[merged_Ultium_90['AREA_TYPE'] == 4]
merged_Ultium_50_filtered = merged_Ultium_50[merged_Ultium_90['AREA_TYPE'] == 4]
merged_Ultium_75_filtered = merged_Ultium_75[merged_Ultium_90['AREA_TYPE'] == 4]
merged_Ultium_90_filtered = merged_Ultium_90[merged_Ultium_90['AREA_TYPE'] == 4]


'''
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
    states_shapefile_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/CBSA Shapefiles/tl_2023_us_state.shp'
    states = gpd.read_file(states_shapefile_path)
    excluded_fips = ['60', '66', '69', '78', '02', '15']
    states = states[~states['STATEFP'].isin(excluded_fips)]

    # Loop over all combinations of parameters
    for dataset_name, dataset_info in datasets.items():
        dataset = dataset_info['data']
        match_type = dataset_info['match_type']
        company = dataset_info['Company']

        for column_type in column_types:
            strain_type = type_labels[column_type]

            for demand in demands:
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
                save_path = f"/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/msa-and-nonmsa-maps/{short_type}_{short_company}_{demand_label}_{threshold_percent}.png"
                plt.savefig(save_path, bbox_inches='tight')
                plt.close(fig)

    print("All maps generated and saved!")


# Call the function
generate_all_maps()


def generate_all_maps_no_non():
    # Parameters for the maps
    datasets = {
        'merged_SKBA_25': {'data': merged_SKBA_25_filtered, 'match_type': 'Low Similarity Threshold (25%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_50': {'data': merged_SKBA_50_filtered, 'match_type': 'Mid Similarity Threshold (50%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_75': {'data': merged_SKBA_75_filtered, 'match_type': 'High Similarity Threshold (75%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_SKBA_90': {'data': merged_SKBA_90_filtered, 'match_type': 'Very High Similarity Threshold (90%)', 'Company': 'Plant 2 Labor Intensive'},
        'merged_Ultium_25': {'data': merged_Ultium_25_filtered, 'match_type': 'Low Similarity Threshold (25%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_50': {'data': merged_Ultium_50_filtered, 'match_type': 'Mid Similarity Threshold (50%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_75': {'data': merged_Ultium_75_filtered, 'match_type': 'High Similarity Threshold (75%)', 'Company': 'Plant 1 Engineering Intensive'},
        'merged_Ultium_90': {'data': merged_Ultium_90_filtered, 'match_type': 'Very High Similarity Threshold (90%)', 'Company': 'Plant 1 Engineering Intensive'},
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
    states_shapefile_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/CBSA Shapefiles/tl_2023_us_state.shp'
    states = gpd.read_file(states_shapefile_path)
    excluded_fips = ['60', '66', '69', '78', '02', '15']
    states = states[~states['STATEFP'].isin(excluded_fips)]

    # Loop over all combinations of parameters
    for dataset_name, dataset_info in datasets.items():
        dataset = dataset_info['data']
        match_type = dataset_info['match_type']
        company = dataset_info['Company']

        for column_type in column_types:
            strain_type = type_labels[column_type]

            for demand in demands:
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
                save_path = f"/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/msa-only-maps/{short_type}_{short_company}_{demand_label}_{threshold_percent}.png"
                plt.savefig(save_path, bbox_inches='tight')
                plt.close(fig)

    print("All maps generated and saved!")


# Call the function
generate_all_maps_no_non()

'''

import pandas as pd
from collections import Counter

# --- put your dfs and names here ---
dfs = [
    MSA_Scores_25_SKBA, 
    MSA_Scores_50_SKBA, 
    MSA_Scores_75_SKBA, 
    MSA_Scores_90_SKBA, 
    MSA_Scores_25_ultium,
    MSA_Scores_50_ultium, 
    MSA_Scores_75_ultium, 
    MSA_Scores_90_ultium
]

names = [
    "MSA_Scores_25_SKBA", 
    "MSA_Scores_50_SKBA", 
    "MSA_Scores_75_SKBA", 
    "MSA_Scores_90_SKBA", 
    "MSA_Scores_25_ultium",
    "MSA_Scores_50_ultium", 
    "MSA_Scores_75_ultium", 
    "MSA_Scores_90_ultium"
]

summary_rows = []

for df_name, df in zip(names, dfs):
    # --- handle NaNs and flatten lists ---
    socs_50 = [soc for sublist in df["SOC Codes >10 at 50"].dropna() for soc in sublist]
    socs_90 = [soc for sublist in df["SOC Codes >10 at 90"].dropna() for soc in sublist]

    total_rows = len(df)

    count_50 = Counter(socs_50)
    count_90 = Counter(socs_90)

    all_socs = set(count_50.keys()) | set(count_90.keys())

    for soc in all_socs:
        c50 = count_50.get(soc, 0)
        c90 = count_90.get(soc, 0)
        summary_rows.append({
            "Source": df_name,
            "SOC Code": soc,
            "Count >10 at 50": c50,
            "% of Total >10 at 50": c50 / total_rows * 100,
            "Count >10 at 90": c90,
            "% of Total >10 at 90": c90 / total_rows * 100
        })

# --- Combine into summary df ---
summary_df_MSAs = pd.DataFrame(summary_rows)
summary_df_MSAs = summary_df_MSAs.sort_values(["Source", "SOC Code"]).reset_index(drop=True)

summary_df_MSAs.head()



def summarize_soc_averages(dfs_dict):
    """
    Summarize mean values of key occupation percent columns for each dataset.

    Parameters:
        dfs_dict (dict): mapping of dataset name -> DataFrame

    Returns:
        pd.DataFrame: summary table with the average of the four numeric columns
    """

    cols_to_avg = [
        "Average Percent of Occupation Needed at 50",
        "Average Percent of Occupation Needed at 90",
        "Max Percent of Any Occupation Needed at 50",
        "Max Percent of Any Occupation Needed at 90",
    ]

    summary_rows = []

    for name, df in dfs_dict.items():
        summary = {"Source": name}

        for col in cols_to_avg:
            summary[f"Mean {col}"] = df[col].mean(skipna=True)

        summary_rows.append(summary)

    summary_df = pd.DataFrame(summary_rows)
    summary_df = summary_df.sort_values("Source").reset_index(drop=True)

    return summary_df





dfs3 = {
    "MSA_Scores_25_SKBA": MSA_Scores_25_SKBA,
    "MSA_Scores_50_SKBA": MSA_Scores_50_SKBA,
    "MSA_Scores_75_SKBA": MSA_Scores_75_SKBA,
    "MSA_Scores_25_ultium": MSA_Scores_25_ultium,
    "MSA_Scores_50_ultium": MSA_Scores_50_ultium,
    "MSA_Scores_75_ultium": MSA_Scores_75_ultium,
}

summary_avgs_MSAs3 = summarize_soc_averages(dfs3)



import seaborn as sns
'''

def plot_boxplots_by_metric(dfs_dict, clip_quantile=0.95):
    cols = [
        "Average Percent of Occupation Needed at 50",
        "Average Percent of Occupation Needed at 90",
        "Max Percent of Any Occupation Needed at 50",
        "Max Percent of Any Occupation Needed at 90",
    ]

    all_df = []
    for name, df in dfs_dict.items():
        temp = df[cols].copy()

        # Clip extreme values
        for col in cols:
            upper = temp[col].quantile(clip_quantile)
            temp[col] = temp[col].clip(upper=upper)

        temp["Source"] = name
        all_df.append(temp)

    long_df = pd.concat(all_df, ignore_index=True)

    for col in cols:
        plt.figure(figsize=(10, 6))
        sns.boxplot(
            data=long_df,
            x="Source",
            y=col,
            palette="Set2",
            showfliers=True,
        )
        plt.title(f"Distribution of {col} (Clipped at {clip_quantile*100:.0f}th percentile)")
        plt.xticks(rotation=25, ha="right")
        plt.ylabel("Percent")
        plt.xlabel("")
        plt.tight_layout()
        plt.show()


plot_boxplots_by_metric(dfs3)
'''
'''

def plot_boxplots_with_mean_labels(dfs_dict, clip_quantile=0.99):
    # Mapping replacements
    plant_map = {"SKBA": "Plant 2", "ultium": "Plant 1"}
    level_map = {"25": "Low", "50": "Medium", "75": "High"}
    order = [
        "Low - Plant 1", "Low - Plant 2",
        "Medium - Plant 1", "Medium - Plant 2",
        "High - Plant 1", "High - Plant 2"
    ]
    
    cols = [
        "Average Percent of Occupation Needed at 50",
        "Average Percent of Occupation Needed at 90",
        "Max Percent of Any Occupation Needed at 50",
        "Max Percent of Any Occupation Needed at 90",
    ]

    all_df = []

    # Combine and process datasets
    for name, df in dfs_dict.items():
        temp = df[cols].copy()

        # Clip extreme values
        for col in cols:
            upper = temp[col].quantile(clip_quantile)
            temp[col] = temp[col].clip(upper=upper)

        # Extract level + plant from name
        plant = next(label for key, label in plant_map.items() if key in name)
        level = next(label for key, label in level_map.items() if key in name)

        temp["Scenario"] = f"{level} - {plant}"
        temp["Level"] = level
        temp["Plant"] = plant
        all_df.append(temp)

    long_df = pd.concat(all_df, ignore_index=True)

    # Compute means per scenario
    scenario_means = long_df.groupby("Scenario")[cols].mean().reset_index()

    # Color palette
    palette = {
        "Plant 2": "#a6cee3",  # light blue
        "Plant 1": "#b2df8a",  # light green
    }

    for col in cols:
        plt.figure(figsize=(10, 6))

        sns.boxplot(
            data=long_df,
            x="Scenario",
            y=col,
            order=order,
            palette=[palette[plant] for _, plant in [s.split(" - ") for s in order]],
            showfliers=True,
        )

        # Prepare stacked x-axis labels with mean as third line
        new_labels = []
        for scenario in order:
            level, plant = scenario.split(" - ")
            mean_val = scenario_means.loc[scenario_means["Scenario"] == scenario, col].values[0]
            new_labels.append(f"{level}\n{plant}\n{mean_val:.1f}")

        plt.xticks(ticks=range(len(order)), labels=new_labels)
        
        # ---- Custom title logic ----
        if "Average" in col:
            measure = "Average"
        elif "Max" in col:
            measure = "Maximum"
        else:
            measure = ""

        if "50" in col:
            demand = "Baseline"
        elif "90" in col:
            demand = "High"
        else:
            demand = ""

        plt.title(f"Distribution of {measure} Labor Supply Strain score across all MSAs and Non-MSAs at {demand} Demand")

        plt.ylabel("Labor Supply Strain")
        plt.xlabel("\nSimilarity threshold (Low/Medium/High), Plant number, Mean value")
        plt.tight_layout()
        
        save_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/box-plots-MSA/"
        filename = f"{col.replace(' ', '_').replace('/', '')}-noveryhigh-NEW.png"
        filepath = os.path.join(save_path, filename)
        plt.savefig(filepath, dpi=300)
        plt.close()


plot_boxplots_with_mean_labels(dfs3)


dfs4 = {
    "MSA_Scores_25_SKBA": MSA_Scores_Filtered_SKBA_25,
    "MSA_Scores_50_SKBA": MSA_Scores_Filtered_SKBA_50,
    "MSA_Scores_75_SKBA": MSA_Scores_Filtered_SKBA_75,
    "MSA_Scores_25_ultium": MSA_Scores_Filtered_ultium_25,
    "MSA_Scores_50_ultium": MSA_Scores_Filtered_ultium_50,
    "MSA_Scores_75_ultium": MSA_Scores_Filtered_ultium_75,
}


plot_boxplots_with_mean_labels(dfs4)

'''


'''

def plot_boxplots_with_mean_labels_swimlanes(dfs_dict, clip_quantile=0.97):
    import os
    import pandas as pd
    import seaborn as sns
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches

    # Mapping replacements
    plant_map = {"ultium": "Plant 1", "SKBA": "Plant 2"}
    level_map = {"25": "Low", "50": "Medium", "75": "High"}
    order = [
        "Low - Plant 1", "Low - Plant 2",
        "Medium - Plant 1", "Medium - Plant 2",
        "High - Plant 1", "High - Plant 2"
    ]
    
    cols = [
        "Average Percent of Occupation Needed at 50",
        "Average Percent of Occupation Needed at 90",
        "Max Percent of Any Occupation Needed at 50",
        "Max Percent of Any Occupation Needed at 90",
    ]

    all_df = []

    # Combine and process datasets
    for name, df in dfs_dict.items():
        temp = df[cols].copy()
        # Clip extreme values
        for col in cols:
            upper = temp[col].quantile(clip_quantile)
            temp[col] = temp[col].clip(upper=upper)

        # Extract level + plant
        plant = next(label for key, label in plant_map.items() if key in name)
        level = next(label for key, label in level_map.items() if key in name)

        temp["Scenario"] = f"{level} - {plant}"
        temp["Level"] = level
        temp["Plant"] = plant
        all_df.append(temp)

    long_df = pd.concat(all_df, ignore_index=True)

    # Compute means and medians per scenario
    scenario_stats = (
        long_df.groupby("Scenario")[cols]
        .agg(["mean", "median"])
        .reset_index()
    )
    scenario_stats.columns = ["Scenario"] + [f"{col}_{stat}" for col in cols for stat in ["mean", "median"]]

    # Color palette
    plant_colors = {"Plant 1": "#b2df8a", "Plant 2": "#a6cee3"}  # light blue / green
    threshold_bands = {
        "Low": "#d7f2d2",   # slightly deeper mint
        "Medium": "#fff1a8", # slightly stronger yellow
        "High": "#fbb59d"    # more coral, less pastel
    }
    # Position index mapping for swimlanes
    level_positions = {"Low": [0, 1], "Medium": [2, 3], "High": [4, 5]}

    for col in cols:
        fig, ax = plt.subplots(figsize=(10, 6))

        # Draw swimlane background bands
        for level, positions in level_positions.items():
            ax.axvspan(positions[0] - 0.5, positions[1] + 0.5,
                       facecolor=threshold_bands[level], alpha=0.3, zorder=0)

        # Plot boxplots
        sns.boxplot(
            data=long_df,
            x="Scenario",
            y=col,
            order=order,
            palette=[plant_colors[plant] for _, plant in [s.split(" - ") for s in order]],
            showfliers=True,
            ax=ax
        )

        # Create new labels with Plant + Mean/Median
        new_labels = []
        for scenario in order:
            stats_row = scenario_stats.loc[scenario_stats["Scenario"] == scenario]
            mean_val = stats_row[f"{col}_mean"].values[0]
            median_val = stats_row[f"{col}_median"].values[0]
            level, plant = scenario.split(" - ")
            new_labels.append(f"{plant}:{level}\nMean: {mean_val:.1f}\nMedian: {median_val:.1f}")

        ax.set_xticks(range(len(order)))
        ax.set_xticklabels(new_labels, fontsize=9)

        # Legends (keys)
        plant_patches = [mpatches.Patch(color=c, label=p) for p, c in plant_colors.items()]
        level_patches = [mpatches.Patch(color=v, alpha=0.3, label=k) for k, v in threshold_bands.items()]
        legend1 = ax.legend(handles=plant_patches, title="Plant", loc="upper left", bbox_to_anchor=(1.01, 1))
        legend2 = ax.legend(handles=level_patches, title="Similarity \nThreshold", loc="upper left", bbox_to_anchor=(1.01, 0.6))
        ax.add_artist(legend1)

        # Custom titles
        if "Average" in col:
            measure = "Average"
        elif "Max" in col:
            measure = "Maximum"
        else:
            measure = ""
        demand = "Baseline" if "50" in col else "High" if "90" in col else ""

        ax.set_title(f"Distribution of {measure} Labor Supply Strain Score\nacross MSAs ({demand} Demand)", fontsize=12)
        ax.set_ylabel("Labor Supply Strain (%)", fontsize=11)
        ax.set_xlabel("")
        plt.tight_layout()
        save_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/box-plots-MSA/"
        os.makedirs(save_path, exist_ok=True)
        filename = f"{col.replace(' ', '_').replace('/', '')}-swimlanes-MSAONLY.png"
        filepath = os.path.join(save_path, filename)
        plt.savefig(filepath, dpi=300, bbox_inches="tight")
        
        plt.close()




plot_boxplots_with_mean_labels_swimlanes(dfs4)

'''



import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib import colorbar

def plot_composite_maps():
    # Datasets organized by plant and threshold
    datasets = {
        "Plant 1": {
            "25": merged_Ultium_25,
            "50": merged_Ultium_50,
            "75": merged_Ultium_75
        },
        "Plant 2": {
            "25": merged_SKBA_25,
            "50": merged_SKBA_50,
            "75": merged_SKBA_75
        }
    }

    # Color settings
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

    # Shapefile (lower 48 states only)
    states_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/CBSA Shapefiles/tl_2023_us_state.shp'
    states = gpd.read_file(states_path)
    states = states[~states['STATEFP'].isin(['60', '66', '69', '78', '02', '15'])]

    # Labels for map types
    type_labels = {
        'Average Percent of Occupation Needed at': 'Average Labor Supply Strain %',
        'Max Percent of Any Occupation Needed at': 'Max Labor Supply Strain %'
    }

    # Combinations: Avg/Max × Baseline/High
    combos = [
        ('Average Percent of Occupation Needed at', 'Baseline', 50),
        ('Max Percent of Any Occupation Needed at', 'Baseline', 50),
        ('Average Percent of Occupation Needed at', 'High', 90),
        ('Max Percent of Any Occupation Needed at', 'High', 90)
    ]

    for column_type, demand_label, demand_val in combos:
        strain_label = type_labels[column_type]
        column_name = f"{column_type} {demand_val}"

        # Setup figure
        fig, axes = plt.subplots(
            nrows=2, ncols=3, figsize=(14, 6),
            subplot_kw={'aspect': 'equal'}
        )
        
        # Adjust layout so there’s room for a full-height colorbar
        plt.subplots_adjust(
            left=0.05, right=0.88, top=0.9, bottom=0.05,
            wspace=0.01, hspace=0.02
        )
        
        # Mapping for new threshold labels
        title_map = {
            "25": "Low Similarity Threshold",
            "50": "Medium Similarity Threshold",
            "75": "High Similarity Threshold"
        }
        
        for row_idx, (plant, thresholds) in enumerate(datasets.items()):
            for col_idx, (thresh_label, gdf) in enumerate(thresholds.items()):
                ax = axes[row_idx, col_idx]
                gdf.plot(column=column_name, ax=ax, cmap=cmap, norm=norm, edgecolor='black', linewidth=0.2)
                states.boundary.plot(ax=ax, linewidth=0.4, edgecolor='black')
        
                # Updated titles
                if row_idx == 0:
                    ax.set_title(title_map.get(thresh_label, thresh_label), fontsize=12, pad=3)
        
                # Label plants on left
                if col_idx == 0:
                    ax.text(-0.08, 0.5, plant, va='center', ha='right', fontsize=11, rotation=90, transform=ax.transAxes)
        
                ax.set_xticks([])
                ax.set_yticks([])
                ax.set_xlim([-130, -60])
                ax.set_ylim([20, 50])
        
        # Make colorbar the full height of both rows
        cax = fig.add_axes([0.89, 0.05, 0.015, 0.85])
        cb = colorbar.ColorbarBase(cax, cmap=cmap, norm=norm, orientation='vertical',
                                   ticks=[0, 10, 20, 40, 60, 100, 150, 200])
        cb.set_label(strain_label, rotation=270, labelpad=15)
        
        # Title for the whole figure
        fig.suptitle(f"{strain_label} {demand_label} Demand Scenario", fontsize=14, y=0.97)

        output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-jan-26/composite-figures"
        # Save
        save_name = f"{'Avg' if 'Average' in column_type else 'Max'}_{demand_label}_Composite.png"
        save_path = f"{output_dir}/{save_name}"
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
        plt.close(fig)

        #print(f"Saved {save_path}")

# Example run
plot_composite_maps()

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib import colorbar

def plot_composite_maps_counts():
    # Datasets organized by plant and threshold
    datasets = {
        "Plant 1": {
            "25": merged_Ultium_25,
            "50": merged_Ultium_50,
            "75": merged_Ultium_75
        },
        "Plant 2": {
            "25": merged_SKBA_25,
            "50": merged_SKBA_50,
            "75": merged_SKBA_75
        }
    }

    colors = [
        (0.0, 0.2, 0.6),   # single deep blue
        (1.0, 1.0, 1.0),   # white midpoint
        (1.0, 0.8, 0.8),   # light pink-red
        (1.0, 0.4, 0.4),   # medium red
        (0.8, 0.0, 0.0)    # strong red
    ]


    
    cmap = LinearSegmentedColormap.from_list("custom_bwr", colors, N=256)
    norm = Normalize(vmin=0, vmax=10)

    # Shapefile (lower 48 states only)
    states_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Geographic Analysis/CBSA Shapefiles/tl_2023_us_state.shp'
    states = gpd.read_file(states_path)
    states = states[~states['STATEFP'].isin(['60', '66', '69', '78', '02', '15'])]

    # Define combinations to plot (column name, demand label, threshold)
    combos = [
        ("Count SOC >10 at 50", "Baseline", 50),
        ("Count SOC >10 at 90", "High", 90)
    ]

    for column_name, demand_label, demand_val in combos:
        # Setup figure
        fig, axes = plt.subplots(
            nrows=2, ncols=3, figsize=(14, 6),
            subplot_kw={'aspect': 'equal'}
        )

        plt.subplots_adjust(
            left=0.05, right=0.88, top=0.9, bottom=0.05,
            wspace=0.01, hspace=0.02
        )

        # Mapping for new threshold labels
        title_map = {
            "25": "Low Similarity Threshold",
            "50": "Medium Similarity Threshold",
            "75": "High Similarity Threshold"
        }

        for row_idx, (plant, thresholds) in enumerate(datasets.items()):
            for col_idx, (thresh_label, gdf) in enumerate(thresholds.items()):
                ax = axes[row_idx, col_idx]

                # Plot the chosen column
                if column_name in gdf.columns:
                    gdf.plot(
                        column=column_name, ax=ax, cmap=cmap, norm=norm,
                        edgecolor='black', linewidth=0.2
                    )
                else:
                    gdf.plot(ax=ax, color="lightgray", edgecolor="black", linewidth=0.2)

                states.boundary.plot(ax=ax, linewidth=0.4, edgecolor='black')

                # Titles
                if row_idx == 0:
                    ax.set_title(title_map.get(thresh_label, thresh_label), fontsize=12, pad=3)
                if col_idx == 0:
                    ax.text(-0.08, 0.5, plant, va='center', ha='right', fontsize=11,
                            rotation=90, transform=ax.transAxes)

                # Clean up
                ax.set_xticks([])
                ax.set_yticks([])
                ax.set_xlim([-130, -60])
                ax.set_ylim([20, 50])

        # Colorbar
        cax = fig.add_axes([0.89, 0.05, 0.015, 0.85])
        cb = colorbar.ColorbarBase(cax, cmap=cmap, norm=norm, orientation='vertical',
                                   ticks=range(0, 11))
        cb.set_label("Number of Occupations", rotation=270, labelpad=15)

        # Figure title
        fig.suptitle(
            f"Count of Occupations above 10% LSS Threshold — {demand_label} Demand Scenario",
            fontsize=14, y=0.97
        )

        
        output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-jan-26/composite-figures"
        # Save
        save_name = f"Count of Occupations above 10% LSS Threshold — {demand_label} Demand Scenario"
        save_path = f"{output_dir}/{save_name}"
        plt.savefig(save_path, bbox_inches='tight', dpi=300)
        plt.close(fig)
        


plot_composite_maps_counts()












