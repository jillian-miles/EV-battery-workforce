#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Oct  9 14:19:38 2025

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
#from thresholding_new_july import threshold_tables, similarity_merged
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm

from SEPT_MAPS_janbaseline import threshold_table_q25, threshold_table_q50, threshold_table_q75, threshold_table_q90 
from SEPT_MAPS_janbaseline import qualified_jobs_q25, qualified_jobs_q50, qualified_jobs_q75, qualified_jobs_q90

from newenglandmsa import NE_county_msa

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


# COMBINE NE_county_msa and resultsupd 
# results upd has an empty row at end for "FIPS"
# get rid of that one, make a new one for both that combines STATE and COUNTY codes


resultupd['FIPS'] = resultupd['State FIPS'].astype(str).str.zfill(2) + \
                           resultupd['County FIPS'].astype(str).str.zfill(3)

NE_county_msa['FIPS'] = NE_county_msa['State FIPS'].astype(str).str.zfill(2) + \
                              NE_county_msa['County FIPS'].astype(str).str.zfill(3)

NE_county_msa.loc[NE_county_msa['State abbreviation'] != 'CT', 'County'] = \
    NE_county_msa.loc[NE_county_msa['State abbreviation'] != 'CT', 'County'] + " County"



### this is close, just have to match column names, get rid of old CT .... BFGHRBWKEHJBFEWOFHJEKLBDCHSKGFHUEWJNCDSBVGHLUFJKEWN

NE_county_msa.rename(columns={"County": "County name"}, inplace=True)
resultupd.rename(columns={"County name (or Township name for the New England states)": "County name"}, inplace=True)
NE_county_msa.rename(columns={"County total pop": "Population Estimate"}, inplace=True)
resultupd.rename(columns={"POPESTIMATE2023": "Population Estimate"}, inplace=True)
NE_county_msa.rename(columns={"May 2023 MSA code ": "May 2023 MSA code"}, inplace=True)


# Define New England states
new_england_states = ["ME", "MA", "NH", "VT", "CT", "RI"]

# Keep only rows NOT in New England
resultupd = resultupd[~resultupd['State abbreviation'].isin(new_england_states)]


# --- Step 4: Combine the two DataFrames ---
combined_df_new = pd.concat([resultupd, NE_county_msa], ignore_index=True)

counties_population_percentage = combined_df_new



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
                new_row['AREA_NAME'] = county['County name']
                new_row['PRIM_STATE'] = county['State abbreviation']
                if pd.notna(row['TOT_EMP']):
                    new_row['TOT_EMP'] = row['TOT_EMP'] * (county['percent_of_msa'] / 100)
                expanded_rows.append(new_row)
        else:
            area_code = row['AREA']  # match counties dataset
            counties_in_area = counties_population_df[counties_population_df['May 2023 MSA code'] == area_code]

            for _, county in counties_in_area.iterrows():
                new_row = row.copy()
                new_row['FIPS'] = str(county['State FIPS']).zfill(2) + str(county['County FIPS']).zfill(3)
                new_row['AREA_NAME'] = county['County name']
                new_row['PRIM_STATE'] = county['State abbreviation']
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
expanded_q90_corrected = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q90, counties_population_percentage)
expanded_q75_corrected = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q75, counties_population_percentage)
expanded_q50_corrected = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q50, counties_population_percentage)
expanded_q25_corrected = expand_and_clean_non_msa(msa_and_non_threshold_filtered_q25, counties_population_percentage)




# List of expanded datasets
#expanded_dfs = [expanded_q25, expanded_q50, expanded_q75, expanded_q90]

def add_area_match(df):
    # Create Area Match
    df['Area Match'] = df.apply(
        lambda row: row['AREA_TITLE'] if pd.isna(row.get('FIPS')) or row.get('FIPS') == '' else row.get('AREA_NAME'),
        axis=1
    )
    print("first col done)")
    # Create Area Match 2 (Area Match + State abbreviation)
    df['Area Match 2'] = df['Area Match'] + ', ' + df['PRIM_STATE']
    print("second col done)")

    # Reorder columns so Area Match appears right after AREA_NAME
    cols = df.columns.tolist()
    if 'AREA_NAME' in cols and 'Area Match' in cols:
        # Move Area Match and Area Match 2 right after AREA_NAME
        area_match_idx = cols.index('Area Match')
        area_match2_idx = cols.index('Area Match 2')
        cols.insert(cols.index('AREA_NAME') + 1, cols.pop(area_match2_idx))
        cols.insert(cols.index('AREA_NAME') + 1, cols.pop(area_match_idx))
        df = df[cols]
    print("reorder done)")

    return df


expanded_q25am = add_area_match(expanded_q25_corrected)
expanded_q50am = add_area_match(expanded_q50_corrected)
expanded_q75am = add_area_match(expanded_q75_corrected)
expanded_q90am = add_area_match(expanded_q90_corrected)



#print("Unique count:", expanded_q90['Area Match 2'].nunique())
#print("Examples:", expanded_q90['Area Match 2'].unique()[:10])

# NOWWWWWWWWWWWW


# For every uniqur areamatch 2 in expanded_q90am
    # for every key&item occupation in qualified_jobs_q90
        # look up the A_median value for the key value in that areamatch 2
        # smalllll chance there may be two rows with that occupation and areamatch 2, in which case, we average them
        # save as a compare variable
        # create a new variable called total jobs
        # then for each occupation in the dict item's list
            # find the distribution of salary ranges ['A_PCT10', 'A_PCT25', 'A_MEDIAN', 'A_PCT75', 'A_PCT90']
            # plug the compare variable and those into the linear_percent_below function
            #then take that output and multiply by the TOT_EMP for the item in the list of the value of the dict
            #add that value to total jobs variable
        # once done,  we want to save to a new df that is like this: 
        #if an occ is not found for that area, or is nan or whatever in tot_emp, we skip it.
        #'''    
        #rows.append({
        #    'AREA': area,
        #    'AREA_TYPE': area_type,
        #    'PRIM_STATE': prim_state, #state abbreviation
        #    'AREA_TITLE': area_title,
        #    'AREA_MATCH': area_match,
        #    'AREA_MATCH_2': area_match_2,
        #    'FIPS': fips,
        #    'OCC_CODE': occ_code,
        #    '# qualified jobs': int(round(scaled_total)),
        #    '''
        #then return the output


#JILLLLLL JILLLLL JILLLLL UR HERE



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


from tqdm import tqdm
import pandas as pd
import numpy as np

def count_qualified_jobs_clean(df, qualified_jobs_by_soc, print_progress=True, show_inner_progress=False):
    """
    Compute # qualified jobs per county row and occupation.
    
    Supports multiple rows per county (e.g., New England) and keeps them individually.
    """
    
    numeric_cols = ['A_PCT10', 'A_PCT25', 'A_MEDIAN', 'A_PCT75', 'A_PCT90', 'TOT_EMP']
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors='coerce')
    
    # Precompute fallback averages for each occupation
    fallback_salaries = df.groupby('OCC_CODE')[numeric_cols[:-1]].mean(numeric_only=True).to_dict('index')
    
    # Pre-index by county + occupation
    df_indexed = df.set_index(['Area Match 2', 'OCC_CODE']).sort_index()
    
    # Precompute comparison occupation lookup (OCC_CODE → all rows, indexed by AREA_MATCH_2)
    comp_lookup = {occ: group.set_index('Area Match 2') for occ, group in df.groupby('OCC_CODE')}
    
    rows = []
    skipped_pairs = []
    
    # Outer loop over counties
    area_list = df['Area Match 2'].dropna().unique()
    area_iter = tqdm(area_list, desc="Processing Areas", unit="area") if print_progress else area_list
    
    for area_match_2 in area_iter:
        try:
            area_occ_rows = df_indexed.loc[area_match_2]
            if isinstance(area_occ_rows, pd.Series):
                area_occ_rows = area_occ_rows.to_frame().T
        except KeyError:
            continue
        
        occ_iter = qualified_jobs_by_soc.items()
        if show_inner_progress:
            occ_iter = tqdm(occ_iter, desc=f"Occ in {area_match_2}", leave=False, unit="occ")
        
        for occ_code, occ_list in occ_iter:
            try:
                occ_rows = area_occ_rows.loc[occ_code]
                if isinstance(occ_rows, pd.Series):
                    occ_rows = occ_rows.to_frame().T
            except KeyError:
                continue
            
            compare_value = occ_rows['A_MEDIAN'].mean(skipna=True)
            if pd.isna(compare_value):
                skipped_pairs.append((area_match_2, occ_code))
                continue
            
            total_jobs = 0
            
            # Loop over comparison occupations
            for occ_item in occ_list:
                if occ_item in comp_lookup:
                    dist_rows = comp_lookup[occ_item]
                    try:
                        dist_subset = dist_rows.loc[area_match_2]
                        # If multiple rows (New England), iterate over all
                        if isinstance(dist_subset, pd.DataFrame):
                            dist_iter = dist_subset.iterrows()
                        else:
                            dist_iter = [(None, dist_subset)]
                    except KeyError:
                        # Fallback: take first row in comp_lookup
                        dist_iter = [(None, dist_rows.iloc[0])]
                    
                    for _, dist_row in dist_iter:
                        percentiles = {k: dist_row.get(k, np.nan) for k in ['A_PCT10','A_PCT25','A_MEDIAN','A_PCT75','A_PCT90']}
                        tot_emp = dist_row.get('TOT_EMP', np.nan)
                        if sum(pd.notna(list(percentiles.values()))) < 3 and occ_item in fallback_salaries:
                            percentiles = fallback_salaries[occ_item]
                        pct_below = linear_percent_below(compare_value, percentiles)
                        if pd.notna(tot_emp):
                            total_jobs += pct_below * tot_emp
                else:
                    if occ_item in fallback_salaries:
                        percentiles = fallback_salaries[occ_item]
                        tot_emp = np.nan
                    else:
                        continue
            
            if total_jobs == 0 or pd.isna(total_jobs):
                continue
            
            # Append one row per original county row
            rows.append({
                'AREA_MATCH_2': area_match_2,
                'OCC_CODE': occ_code,
                '# qualified jobs': int(round(total_jobs)),
                'A_PCT10': occ_rows['A_PCT10'].mean(skipna=True),
                'A_PCT25': occ_rows['A_PCT25'].mean(skipna=True),
                'A_MEDIAN': occ_rows['A_MEDIAN'].mean(skipna=True),
                'A_PCT75': occ_rows['A_PCT75'].mean(skipna=True),
                'A_PCT90': occ_rows['A_PCT90'].mean(skipna=True),
                'TOT_EMP': occ_rows['TOT_EMP'].sum(skipna=True)
            })
    
    output_df = pd.DataFrame(rows)
    skipped_df = pd.DataFrame(skipped_pairs, columns=['AREA_MATCH_2', 'OCC_CODE'])
    
    print(f"\n⚠️ Skipped {len(skipped_pairs)} occupation-area pairs due to missing A_MEDIAN values.")
    return output_df, skipped_df



cols_to_keep = ['Area Match 2', 'OCC_CODE', 'A_PCT10', 'A_PCT25', 'A_MEDIAN', 'A_PCT75', 'A_PCT90', 'TOT_EMP']
expanded_q25am_clean = expanded_q25am[cols_to_keep].copy()
expanded_q50am_clean = expanded_q50am[cols_to_keep].copy()
expanded_q75am_clean = expanded_q75am[cols_to_keep].copy()
expanded_q90am_clean = expanded_q90am[cols_to_keep].copy()

scaled_jobs_output_df90_upd, skipped_pairs_df_90 = count_qualified_jobs_clean(expanded_q90am_clean, qualified_jobs_q90)
scaled_jobs_output_df75_upd, skipped_pairs_df_75 = count_qualified_jobs_clean(expanded_q75am_clean, qualified_jobs_q75)
scaled_jobs_output_df50_upd, skipped_pairs_df_50 = count_qualified_jobs_clean(expanded_q50am_clean, qualified_jobs_q50)
scaled_jobs_output_df25_upd, skipped_pairs_df_25 = count_qualified_jobs_clean(expanded_q25am_clean, qualified_jobs_q25)



# Define a helper function to analyze duplicates for any skipped_pairs_df
def analyze_duplicates(skipped_df, label):
    print(f"\n--- Analyzing duplicates for {label} ---")
    if skipped_df.empty:
        print("No skipped pairs found.")
        return None

    # Count how many times each AREA_MATCH_2 appears
    counts = skipped_df['AREA_MATCH_2'].value_counts()

    # Filter for duplicates (those appearing more than once)
    duplicates = counts[counts > 1]

    if duplicates.empty:
        print("No AREA_MATCH_2 values appear more than once.")
        return None

    # Get the subset of the DataFrame where AREA_MATCH_2 is duplicated
    dupes_df = skipped_df[skipped_df['AREA_MATCH_2'].isin(duplicates.index)]

    # Group by AREA_MATCH_2 and collect OCC_CODEs into a list
    duplicates_with_occs = (
        dupes_df.groupby('AREA_MATCH_2')['OCC_CODE']
        .apply(list)
        .reset_index()
        .rename(columns={'OCC_CODE': 'OCC_CODES'})
    )

    # Add a count column for convenience
    duplicates_with_occs['count'] = duplicates_with_occs['OCC_CODES'].apply(len)

    # Sort by count descending
    duplicates_with_occs = duplicates_with_occs.sort_values(by='count', ascending=False)

    print(f"Number of AREA_MATCH_2 with duplicates: {len(duplicates_with_occs)}")
    print(duplicates_with_occs.head(10))

    return duplicates_with_occs

# Analyze all four
dupes25 = analyze_duplicates(skipped_pairs_df_25, "Q25")
dupes50 = analyze_duplicates(skipped_pairs_df_50, "Q50")
dupes75 = analyze_duplicates(skipped_pairs_df_75, "Q75")
dupes90 = analyze_duplicates(skipped_pairs_df_90, "Q90")



def compare_to_labor_demand(output_df, labor_demand_dists):
    # Make a copy of output_df
    output_with_metrics = output_df.copy()

    # Merge labor_demand_dists with output_df on 'OCC_CODE'
    output_with_metrics = pd.merge(output_with_metrics, labor_demand_dists, left_on='OCC_CODE', right_on='SOC Code', how='left')
    
    output_with_metrics = output_with_metrics.drop(columns=["A_PCT10", "A_PCT25", "A_MEDIAN", "A_PCT75", "A_PCT90"])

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
output_with_metrics25_SKBA = compare_to_labor_demand(scaled_jobs_output_df25_upd, labor_demand_distributions_plant2)
output_with_metrics50_SKBA = compare_to_labor_demand(scaled_jobs_output_df50_upd, labor_demand_distributions_plant2)
output_with_metrics75_SKBA = compare_to_labor_demand(scaled_jobs_output_df75_upd, labor_demand_distributions_plant2)
output_with_metrics90_SKBA = compare_to_labor_demand(scaled_jobs_output_df90_upd, labor_demand_distributions_plant2)

output_with_metrics25_ultium = compare_to_labor_demand(scaled_jobs_output_df25_upd, labor_demand_distributions_plant1)
output_with_metrics50_ultium = compare_to_labor_demand(scaled_jobs_output_df50_upd, labor_demand_distributions_plant1)
output_with_metrics75_ultium = compare_to_labor_demand(scaled_jobs_output_df75_upd, labor_demand_distributions_plant1)
output_with_metrics90_ultium = compare_to_labor_demand(scaled_jobs_output_df90_upd, labor_demand_distributions_plant1)

county_output_with_metrics25_SKBA = output_with_metrics25_SKBA
county_output_with_metrics50_SKBA = output_with_metrics50_SKBA
county_output_with_metrics75_SKBA = output_with_metrics75_SKBA
county_output_with_metrics90_SKBA = output_with_metrics90_SKBA

county_output_with_metrics25_ultium = output_with_metrics25_ultium
county_output_with_metrics50_ultium = output_with_metrics50_ultium
county_output_with_metrics75_ultium = output_with_metrics75_ultium
county_output_with_metrics90_ultium = output_with_metrics90_ultium



def percentagethresholdexactmatch(output_metrics):
    # Initialize a list to store dictionaries of data
    readiness_data = []

    # Get unique AREA_TITLE values
    unique_areas = output_metrics['AREA_MATCH_2'].unique()

    # Loop through each unique area
    for area in unique_areas:
        # Filter output_metrics for the current area
        area_data = output_metrics[output_metrics['AREA_MATCH_2'] == area]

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
            'AREA_MATCH_2': area_data['AREA_MATCH_2'].iloc[0],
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


countyscores_25_skba = percentagethresholdexactmatch(output_with_metrics25_SKBA)
print("next")
countyscores_50_skba = percentagethresholdexactmatch(output_with_metrics50_SKBA)
print("next")
countyscores_75_skba = percentagethresholdexactmatch(output_with_metrics75_SKBA)
print("next")
countyscores_90_skba = percentagethresholdexactmatch(output_with_metrics90_SKBA)
print("next")
countyscores_25_ultium = percentagethresholdexactmatch(output_with_metrics25_ultium)
print("next")
countyscores_50_ultium = percentagethresholdexactmatch(output_with_metrics50_ultium)
print("next")
countyscores_75_ultium = percentagethresholdexactmatch(output_with_metrics75_ultium)
print("next")
countyscores_90_ultium = percentagethresholdexactmatch(output_with_metrics90_ultium)
print("done")


state_fips_to_abbrev = {
    "01": "AL",  # Alabama
    "02": "AK",  # Alaska
    "04": "AZ",  # Arizona
    "05": "AR",  # Arkansas
    "06": "CA",  # California
    "08": "CO",  # Colorado
    "09": "CT",  # Connecticut
    "10": "DE",  # Delaware
    "11": "DC",  # District of Columbia
    "12": "FL",  # Florida
    "13": "GA",  # Georgia
    "15": "HI",  # Hawaii
    "16": "ID",  # Idaho
    "17": "IL",  # Illinois
    "18": "IN",  # Indiana
    "19": "IA",  # Iowa
    "20": "KS",  # Kansas
    "21": "KY",  # Kentucky
    "22": "LA",  # Louisiana
    "23": "ME",  # Maine
    "24": "MD",  # Maryland
    "25": "MA",  # Massachusetts
    "26": "MI",  # Michigan
    "27": "MN",  # Minnesota
    "28": "MS",  # Mississippi
    "29": "MO",  # Missouri
    "30": "MT",  # Montana
    "31": "NE",  # Nebraska
    "32": "NV",  # Nevada
    "33": "NH",  # New Hampshire
    "34": "NJ",  # New Jersey
    "35": "NM",  # New Mexico
    "36": "NY",  # New York
    "37": "NC",  # North Carolina
    "38": "ND",  # North Dakota
    "39": "OH",  # Ohio
    "40": "OK",  # Oklahoma
    "41": "OR",  # Oregon
    "42": "PA",  # Pennsylvania
    "44": "RI",  # Rhode Island
    "45": "SC",  # South Carolina
    "46": "SD",  # South Dakota
    "47": "TN",  # Tennessee
    "48": "TX",  # Texas
    "49": "UT",  # Utah
    "50": "VT",  # Vermont
    "51": "VA",  # Virginia
    "53": "WA",  # Washington
    "54": "WV",  # West Virginia
    "55": "WI",  # Wisconsin
    "56": "WY"   # Wyoming
}

# assuming you already have the dictionary from before:
# state_fips_to_abbrev = { "01": "AL", "02": "AK", ... }

# and counties_gdf has a column named "STATEFP"
counties_gdf["STATEABR"] = counties_gdf["STATEFP"].map(state_fips_to_abbrev)


counties_gdf["NAME_STATE"] = (
    counties_gdf["NAMELSAD"].astype(str) + ", " + counties_gdf["STATEABR"].astype(str)
)

counties_gdf[["NAMELSAD", "STATEABR", "NAME_STATE"]].head()



co_merged_SKBA_25 = counties_gdf.merge(countyscores_25_skba, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_SKBA_50 = counties_gdf.merge(countyscores_50_skba, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_SKBA_75 = counties_gdf.merge(countyscores_75_skba, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_SKBA_90 = counties_gdf.merge(countyscores_90_skba, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')

co_merged_Ultium_25 = counties_gdf.merge(countyscores_25_ultium, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_Ultium_50 = counties_gdf.merge(countyscores_50_ultium, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_Ultium_75 = counties_gdf.merge(countyscores_75_ultium, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')
co_merged_Ultium_90 = counties_gdf.merge(countyscores_90_ultium, left_on='NAME_STATE', right_on='AREA_MATCH_2', how='left')

'''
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
                save_path = f"/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/county-maps-upd/{short_type}_{short_company}_{demand_label}_{threshold_percent}.png"
                plt.savefig(save_path, bbox_inches='tight')
                plt.close(fig)

    print("All maps generated and saved!")

'''
# Call the function
#generate_all_maps()



#MAYBE RUN HERE? AFTER  SWITCHING TO COuntY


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
summary_df = pd.DataFrame(summary_rows)
summary_df = summary_df.sort_values(["Source", "SOC Code"]).reset_index(drop=True)

summary_df.head()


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

dfs2 = {
    "MSA_Scores_25_SKBA": MSA_Scores_25_SKBA,
    "MSA_Scores_50_SKBA": MSA_Scores_50_SKBA,
    "MSA_Scores_75_SKBA": MSA_Scores_75_SKBA,
    "MSA_Scores_90_SKBA": MSA_Scores_90_SKBA,
    "MSA_Scores_25_ultium": MSA_Scores_25_ultium,
    "MSA_Scores_50_ultium": MSA_Scores_50_ultium,
    "MSA_Scores_75_ultium": MSA_Scores_75_ultium,
    "MSA_Scores_90_ultium": MSA_Scores_90_ultium,
}

summary_avgs = summarize_soc_averages(dfs2)

import seaborn as sns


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


plot_boxplots_by_metric(dfs2)

# i need to chop off theHIGH VER o


import pandas as pd

def plot_boxplots_with_mean_labels(dfs_dict, clip_quantile=0.90):
    # Mapping replacements
    plant_map = {"SKBA": "Plant 2", "ultium": "Plant 1"}
    level_map = {"25": "Low", "50": "Medium", "75": "High", "90": "Very High"}
    order = [
        "Low - Plant 1", "Low - Plant 2",
        "Medium - Plant 1", "Medium - Plant 2",
        "High - Plant 1", "High - Plant 2",
        "Very High - Plant 1", "Very High - Plant 2"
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
        plt.title(f"Distribution of {col} by Scenario (Clipped at {clip_quantile*100:.0f}th percentile)")
        plt.ylabel("Percent")
        plt.xlabel("\nSimilarity threshold (Low/Medium/High/Very High), Plant number, Mean value")
        plt.tight_layout()
        
        save_path = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/box-plots-county/"
        filename = f"{col.replace(' ', '_').replace('/', '')}.png"
        filepath = os.path.join(save_path, filename)
        plt.savefig(filepath, dpi=300)
        plt.close()  # Close the figure to save memory



plot_boxplots_with_mean_labels(dfs2)
'''

# MAYBE HERE

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib import colorbar

def plot_composite_maps():
    # Datasets organized by plant and threshold
    datasets = {
        "Plant 1": {
            "25": co_merged_Ultium_25,
            "50": co_merged_Ultium_50,
            "75": co_merged_Ultium_75
        },
        "Plant 2": {
            "25": co_merged_SKBA_25,
            "50": co_merged_SKBA_50,
            "75": co_merged_SKBA_75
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
        save_name = f"{'Avg' if 'Average' in column_type else 'Max'}_{demand_label}_Composite_COUNTY.png"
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
            "25": co_merged_Ultium_25,
            "50": co_merged_Ultium_50,
            "75": co_merged_Ultium_75
        },
        "Plant 2": {
            "25": co_merged_SKBA_25,
            "50": co_merged_SKBA_50,
            "75": co_merged_SKBA_75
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
        save_name = f"Count of Occupations above 10% LSS Threshold — {demand_label} Demand Scenario COUNTY"
        save_path = f"{output_dir}/{save_name}"
        plt.savefig(save_path, bbox_inches='tight', dpi=300)

        plt.close(fig)


plot_composite_maps_counts()







