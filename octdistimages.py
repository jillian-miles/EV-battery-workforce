#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct 13 13:55:24 2025

@author: jillianmiles
"""

#OCT DIST IMAGES


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import os


# Input file
distribution_file = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Demand table oct.xlsx'
output_folder = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/distributions'


# Read Excel file
df = pd.read_excel(distribution_file)

# Replace N/A with NaN
df = df.replace("N/A", np.nan)

# Get unique occupations
occupations = df[['Occupation Number', 'Occupation Name']].drop_duplicates()

# Loop through occupations
for _, occ_row in occupations.iterrows():
    occ_number = occ_row['Occupation Number']
    occ_name = occ_row['Occupation Name']

    plt.figure(figsize=(10, 6))

    # Filter data for this occupation
    occ_data = df[df['Occupation Number'] == occ_number]

    colors = ['green', 'blue', 'orange', 'red', 'purple', 'brown']  # add more if needed

    # Loop through plants
    for idx, (_, plant_row) in enumerate(occ_data.iterrows()):
        plant = plant_row['Plant']
        mean = plant_row['Mean']
        std = plant_row['STD DEV']  # Use provided STD DEV

        # Skip if missing or zero
        if pd.isna(mean) or mean == 0:
            continue

        # Define range for plotting around the mean
        x_vals = np.linspace(mean - 4*std, mean + 4*std, 500)
        y_vals = norm.pdf(x_vals, loc=mean, scale=std)

        # Plot
        color = colors[idx % len(colors)]
        plt.plot(x_vals, y_vals, label=f"{plant}", color=color)
        plt.fill_between(x_vals, y_vals, alpha=0.3, color=color)

    # Skip plotting if no valid plants
    if len(plt.gca().lines) == 0:
        plt.close()
        continue

    # Formatting
    plt.title(f"Distribution of Jobs for {occ_number} - {occ_name}")
    plt.xlabel("Total Number of Jobs")
    plt.ylabel("Probability Density")
    plt.legend()
    plt.grid(alpha=0.4)

    # Save chart
    safe_name = occ_name.replace("/", "-").replace(" ", "_")
    plot_filename = os.path.join(output_folder, f"{occ_number}_{safe_name} new.png")
    plt.savefig(plot_filename, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved {plot_filename}")


# Set up subplot grid: 4 rows x 3 cols, wider than tall
fig, axes = plt.subplots(nrows=4, ncols=3, figsize=(22, 16))
axes = axes.flatten()  # flatten to 1D array for easy iteration

# Fixed colors for all charts
colors = ['green', 'blue']
plant_labels = ['Plant 1', 'Plant 2']  # for legend

# Loop through occupations and plot in subplots
for idx, occ_row in occupations.iterrows():
    occ_number = occ_row['Occupation Number']
    occ_name = occ_row['Occupation Name']
    ax = axes[idx]

    # Individual subplot title
    ax.set_title(f"{occ_number} - {occ_name}", fontsize=14, pad=14)

    # Filter data for this occupation
    occ_data = df[df['Occupation Number'] == occ_number]

    # Loop through plants
    for p_idx, (_, plant_row) in enumerate(occ_data.iterrows()):
        plant = plant_row['Plant']
        mean = plant_row['Mean']
        std = plant_row['STD DEV']

        if pd.isna(mean) or mean == 0:
            continue

        x_vals = np.linspace(mean - 4*std, mean + 4*std, 500)
        y_vals = norm.pdf(x_vals, loc=mean, scale=std)

        color = colors[p_idx % len(colors)]
        ax.plot(x_vals, y_vals, color=color)
        ax.fill_between(x_vals, y_vals, alpha=0.3, color=color)

    # Formatting subplot
    ax.tick_params(axis='both', labelsize=12)
    ax.grid(alpha=0.3)

# Turn off any empty subplot (12th)
for j in range(len(occupations), len(axes)):
    axes[j].axis('off')

# Set big shared axis labels with padding
fig.text(0.53, 0.03, 'Total Number of Jobs', ha='center', fontsize=20)
fig.text(0.04, 0.5, 'Probability Density', va='center', rotation='vertical', fontsize=20)

# Add overall title with padding
fig.suptitle('Estimated Distributions for Occupations of Interest at Identified Plants',
             fontsize=22, y=0.98)  # moved higher to prevent overlap

# Add overarching legend in bottom-right empty subplot
axes[-1].legend(plant_labels, loc='center', fontsize=14, frameon=False)
axes[-1].axis('off')  # keep axes off

# Adjust layout so axis labels and titles don't overlap
plt.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.08, hspace=0.35, wspace=0.25)

plt.show()




import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D
import os

# Input and output
distribution_file = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/Demand table oct.xlsx'
output_folder = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-oct-25/distributions'

# Read Excel file
df = pd.read_excel(distribution_file)
df = df.replace("N/A", np.nan)

# Select occupations of interest
target_occs = ['17-2112', '51-9061', '51-1011']
df_subset = df[df['Occupation Number'].isin(target_occs)]

# Get unique occupation names
occupations = df_subset[['Occupation Number', 'Occupation Name']].drop_duplicates()

# Reorder so Industrial Engineers (17-2112) is first
desired_order = ['17-2112', '51-9061', '51-1011']
occupations['Occupation Number'] = pd.Categorical(occupations['Occupation Number'], categories=desired_order, ordered=True)
occupations = occupations.sort_values('Occupation Number')

# Colors and legend
colors = ['green', 'blue']
plant_labels = ['Plant 1', 'Plant 2']
legend_lines = [Line2D([0], [0], color=colors[i], lw=2) for i in range(len(plant_labels))]

# Create figure with GridSpec: 3 plots + small legend column
fig = plt.figure(figsize=(22, 6))
gs = gridspec.GridSpec(1, 4, width_ratios=[1,1,1,0.06], wspace=0.25)

axes = [fig.add_subplot(gs[0, i]) for i in range(3)]

import textwrap

# Loop through selected occupations
for idx, occ_row in enumerate(occupations.itertuples()):
    occ_number = occ_row._1
    occ_name = occ_row._2
    ax = axes[idx]

    # Filter data for this occupation
    occ_data = df_subset[df_subset['Occupation Number'] == occ_number]

    # Plot distributions for each plant
    for p_idx, (_, plant_row) in enumerate(occ_data.iterrows()):
        plant = plant_row['Plant']
        mean = plant_row['Mean']
        std = plant_row['STD DEV']

        if pd.isna(mean) or mean == 0:
            continue

        x_vals = np.linspace(mean - 4*std, mean + 4*std, 500)
        y_vals = norm.pdf(x_vals, loc=mean, scale=std)

        color = colors[p_idx % len(colors)]
        ax.plot(x_vals, y_vals, color=color, lw=2)
        ax.fill_between(x_vals, y_vals, alpha=0.2, color=color)

    # Formatting: wrap titles to 2 lines, reduce font slightly
    wrapped_title = "\n".join(textwrap.wrap(f"{occ_number} - {occ_name}", width=40))
    ax.set_title(wrapped_title, fontsize=14, pad=15)

    ax.set_xlabel("Total Number of Jobs", fontsize=12)
    ax.set_ylabel("Probability Density", fontsize=12)
    ax.tick_params(axis='both', labelsize=12)
    ax.grid(alpha=0.3)

# Increase horizontal spacing so titles don’t collide
plt.subplots_adjust(left=0.07, right=0.82, top=0.795, bottom=0.12, wspace=0.35)


# Add legend in the small right column
ax_legend = fig.add_subplot(gs[0, 3])
ax_legend.legend(legend_lines, plant_labels, loc='center', fontsize=14, frameon=False)
ax_legend.axis('off')  # hide axes

# Overall title
fig.suptitle('Estimated Job Distributions for Selected Occupations', fontsize=18, y=0.99, x=.42)

# Save
plot_filename = os.path.join(output_folder, "selected_occupations_3_across_right_legend_tight.png")
#plt.savefig(plot_filename, dpi=300, bbox_inches="tight")
plt.show()

print(f"Saved {plot_filename}")