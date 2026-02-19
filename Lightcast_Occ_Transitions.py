#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jul 10 11:02:10 2024

@author: jillianmiles
"""
import pandas as pd

#SANKEY

# Load the spreadsheet
file_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/LightcastS3Pulls/industrial_engineers_pull.csv'
df = pd.read_csv(file_path)

# Remove Rows with no start date
df = df[~df['start_date'].isnull()]

# Convert date columns to datetime
df['start_date'] = pd.to_datetime(df['start_date'], errors='coerce')
#df['end_date'] = pd.to_datetime(df['end_date'], errors='coerce')

# Sort the data by id and start_date
df = df.sort_values(by=['id', 'start_date'])


#for any row where id begins with '-' or '--' can you replace with 'x' or 'xx' ?
# Replace leading '-' with 'x' and '--' with 'xx' in the id column
df['id'] = df['id'].str.replace(r'^--', 'xx', regex=True).str.replace(r'^-', 'x', regex=True)



# Initialize an empty list to store the transitions
transitions = []

# Group by id and iterate through each group to create job transitions
for id, group in df.groupby('id'):
    group = group.reset_index(drop=True)
    for i in range(len(group) - 1):
        old_job = group.iloc[i]
        new_job = group.iloc[i + 1]
        transitions.append({
            'id': id,

            'Old SOC_5': old_job['soc_5'] if 'soc_5' in old_job else None,
            'Old SOC_5 Name': old_job['soc_5_name'] if 'soc_5_name' in old_job else None,
            'New SOC_5': new_job['soc_5'] if 'soc_5' in new_job else None,
            'New SOC_5 Name': new_job['soc_5_name'] if 'soc_5_name' in new_job else None,
            'Old Start Date': old_job['start_date'] if 'start_date' in old_job else None,
            'Old End Date': old_job['end_date'] if 'end_date' in old_job else None,
            'New Start Date': new_job['start_date'] if 'start_date' in new_job else None,
            'New End Date': new_job['end_date'] if 'end_date' in new_job else None,
            'Old NAICS': old_job['naics6'] if 'naics6' in old_job else None,
            'New NAICS': new_job['naics6'] if 'naics6' in new_job else None,
            'Old Company Name': old_job['company_name'] if 'company_raw' in old_job else None,
            'New Company Name': new_job['company_name'] if 'company_raw' in new_job else None,
            'Old Company Code': old_job['company'] if 'company_raw' in old_job else None,
            'New Company Code': new_job['company'] if 'company_raw' in new_job else None,
            'Old Company Raw': old_job['company_raw'] if 'company_raw' in old_job else None,
            'New Company Raw': new_job['company_raw'] if 'company_raw' in new_job else None
        })

# Create a DataFrame from the transitions list
transitions_df = pd.DataFrame(transitions)

# Add new columns to transitions_df
transitions_df['Same SOC'] = transitions_df.apply(lambda row: 'Y' if row['Old SOC_5'] == row['New SOC_5'] else 'N', axis=1)
transitions_df['Same NAICS'] = transitions_df.apply(lambda row: 'Y' if row['Old NAICS'] == row['New NAICS'] else 'N', axis=1)
transitions_df['Same Company'] = transitions_df.apply(lambda row: 'Y' if row['Old Company Name'] == row['New Company Name'] else 'N', axis=1)

# Define the directory and file path
directory_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/transition_data_Industrial Engineers.csv'
# Save the transition_counts DataFrame to a CSV file
transitions_df.to_csv(directory_path, index=False)

# transistions_df_no_extra make this the same as transitions_df except, it deletes any row where neither Old SOC_5 nor New SOC_5 = 17-2112 
# Create transitions_df_no_extra by filtering out rows where neither Old SOC_5 nor New SOC_5 is 17-2112
transitions_df_no_extra = transitions_df[
    (transitions_df['Old SOC_5'] == '17-2112') | 
    (transitions_df['New SOC_5'] == '17-2112')
]

# Define the directory and file path
directory_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/transition_data_Industrial Engineers_no_extra.csv'
# Save the transition_counts DataFrame to a CSV file
transitions_df_no_extra.to_csv(directory_path, index=False)



# Group by Old SOC_5 and New SOC_5, and count occurrences
transition_counts = transitions_df_no_extra.groupby(['Old SOC_5', 'New SOC_5']).size().reset_index(name='Transition Count')

# Define the directory and file path
directory_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/transition_counts_Industrial Engineers_no_extra.csv'

# Save the transition_counts DataFrame to a CSV file
transition_counts.to_csv(directory_path, index=False)


import plotly.graph_objects as go
import pandas as pd


# Add suffixes to nodes to differentiate between start and end nodes
transition_counts['Old SOC_5'] = transition_counts['Old SOC_5'] + '_O'
transition_counts['New SOC_5'] = transition_counts['New SOC_5'] + '_N'


transition_counts = transition_counts.sort_values(by='New SOC_5')
transition_counts.reset_index(drop=True)

transition_counts = transition_counts.sort_values(by='Old SOC_5')
transition_counts.reset_index(drop=True)


# Get unique start and end nodes separately
start_nodes = transition_counts['Old SOC_5'].unique()
end_nodes = transition_counts['New SOC_5'].unique()

# Sort start nodes and end nodes alphabetically
start_nodes = sorted(start_nodes)
end_nodes = sorted(end_nodes)

# Combine start and end nodes, maintaining the order
nodes = pd.Index(start_nodes + list(set(end_nodes) - set(start_nodes)))

# Create a dictionary to map nodes to indices
node_dict = {node: idx for idx, node in enumerate(nodes)}

# Create lists of source and target indices based on node dictionary
sources = transition_counts['Old SOC_5'].map(node_dict)
targets = transition_counts['New SOC_5'].map(node_dict)

# Define colors for nodes and links
node_colors = ['#FF5733', '#33FF57', '#5733FF', '#FF5733', '#33FF57', '#5733FF'] * (len(nodes) // 6 + 1)  # Example colors
link_colors = ['#A9A9A9'] * len(transition_counts)  # Gray color for links

# Create a Plotly figure for the Sankey diagram
fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15,  # Padding between nodes
        thickness=20,  # Thickness of the flow links
        line=dict(color="black", width=0.5),  # Style of the links
        label=nodes,  # Labels for the nodes
        color=node_colors[:len(nodes)]  # Node colors
    ),
    link=dict(
        source=sources,  # Source nodes indices
        target=targets,  # Target nodes indices
        value=transition_counts['Transition Count'],  # Values (flow thickness)
        color=link_colors  # Link colors
    )
)])

# Update layout settings for the diagram to make it very long
fig.update_layout(
    title_text="Simplified SOC Transitions",  # Title of the diagram
    font_size=10,  # Adjust font size if needed
    plot_bgcolor='white',  # White background color
    paper_bgcolor='white',  # White paper color
    height=3000  # Increase height for readability (adjust as needed)
)

# Save the simplified Sankey diagram as an image file
fig.write_image('/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-July/sankey_diagram_IE_no_extra-NEW.png')

print("IE Sankey diagram saved")





'''
# Get unique nodes from 'Old SOC_5' and 'New SOC_5'
nodes = pd.Index(pd.concat([transition_counts['Old SOC_5'], transition_counts['New SOC_5']]).unique())

# Create a dictionary to map nodes to indices
node_dict = {node: idx for idx, node in enumerate(nodes)}

# Create lists of source and target indices based on node dictionary
sources = transition_counts['Old SOC_5'].map(node_dict)
targets = transition_counts['New SOC_5'].map(node_dict)

# Create a Plotly figure for Sankey diagram
fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15,  # Padding between nodes
        thickness=20,  # Thickness of the flow links
        line=dict(color="black", width=0.5),  # Style of the links
        label=nodes  # Labels for the nodes
    ),
    link=dict(
        source=sources,  # Source nodes indices
        target=targets,  # Target nodes indices
        value=transition_counts['Transition Count']  # Values (flow thickness)
    )
)])

# Update layout settings for the diagram
fig.update_layout(
    title_text="SOC Transitions",  # Title of the diagram
    font_size=10  # Adjust font size if needed
)

# Save the Sankey diagram as an HTML file
file_path = '/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-July/sankey_diagram.html'
#fig.write_html(file_path)

# Optionally, save as an image (uncomment if needed)
fig.write_image('/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/plots-July/sankey_diagram.png')

print(f"Sankey diagram saved at: {file_path}")
'''
'''
transition_counts = pd.DataFrame({
    'Old SOC_5': ['A', 'A', 'B', 'C'],
    'New SOC_5': ['X', 'Y', 'X', 'Y'],
    'Transition Count': [10, 15, 5, 20]
})


'''







