import pandas as pd
import plotly.express as px

# Load the cleaned data
df = pd.read_csv("data/insurance_clean.csv")

# Compute average charges by region
region_avg_charges = df.groupby("region")["charges"].mean().reset_index()
region_avg_charges.columns = ["Region", "Average Charges"]

# Define the (approximate) centroids for each region
# These coordinates are used to place a marker representing the region
region_coords = {
    "northeast": {"lat": 42.36, "lon": -71.06, "full_name": "Northeast US"},  # Boston
    "southeast": {"lat": 33.75, "lon": -84.39, "full_name": "Southeast US"},  # Atlanta
    "southwest": {"lat": 34.05, "lon": -118.24, "full_name": "Southwest US"},  # Los Angeles
    "northwest": {"lat": 47.61, "lon": -122.33, "full_name": "Northwest US"}   # Seattle
}

# Add the coordinates and full names to the DataFrame
region_avg_charges["lat"] = region_avg_charges["Region"].map(lambda x: region_coords[x]["lat"])
region_avg_charges["lon"] = region_avg_charges["Region"].map(lambda x: region_coords[x]["lon"])
region_avg_charges["Full Region Name"] = region_avg_charges["Region"].map(lambda x: region_coords[x]["full_name"])

# Create an interactive map with markers
# Each marker represents a region and its color/size indicates the average charge
fig = px.scatter_geo(
    region_avg_charges,
    lat="lat",
    lon="lon",
    color="Average Charges",  # Marker color is based on the average charge
    size="Average Charges",   # Marker size is based on the average charge
    hover_name="Full Region Name",
    hover_data={
        "Region": True,
        "Average Charges": ":$,.2f",  # Currency formatting
        "lat": False,  # Do not show the coordinates in the hover
        "lon": False   # Do not show the coordinates in the hover
    },
    projection="albers usa",  # Projection centered on the USA
    scope="usa",              # Restrict the view to the USA
    color_continuous_scale=px.colors.sequential.Plasma, # Color scale
    title="Average Insurance Charges by Region in the USA"
)

fig.update_geos(
    showland=True, landcolor="lightgray",
    showocean=True, oceancolor="lightblue",
    showlakes=True, lakecolor="lightblue",
    showrivers=True, rivercolor="lightblue",
    showsubunits=True, subunitcolor="white"
)

fig.update_layout(
    margin={"r":0,"t":50,"l":0,"b":0},
    coloraxis_colorbar=dict(
        title="Average Charge",
        tickprefix="$"
    )
)

# Save the interactive map as HTML
output_path = "interactive_map_usa_regions_v2.html"
fig.write_html(output_path, include_plotlyjs="cdn")

print(f"✓ Interactive map generated: {output_path}")
print(f"To open it, double-click the file {output_path} or open it in your browser.")

