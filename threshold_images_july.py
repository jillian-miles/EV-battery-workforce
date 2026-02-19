#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jul 28 14:26:41 2025

@author: jillianmiles
"""

#thresholding figures 


from thresholding_new_july import quantiles_df, occupation_names, threshold_tables, results_full_scope, merged_df, map_output_dir
import matplotlib.pyplot as plt
import seaborn as sns
import textwrap
import os
import numpy as np

# Filter out q10
quantiles_filtered = quantiles_df[quantiles_df["quantile"] != "10"].copy()

# Create combined label with SOC + wrapped occupation name (wrap width ~25 chars)
def wrap_label(row):
    occ_name_wrapped = "\n".join(textwrap.wrap(occupation_names.get(row['soc2'], 'Unknown'), width=25))
    return f"{row['soc2']} - {occ_name_wrapped}"

quantiles_filtered["soc_occ_label_wrapped"] = quantiles_filtered.apply(wrap_label, axis=1)

# Define custom color palette for quantiles
quantile_palette = {
    "25": "#1f77b4",   # blue
    "50": "#aec7e8",   # light blue
    "75": "#ff9896",   # light red
    "90": "#d62728"    # red
}

plt.figure(figsize=(14, 8))  # Larger figure size

sns.barplot(
    data=quantiles_filtered,
    y="soc_occ_label_wrapped",
    x="num_meeting_thresholds",
    hue="quantile",
    palette=quantile_palette
)

plt.xscale("log")
x_ticks = [1, 5, 10, 20, 50, 100, 200, 400]
plt.xticks(x_ticks, [str(t) for t in x_ticks])

plt.title("Number of Occupations Meeting All Thresholds by Quantile (Log Scale, Horizontal)")
plt.xlabel("# of Source Occupations (log scale)")
plt.ylabel("Destination Occupation (SOC - Name)")
plt.legend(title="Quantile Threshold", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()



def plot_and_save_threshold_heatmaps(dest_soc, threshold_tables, occupation_names, output_dir):
    if dest_soc not in threshold_tables:
        print(f"Skipping {dest_soc} — no thresholds found.")
        return

    tbl = threshold_tables[dest_soc]

    importance_measures = [idx for idx in tbl.index if "importance" in idx]
    level_measures = [idx for idx in tbl.index if "level" in idx]

    importance_tbl = tbl.loc[importance_measures]
    level_tbl = tbl.loc[level_measures]

    fig, axes = plt.subplots(2, 1, figsize=(10, 10), gridspec_kw={'height_ratios': [len(importance_tbl), len(level_tbl)]})

    sns.heatmap(
        importance_tbl,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        cbar_kws={'label': 'Threshold Value'},
        ax=axes[0]
    )
    axes[0].set_title(f"Importance Thresholds for {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})")
    axes[0].set_ylabel("Importance Similarity Dimension")
    axes[0].set_xlabel("Quantile Level")
    axes[0].set_yticklabels(axes[0].get_yticklabels(), rotation=0, ha='right')

    sns.heatmap(
        level_tbl,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        cbar_kws={'label': 'Threshold Value'},
        ax=axes[1]
    )
    axes[1].set_title(f"Level Thresholds for {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})")
    axes[1].set_ylabel("Level Similarity Dimension")
    axes[1].set_xlabel("Quantile Level")
    axes[1].set_yticklabels(axes[1].get_yticklabels(), rotation=0, ha='right')

    plt.tight_layout()

    # Save file
    filename = f"{dest_soc}_{occupation_names.get(dest_soc, dest_soc).replace(' ', '_')}_thresholds.png"
    save_path = os.path.join(output_dir, filename)
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {save_path}")

# Directory to save the plots
output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-july25/Threshold Heatmaps"
os.makedirs(output_dir, exist_ok=True)

# Loop over occupations of interest and save heatmaps
for soc_code in occupation_names.keys():
    plot_and_save_threshold_heatmaps(soc_code, threshold_tables, occupation_names, output_dir)
    
    
    
    
    
    



import os
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def plot_threshold_heatmaps_with_counts(dest_soc, threshold_tables, results_full_scope, occupation_names,
                                        quantiles_to_use, save_path):
    if dest_soc not in threshold_tables or dest_soc not in results_full_scope:
        print(f"Skipping {dest_soc} — no data found.")
        return

    tbl = threshold_tables[dest_soc]

    importance_measures = [idx for idx in tbl.index if "importance" in idx]
    level_measures = [idx for idx in tbl.index if "level" in idx]

    importance_tbl = tbl.loc[importance_measures]
    level_tbl = tbl.loc[level_measures]

    # Filter columns to quantiles_to_use
    importance_tbl = importance_tbl[[f"q{q}" for q in quantiles_to_use]]
    level_tbl = level_tbl[[f"q{q}" for q in quantiles_to_use]]

    # Extract counts for each quantile from results_full_scope
    counts_dict = results_full_scope[dest_soc]
    counts = [counts_dict[q][0] for q in quantiles_to_use]  # just the counts
    counts_df = pd.DataFrame([counts], columns=[f"q{q}" for q in quantiles_to_use], index=["# Qualified Occupations"])

    # Plotting all three heatmaps stacked
    fig, axes = plt.subplots(3, 1, figsize=(12, 16),
                             gridspec_kw={'height_ratios': [len(importance_tbl), len(level_tbl), 1]})

    # Importance heatmap
    sns.heatmap(
        importance_tbl,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        cbar_kws={'label': 'Threshold Value'},
        ax=axes[0]
    )
    axes[0].set_title(f"Importance Thresholds for {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})")
    axes[0].set_ylabel("Importance Similarity Dimension")
    axes[0].set_xlabel("Quantile Level")
    axes[0].set_yticklabels(axes[0].get_yticklabels(), rotation=0, ha='right')

    # Level heatmap
    sns.heatmap(
        level_tbl,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        cbar_kws={'label': 'Threshold Value'},
        ax=axes[1]
    )
    axes[1].set_title(f"Level Thresholds for {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})")
    axes[1].set_ylabel("Level Similarity Dimension")
    axes[1].set_xlabel("Quantile Level")
    axes[1].set_yticklabels(axes[1].get_yticklabels(), rotation=0, ha='right')

    # Counts heatmap
    sns.heatmap(
        counts_df,
        annot=True,
        fmt="d",
        cmap="RdBu_r",
        cbar_kws={'label': 'Number of Occupations'},
        ax=axes[2]
    )
    axes[2].set_title("Number of Source Occupations Meeting All Thresholds")
    axes[2].set_ylabel("")
    axes[2].set_xlabel("Quantile Level")
    axes[2].set_yticklabels(axes[2].get_yticklabels(), rotation=0)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved plot to {save_path}")



# Directory to save the plots
output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-july25/Threshold_Heatmaps"
os.makedirs(output_dir, exist_ok=True)

# Define quantile sets
quantiles_with_q10 = ["10", "25", "50", "75", "90"]
quantiles_without_q10 = ["25", "50", "75", "90"]

for soc_code in occupation_names.keys():
    # Plot with q10 included
    filename1 = f"{soc_code}_{occupation_names.get(soc_code, soc_code).replace(' ', '_')}_thresholds_q10.png"
    save_path1 = os.path.join(output_dir, filename1)
    plot_threshold_heatmaps_with_counts(
        soc_code,
        threshold_tables,
        results_full_scope,
        occupation_names,
        quantiles_with_q10,
        save_path1
    )

    # Plot without q10
    filename2 = f"{soc_code}_{occupation_names.get(soc_code, soc_code).replace(' ', '_')}_thresholds_no_q10.png"
    save_path2 = os.path.join(output_dir, filename2)
    plot_threshold_heatmaps_with_counts(
        soc_code,
        threshold_tables,
        results_full_scope,
        occupation_names,
        quantiles_without_q10,
        save_path2
    )


def plot_and_save_reverse_cdf(dest_soc, merged_df, threshold_tables, occupation_names, output_dir):
    """
    Plots Reverse CDF for Level & Importance measures (without vertical lines)
    and saves the figure as a PNG in the given output directory.
    """
    # Skip SOCs not in threshold_tables (no thresholds)
    if dest_soc not in threshold_tables:
        print(f"Skipping SOC {dest_soc}: Not in 90% transitions set.")
        return
    
    # Extract thresholds for this occupation
    thresh_tbl = threshold_tables[dest_soc]
    dest_name = occupation_names.get(dest_soc, dest_soc)
    
    # Split measures
    level_measures = [c for c in thresh_tbl.index if "level" in c]
    importance_measures = [c for c in thresh_tbl.index if "importance" in c]
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), sharey=True)
    dest_df = merged_df[merged_df["soc2"] == dest_soc]

    def plot_group(measures, ax, title, show_ylabel=True):
        for col in measures:
            scores = np.sort(dest_df[col].dropna())
            reverse_cdf = 1 - np.arange(1, len(scores)+1)/len(scores)
            ax.plot(scores, reverse_cdf, label=col.replace("_"," ").title(), linewidth=2)
        
        ax.set_title(title)
        ax.set_xlabel("Similarity Score")
        if show_ylabel:
            ax.set_ylabel("Fraction of Source Occupations ≥ X")
        ax.legend()
        ax.grid(True)

    # Left: Level measures (with y-label)
    plot_group(level_measures, axes[0], "Level Measures", show_ylabel=True)
    # Right: Importance measures (duplicate y-label)
    plot_group(importance_measures, axes[1], "Importance Measures", show_ylabel=True)
    
    plt.suptitle(f"Similarity and Sufficiency Survival Charts\n{dest_name} ({dest_soc})")
    plt.tight_layout()
    
    # Save figure
    filename = f"{dest_soc}_{dest_name.replace(' ', '_')}_reverse_cdf_noVERT.png"
    save_path = os.path.join(output_dir, filename)
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {save_path}")



# Loop over all occupations of interest, saving each plot
for soc_code in occupation_names.keys():
    plot_and_save_reverse_cdf(soc_code, merged_df, threshold_tables, occupation_names, map_output_dir)



##### NEW HEATMAPS


import os
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def plot_threshold_heatmaps_with_counts_new(dest_soc, threshold_tables, results_full_scope, occupation_names,
                                        quantiles_to_use, save_path):
    if dest_soc not in threshold_tables or dest_soc not in results_full_scope:
        print(f"Skipping {dest_soc} — no data found.")
        return

    tbl = threshold_tables[dest_soc]

    importance_measures = [idx for idx in tbl.index if "importance" in idx]
    level_measures = [idx for idx in tbl.index if "level" in idx]

    importance_tbl = tbl.loc[importance_measures]
    level_tbl = tbl.loc[level_measures]

    # Filter columns to quantiles_to_use
    importance_tbl = importance_tbl[[f"q{q}" for q in quantiles_to_use]]
    level_tbl = level_tbl[[f"q{q}" for q in quantiles_to_use]]

    # Extract counts for each quantile
    counts_dict = results_full_scope[dest_soc]
    counts = [counts_dict[q][0] for q in quantiles_to_use]
    counts_df = pd.DataFrame([counts], columns=[f"q{q}" for q in quantiles_to_use], index=["# Qualified Occupations"])

    # Adjust figure size dynamically (slimmer width, fixed box height)
    row_height = 0.6
    fig_height = (len(importance_tbl) + len(level_tbl) + 1) * row_height + 6
    fig_width = max(8, len(quantiles_to_use) * 1.2)  # dynamic but slimmer width
    fig, axes = plt.subplots(3, 1, figsize=(fig_width, fig_height),
                             gridspec_kw={'height_ratios': [len(importance_tbl), len(level_tbl), 1]})

    # Shared heatmap styling
    heatmap_kws = dict(annot=True, fmt=".3f", cmap="RdBu_r", cbar_kws={'label': 'Threshold Value'},
                       annot_kws={"size": 14})

    # Importance heatmap
    sns.heatmap(importance_tbl, ax=axes[0], **heatmap_kws)
    axes[0].set_title(f"Importance Thresholds for \n {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})",
                      fontsize=16)
    axes[0].set_ylabel("Importance Similarity Dimension", fontsize=14)
    axes[0].set_xlabel("Quantile Level", fontsize=14)
    axes[0].tick_params(axis='both', labelsize=12)
    axes[0].set_yticklabels(axes[0].get_yticklabels(), rotation=0, ha='right')

    # Level heatmap
    sns.heatmap(level_tbl, ax=axes[1], **heatmap_kws)
    axes[1].set_title(f"Level Thresholds for \n {occupation_names.get(dest_soc, dest_soc)} ({dest_soc})", fontsize=16)
    axes[1].set_ylabel("Level Similarity Dimension", fontsize=14)
    axes[1].set_xlabel("Quantile Level", fontsize=14)
    axes[1].tick_params(axis='both', labelsize=12)
    axes[1].set_yticklabels(axes[1].get_yticklabels(), rotation=0, ha='right')

    # Counts heatmap
    sns.heatmap(counts_df, annot=True, fmt="d", cmap="RdBu_r",
                cbar_kws={'label': 'Number of Occupations'}, annot_kws={"size": 16}, ax=axes[2])
    axes[2].set_title("# Incumbent Occupations Meeting Thresholds", fontsize=16)
    axes[2].set_ylabel("")
    axes[2].set_xlabel("Quantile Level", fontsize=14)
    axes[2].tick_params(axis='both', labelsize=12)
    axes[2].set_yticklabels(axes[2].get_yticklabels(), rotation=0)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved plot to {save_path}")


# Directory to save the plots
output_dir = "/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-july25/Threshold_Heatmaps_new"
os.makedirs(output_dir, exist_ok=True)

# Define quantile sets
quantiles_with_q10 = ["10", "25", "50", "75", "90"]
quantiles_without_q10 = ["25", "50", "75", "90"]

for soc_code in occupation_names.keys():
    # Plot with q10 included
    filename1 = f"{soc_code}_{occupation_names.get(soc_code, soc_code).replace(' ', '_')}_thresholds_q10.png"
    save_path1 = os.path.join(output_dir, filename1)
    plot_threshold_heatmaps_with_counts_new(
        soc_code,
        threshold_tables,
        results_full_scope,
        occupation_names,
        quantiles_with_q10,
        save_path1
    )

    # Plot without q10
    filename2 = f"{soc_code}_{occupation_names.get(soc_code, soc_code).replace(' ', '_')}_thresholds_no_q10.png"
    save_path2 = os.path.join(output_dir, filename2)
    plot_threshold_heatmaps_with_counts_new(
        soc_code,
        threshold_tables,
        results_full_scope,
        occupation_names,
        quantiles_without_q10,
        save_path2
    )







