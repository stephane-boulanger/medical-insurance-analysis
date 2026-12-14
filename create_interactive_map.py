import pandas as pd
import plotly.express as px
import json

# Load the cleaned data
df = pd.read_csv('data/insurance_clean.csv')

# Compute average charges by region
region_avg_charges = df.groupby('region')['charges'].mean().reset_index()
region_avg_charges.columns = ['Region', 'Average Charges']

# Define the (approximate) centroids for the US regions
# These coordinates are for placing markers or for a conceptual visualization
# They are not used for a direct state-level choropleth, but for a choropleth of custom regions
region_centroids = {
    'northeast': {'lat': 42.36, 'lon': -71.06, 'full_name': 'Northeast US'},
    'southeast': {'lat': 33.75, 'lon': -84.39, 'full_name': 'Southeast US'},
    'southwest': {'lat': 34.05, 'lon': -118.24, 'full_name': 'Southwest US'},
    'northwest': {'lat': 47.61, 'lon': -122.33, 'full_name': 'Northwest US'}
}

# Add the coordinates and full names to the DataFrame
region_avg_charges['lat'] = region_avg_charges['Region'].map(lambda x: region_centroids[x]['lat'])
region_avg_charges['lon'] = region_avg_charges['Region'].map(lambda x: region_centroids[x]['lon'])
region_avg_charges['Full Region Name'] = region_avg_charges['Region'].map(lambda x: region_centroids[x]['full_name'])

# Create the choropleth map of the United States
# Since the regions in your dataset do not match standard states, 
# we will use a map of the United States and color conceptual regions.
# Plotly Express cannot color arbitrary regions on a state choropleth map without a matching GeoJSON file.
# An alternative is to use a 'scatter_geo' map with colored markers, or a choropleth map by state 
# where the states are grouped into regions.

# For a choropleth map by region (more complex without a custom GeoJSON), 
# we will simulate it by using the US map and coloring the states 
# that belong to these regions. This requires a state-to-region mapping.

# Mapping of states to regions (simplified for the example)
state_to_region = {
    'ME': 'northeast', 'NH': 'northeast', 'VT': 'northeast', 'MA': 'northeast', 'RI': 'northeast', 'CT': 'northeast', 'NY': 'northeast', 'PA': 'northeast', 'NJ': 'northeast',
    'DE': 'southeast', 'MD': 'southeast', 'VA': 'southeast', 'NC': 'southeast', 'SC': 'southeast', 'GA': 'southeast', 'FL': 'southeast', 'AL': 'southeast', 'MS': 'southeast', 'LA': 'southeast', 'TN': 'southeast', 'KY': 'southeast', 'WV': 'southeast',
    'TX': 'southwest', 'OK': 'southwest', 'NM': 'southwest', 'AZ': 'southwest', 'NV': 'southwest', 'CA': 'southwest', 'UT': 'southwest', 'CO': 'southwest',
    'WA': 'northwest', 'OR': 'northwest', 'ID': 'northwest', 'MT': 'northwest', 'WY': 'northwest', 'ND': 'northwest', 'SD': 'northwest', 'NE': 'northwest', 'KS': 'northwest'
}

# Create a DataFrame for the choropleth map by state
# We will assign the region's average charge to each state in that region
state_data = pd.DataFrame(list(state_to_region.items()), columns=['State', 'Region'])
state_data = pd.merge(state_data, region_avg_charges, on='Region', how='left')

# Create the choropleth map
fig = px.choropleth(
    state_data,
    locations='State',
    locationmode='USA-states',
    color='Average Charges',
    scope='usa',
    color_continuous_scale='Plasma',
    title='Average Insurance Charges by Region in the USA',
    hover_name='Full Region Name',
    hover_data={'State': True, 'Region': False, 'Average Charges': ':, .2f'}
)

fig.update_layout(
    geo_scope='usa',
    margin={"r":0,"t":50,"l":0,"b":0},
    coloraxis_colorbar=dict(
        title="Average Charge ($)",
        tickprefix="$"
    )
)

# Save the interactive map as HTML
output_path = 'interactive_map_usa_regions.html'
fig.write_html(output_path, include_plotlyjs="cdn")

print(f"✓ Interactive map generated: {output_path}")
print(f"To open it, double-click the file {output_path} or open it in your browser.")

