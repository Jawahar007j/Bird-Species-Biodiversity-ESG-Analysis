import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

import pandas as pd


# -----------------------------
forest_file = "Bird_Monitoring_Data_FOREST.XLSX"
grass_file = "Bird_Monitoring_Data_GRASSLAND.XLSX"


# -----------------------------
# STEP 2: FUNCTION USING DICTIONARY
# -----------------------------
def merge_excel_sheets(file_path, habitat_name):
    # Create Excel object
    xls = pd.ExcelFile(file_path)

    # Dictionary to store sheets
    sheets_dict = {}

    # Load each sheet into dictionary
    for sheet in xls.sheet_names:
        df = pd.read_excel(xls, sheet_name=sheet)
        sheets_dict[sheet] = df  # KEY = sheet name, VALUE = dataframe

    # List to collect processed data
    merged_data = []

    # Iterate through dictionary
    for sheet_name, df in sheets_dict.items():
        df['Sheet_Name'] = sheet_name
        df['Habitat'] = habitat_name
        merged_data.append(df)

    # Combine all sheets
    final_df = pd.concat(merged_data, ignore_index=True)

    return final_df


# -----------------------------
# STEP 3: MERGE DATASETS
# -----------------------------
forest_merged = merge_excel_sheets(forest_file, "Forest")
grass_merged = merge_excel_sheets(grass_file, "Grassland")

# -----------------------------
# STEP 4: SAVE INDIVIDUAL FILES
# -----------------------------
forest_merged.to_excel("Forest_Merged.xlsx", index=False)
grass_merged.to_excel("Grassland_Merged.xlsx", index=False)

# -----------------------------
# STEP 5: COMBINE BOTH
# -----------------------------
combined_df = pd.concat([forest_merged, grass_merged], ignore_index=True)

# -----------------------------
# STEP 6: CLEANING (OPTIONAL BUT IMPORTANT)
# -----------------------------
combined_df.dropna(axis=1, how='all', inplace=True)  # remove empty columns
combined_df.drop_duplicates(inplace=True)  # remove duplicates
combined_df.reset_index(drop=True, inplace=True)

# -----------------------------
# STEP 7: SAVE FINAL DATASET
# -----------------------------
combined_df.to_excel("Combined_Bird_Data.xlsx", index=False)

# -----------------------------
# DONE
# -----------------------------
print("All files created successfully!")
print("Forest shape:", forest_merged.shape)
print("Grassland shape:", grass_merged.shape)
print("Combined shape:", combined_df.shape)

# Clean column names (important)
combined_df.columns = combined_df.columns.str.strip()

# Convert Date
combined_df['Date'] = pd.to_datetime(combined_df['Date'], errors='coerce')

# Extract time features
combined_df['Year'] = combined_df['Date'].dt.year
combined_df['Month'] = combined_df['Date'].dt.month

# Season function
def get_season(month):
    if month in [12, 1, 2]:
        return 'Winter'
    elif month in [3, 4, 5]:
        return 'Summer'
    elif month in [6, 7, 8, 9]:
        return 'Monsoon'
    else:
        return 'Post-Monsoon'

combined_df['Season'] = combined_df['Month'].apply(get_season)

# 🔥 USE CORRECT COLUMN HERE
count_col = 'Initial_Three_Min_Cnt'

# Seasonal trend
seasonal_trend = combined_df.groupby('Season')[count_col].sum().sort_values(ascending=False)
print(seasonal_trend)

# Yearly trend
yearly_trend = combined_df.groupby('Year')[count_col].sum()
print(yearly_trend)

# Season + Year
season_year_trend = combined_df.groupby(['Year', 'Season'])[count_col].sum().unstack()
print(season_year_trend)

import matplotlib.pyplot as plt

ax = seasonal_trend.plot(kind='bar')

plt.title("Seasonal Bird Sightings")
plt.xlabel("Season")
plt.ylabel("Total Bird Count")

# 🔥 Add values on top of bars
for i, value in enumerate(seasonal_trend):
    plt.text(i, value, str(value), ha='center', va='bottom')

plt.show()


# “Which bird species (Scientific Name) are observed across different years and seasons?”

combined_df.columns = combined_df.columns.str.strip()

combined_df['Date'] = pd.to_datetime(combined_df['Date'], errors='coerce')

combined_df['Year'] = combined_df['Date'].dt.year
combined_df['Month'] = combined_df['Date'].dt.month

def get_season(month):
    if month in [12, 1, 2]:
        return 'Winter'
    elif month in [3, 4, 5]:
        return 'Summer'
    elif month in [6, 7, 8, 9]:
        return 'Monsoon'
    else:
        return 'Post-Monsoon'

combined_df['Season'] = combined_df['Month'].apply(get_season)

species_year = combined_df.groupby(['Year', 'Scientific_Name']).size().reset_index(name='Observations')

print(species_year.head())

species_season = combined_df.groupby(['Season', 'Scientific_Name']).size().reset_index(name='Observations')

print(species_season.head())

top_species_season = species_season.sort_values(['Season', 'Observations'], ascending=[True, False])

top_species_season.groupby('Season').head(5)

species_year_season = combined_df.groupby(['Year', 'Season', 'Scientific_Name']).size().reset_index(name='Observations')

print(species_year_season.head())

top_species = combined_df['Scientific_Name'].value_counts().head(10)

top_species.plot(kind='bar')

import matplotlib.pyplot as plt
plt.title("Top 10 Most Observed Bird Species")
plt.xlabel("Scientific Name")
plt.ylabel("Observations")

# Add values
for i, v in enumerate(top_species):
    plt.text(i, v, str(v), ha='center')

plt.show()

# Observation Time: Study the Start_Time and End_Time to determine if specific time windows correlate with higher bird activity.

print(combined_df['Start_Time'].head())
combined_df['Start_Time'] = pd.to_datetime(
    combined_df['Start_Time'],
    format='%H:%M:%S',
    errors='coerce'
)
combined_df['Start_Hour'] = combined_df['Start_Time'].dt.hour
print(combined_df[['Start_Time', 'Start_Hour']].head())
def get_time_window(hour):
    if 5 <= hour < 7:
        return 'Early Morning'
    elif 7 <= hour < 9:
        return 'Peak Morning'
    elif 9 <= hour < 11:
        return 'Late Morning'
    else:
        return 'Other'

combined_df['Time_Window'] = combined_df['Start_Hour'].apply(get_time_window)

combined_df['Start_Time'] = pd.to_datetime(combined_df['Start_Time'], errors='coerce')
combined_df['Start_Hour'] = combined_df['Start_Time'].dt.hour

import matplotlib.pyplot as plt

count_col = 'Initial_Three_Min_Cnt'

time_activity = combined_df.groupby('Time_Window')[count_col].sum().sort_values(ascending=False)

ax = time_activity.plot(kind='bar')

plt.title("Bird Activity by Time Window")
plt.xlabel("Time Window")
plt.ylabel("Total Bird Count")

# Add values on bars
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

hourly_activity = combined_df.groupby('Start_Hour')[count_col].sum()

ax = hourly_activity.plot(kind='line', marker='o')

plt.title("Bird Activity by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Total Bird Count")

# Add values on points
for x, y in zip(hourly_activity.index, hourly_activity.values):
    plt.text(x, y, str(int(y)), ha='center', va='bottom')

plt.grid()
plt.tight_layout()
plt.show()

habitat_time = combined_df.groupby(['Time_Window', 'Habitat'])[count_col].sum().unstack()

ax = habitat_time.plot(kind='bar')

plt.title("Bird Activity by Time Window and Habitat")
plt.xlabel("Time Window")
plt.ylabel("Total Bird Count")

# Add values
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()


# ●	Location Insights: Group data by Location_Type (e.g., Grassland) to identify biodiversity hotspots.
count_col = 'Initial_Three_Min_Cnt'

location_activity = combined_df.groupby('Location_Type')[count_col].sum().sort_values(ascending=False)

print(location_activity)
import matplotlib.pyplot as plt

ax = location_activity.plot(kind='bar')

plt.title("Bird Activity by Location Type")
plt.xlabel("Location Type")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()
location_diversity = combined_df.groupby('Location_Type')['Scientific_Name'].nunique().sort_values(ascending=False)

print(location_diversity)
ax = location_diversity.plot(kind='bar')

plt.title("Species Diversity by Location Type")
plt.xlabel("Location Type")
plt.ylabel("Number of Unique Species")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()
location_summary = combined_df.groupby('Location_Type').agg({
    'Initial_Three_Min_Cnt': 'sum',
    'Scientific_Name': 'nunique'
}).rename(columns={
    'Initial_Three_Min_Cnt': 'Total_Birds',
    'Scientific_Name': 'Species_Count'
}).sort_values(by='Total_Birds', ascending=False)

print(location_summary)

# ●	Plot-Level Analysis: Compare observations across different Plot_Name to see which plots attract more species or specific kinds of birds.


count_col = 'Initial_Three_Min_Cnt'

plot_activity = combined_df.groupby('Plot_Name')[count_col].sum().sort_values(ascending=False)

print(plot_activity.head(10))

import matplotlib.pyplot as plt

top_plots = plot_activity.head(10)

ax = top_plots.plot(kind='bar')

plt.title("Top 10 Plots by Bird Activity")
plt.xlabel("Plot Name")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plot_diversity = combined_df.groupby('Plot_Name')['Scientific_Name'].nunique().sort_values(ascending=False)

print(plot_diversity.head(10))
top_diverse_plots = plot_diversity.head(10)

ax = top_diverse_plots.plot(kind='bar')

plt.title("Top 10 Plots by Species Diversity")
plt.xlabel("Plot Name")
plt.ylabel("Number of Species")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
plot_summary = combined_df.groupby('Plot_Name').agg({
    'Initial_Three_Min_Cnt': 'sum',
    'Scientific_Name': 'nunique'
}).rename(columns={
    'Initial_Three_Min_Cnt': 'Total_Birds',
    'Scientific_Name': 'Species_Count'
}).sort_values(by='Total_Birds', ascending=False)

print(plot_summary.head(10))
species_plot = combined_df.groupby(['Plot_Name', 'Scientific_Name']).size().reset_index(name='Observations')

print(species_plot.head())

#●	Diversity Metrics: Count unique species (Scientific_Name) observed and their distribution across Location_Type.
total_species = combined_df['Scientific_Name'].nunique()

print("Total Unique Species:", total_species)
location_species = combined_df.groupby('Location_Type')['Scientific_Name'].nunique().sort_values(ascending=False)

print(location_species)

import matplotlib.pyplot as plt

ax = location_species.plot(kind='bar')

plt.title("Species Diversity by Location Type")
plt.xlabel("Location Type")
plt.ylabel("Number of Unique Species")

# Add values
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()
species_distribution = combined_df['Scientific_Name'].value_counts()

print(species_distribution.head(10))

top_species = species_distribution.head(10)

ax = top_species.plot(kind='bar')

plt.title("Top 10 Most Observed Species")
plt.xlabel("Scientific Name")
plt.ylabel("Observation Frequency")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

species_location = combined_df.groupby(['Location_Type', 'Scientific_Name']).size().reset_index(name='Observations')

print(species_location.head())

pivot_table = combined_df.pivot_table(
    index='Scientific_Name',
    columns='Location_Type',
    aggfunc='size',
    fill_value=0
)

print(pivot_table.head())

# ●	Activity Patterns: Check the Interval_Length and ID_Method columns to identify the most common activity types (e.g., Singing).
activity_counts = combined_df['ID_Method'].value_counts()

print(activity_counts)
import matplotlib.pyplot as plt

ax = activity_counts.plot(kind='bar')

plt.title("Most Common Bird Activity Types")
plt.xlabel("ID Method (Activity Type)")
plt.ylabel("Frequency")

# Add values
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

count_col = 'Initial_Three_Min_Cnt'

activity_birds = combined_df.groupby('ID_Method')[count_col].sum().sort_values(ascending=False)

print(activity_birds)

ax = activity_birds.plot(kind='bar')

plt.title("Bird Count by Activity Type")
plt.xlabel("ID Method")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

interval_counts = combined_df['Interval_Length'].value_counts()

print(interval_counts)

ax = interval_counts.plot(kind='bar')

plt.title("Observation Interval Distribution")
plt.xlabel("Interval Length")
plt.ylabel("Frequency")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

activity_interval = combined_df.groupby(['Interval_Length', 'ID_Method']).size().unstack(fill_value=0)

print(activity_interval)
ax = activity_interval.plot(kind='bar')
plt.title("Observation Interval Distribution")
plt.xlabel("Interval Length")
plt.ylabel("Frequency")
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )
plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

# ●	Sex Ratio: Analyze the Sex column to understand the male-to-female ratio for different species.
combined_df['Sex'] = combined_df['Sex'].str.strip()
sex_counts = combined_df['Sex'].value_counts()

print(sex_counts)
import matplotlib.pyplot as plt

ax = sex_counts.plot(kind='bar')

plt.title("Overall Sex Distribution")
plt.xlabel("Sex")
plt.ylabel("Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

sex_filtered = combined_df[combined_df['Sex'].isin(['Male', 'Female'])]
species_sex = sex_filtered.groupby(['Scientific_Name', 'Sex']).size().unstack(fill_value=0)

print(species_sex.head())

species_sex['M/F Ratio'] = species_sex.get('Male', 0) / species_sex.get('Female', 1)

print(species_sex[['Male', 'Female', 'M/F Ratio']].head())

top_species = species_sex.sort_values(by='M/F Ratio', ascending=False).head(10)

ax = top_species[['Male', 'Female']].plot(kind='bar')

plt.title("Sex Distribution for Top Species")
plt.xlabel("Scientific Name")
plt.ylabel("Count")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

#●	Weather Correlation: Explore how Temperature, Humidity, Sky, and Wind impact observations, such as the number of birds or their distances.
combined_df.columns = combined_df.columns.str.strip()

# Convert numeric columns
combined_df['Temperature'] = pd.to_numeric(combined_df['Temperature'], errors='coerce')
combined_df['Humidity'] = pd.to_numeric(combined_df['Humidity'], errors='coerce')
combined_df['Distance'] = pd.to_numeric(combined_df['Distance'], errors='coerce')

count_col = 'Initial_Three_Min_Cnt'

# Create temperature bins
combined_df['Temp_Group'] = pd.cut(
    combined_df['Temperature'],
    bins=6
)

temp_analysis = combined_df.groupby('Temp_Group')['Initial_Three_Min_Cnt'].mean()

import matplotlib.pyplot as plt

ax = temp_analysis.plot(kind='bar')

plt.title("Temperature vs Avg Bird Count (Binned)")
plt.xlabel("Temperature Range")
plt.ylabel("Avg Bird Count")

# Add values
for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 2)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

# Create humidity bins
combined_df['Humidity_Group'] = pd.cut(
    combined_df['Humidity'],
    bins=6
)

humidity_analysis = combined_df.groupby('Humidity_Group')['Initial_Three_Min_Cnt'].mean()

ax = humidity_analysis.plot(kind='bar')

plt.title("Humidity vs Avg Bird Count (Binned)")
plt.xlabel("Humidity Range")
plt.ylabel("Avg Bird Count")

# Add values
for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 2)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

sky_analysis = combined_df.groupby('Sky')[count_col].mean().sort_values(ascending=False)

print(sky_analysis)

ax = sky_analysis.plot(kind='bar')

plt.title("Sky Condition vs Bird Activity")
plt.xlabel("Sky Condition")
plt.ylabel("Avg Bird Count")

for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 1)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

wind_analysis = combined_df.groupby('Wind')[count_col].mean().sort_values(ascending=False)

print(wind_analysis)

ax = wind_analysis.plot(kind='bar')

plt.title("Wind Condition vs Bird Activity")
plt.xlabel("Wind")
plt.ylabel("Avg Bird Count")

for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 1)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

distance_weather = combined_df.groupby('Sky')['Distance'].mean()

print(distance_weather)

ax = distance_weather.plot(kind='bar')


correlation = combined_df[['Temperature', 'Humidity', 'Distance', count_col]].corr()

print(correlation)


combined_df = pd.read_excel("Combined_Bird_Data.xlsx")


def convert_distance(val):
    try:
        val = str(val).lower().replace("meters", "").replace("meter", "").strip()

        if "-" in val:
            low, high = val.split("-")
            return (float(low) + float(high)) / 2

        elif "+" in val:
            return float(val.replace("+", "").strip())

        else:
            return float(val)

    except:
        return None


# Apply conversion
combined_df['Distance_Num'] = combined_df['Distance'].apply(convert_distance)
distance_weather = combined_df.groupby('Sky')['Distance_Num'].mean()

import matplotlib.pyplot as plt

ax = distance_weather.plot(kind='bar')

plt.title("Sky vs Average Observation Distance")
plt.xlabel("Sky")
plt.ylabel("Distance")

# Add values
for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 1)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

distance_sky = combined_df.groupby(['Sky', 'Distance']).size().unstack(fill_value=0)

distance_sky.plot(kind='bar', stacked=True)

import matplotlib.pyplot as plt
plt.title("Sky vs Distance Distribution")
plt.xlabel("Sky")
plt.ylabel("Number of Observations")

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

sky_analysis = combined_df.groupby('Sky')['Initial_Three_Min_Cnt'].mean()

ax = sky_analysis.plot(kind='bar')

import matplotlib.pyplot as plt
plt.title("Sky vs Average Bird Count")
plt.xlabel("Sky")
plt.ylabel("Avg Bird Count")

for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 2)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

# ●	Disturbance Effect: Assess the impact of Disturbance (e.g., slight effect) on bird sightings.

print(combined_df['Disturbance'].unique())
count_col = 'Initial_Three_Min_Cnt'

disturbance_analysis = combined_df.groupby('Disturbance')[count_col].mean().sort_values(ascending=False)

print(disturbance_analysis)
import matplotlib.pyplot as plt

ax = disturbance_analysis.plot(kind='bar')

plt.title("Disturbance vs Average Bird Count")
plt.xlabel("Disturbance Level")
plt.ylabel("Avg Bird Count")

# Add values
for p in ax.patches:
    ax.annotate(
        str(round(p.get_height(), 2)),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=30)
plt.tight_layout()
plt.show()
disturbance_total = combined_df.groupby('Disturbance')[count_col].sum()

print(disturbance_total)
disturbance_diversity = combined_df.groupby('Disturbance')['Scientific_Name'].nunique()

print(disturbance_diversity)
ax = disturbance_diversity.plot(kind='bar')

plt.title("Species Diversity vs Disturbance")
plt.xlabel("Disturbance Level")
plt.ylabel("Number of Species")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

# ●	Distance Analysis: Evaluate the Distance column to identify species typically observed closer or farther from the observer.

species_distance = combined_df.groupby(['Scientific_Name', 'Distance']).size().reset_index(name='Observations')

print(species_distance.head())
pivot_sd = combined_df.pivot_table(
    index='Scientific_Name',
    columns='Distance',
    aggfunc='size',
    fill_value=0
)

print(pivot_sd.head())
top_species = combined_df['Scientific_Name'].value_counts().head(5).index

top_data = combined_df[combined_df['Scientific_Name'].isin(top_species)]

pivot_top = top_data.pivot_table(
    index='Scientific_Name',
    columns='Distance',
    aggfunc='size',
    fill_value=0
)
import matplotlib.pyplot as plt

ax = pivot_top.plot(kind='bar', stacked=True)

plt.title("Top Species vs Observation Distance")
plt.xlabel("Scientific Name")
plt.ylabel("Number of Observations")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Example: check which species dominate close range
close_species = combined_df[combined_df['Distance'].str.contains('0-10', na=False)]

print(close_species['Scientific_Name'].value_counts().head())

# Far distance species
far_species = combined_df[combined_df['Distance'].str.contains('50-100', na=False)]

print(far_species['Scientific_Name'].value_counts().head())



#●	Flyover Frequency: Examine the Flyover_Observed column to detect trends in bird behavior during observation
print(combined_df['Flyover_Observed'].unique())
combined_df['Flyover_Observed'] = combined_df['Flyover_Observed'].astype(str).str.strip().str.title()
flyover_counts = combined_df['Flyover_Observed'].value_counts()

print(flyover_counts)
import matplotlib.pyplot as plt

ax = flyover_counts.plot(kind='bar')

plt.title("Flyover vs Non-Flyover Observations")
plt.xlabel("Flyover Observed")
plt.ylabel("Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

count_col = 'Initial_Three_Min_Cnt'

flyover_activity = combined_df.groupby('Flyover_Observed')[count_col].sum()

print(flyover_activity)

ax = flyover_activity.plot(kind='bar')

plt.title("Bird Count: Flyover vs Non-Flyover")
plt.xlabel("Flyover Observed")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

species_flyover = combined_df.groupby(['Scientific_Name', 'Flyover_Observed']).size().unstack(fill_value=0)

print(species_flyover.head())

top_species = combined_df['Scientific_Name'].value_counts().head(5).index

top_data = combined_df[combined_df['Scientific_Name'].isin(top_species)]

species_flyover_top = top_data.groupby(['Scientific_Name', 'Flyover_Observed']).size().unstack(fill_value=0)

print(species_flyover_top)

ax = species_flyover_top.plot(kind='bar')

plt.title("Top Species: Flyover vs Non-Flyover")
plt.xlabel("Scientific Name")
plt.ylabel("Observations")
# 🔥 ADD THIS PART (labels on bars)
for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# ●	Observer Bias: Analyze data by Observer to check if specific individuals report more observations or certain species.
combined_df['Observer'] = combined_df['Observer'].str.strip()

observer_counts = combined_df['Observer'].value_counts()
import matplotlib.pyplot as plt

top_obs = observer_counts.head(10)

ax = top_obs.plot(kind='bar')

plt.title("Top Observers by Number of Records")
plt.xlabel("Observer")
plt.ylabel("Number of Observations")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

count_col = 'Initial_Three_Min_Cnt'

observer_birds = combined_df.groupby('Observer')[count_col].sum().sort_values(ascending=False)

print(observer_birds.head(10))

top_obs_birds = observer_birds.head(10)

ax = top_obs_birds.plot(kind='bar')

plt.title("Top Observers by Bird Count")
plt.xlabel("Observer")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

observer_diversity = combined_df.groupby('Observer')['Scientific_Name'].nunique().sort_values(ascending=False)

print(observer_diversity.head(10))

top_obs_div = observer_diversity.head(10)

ax = top_obs_div.plot(kind='bar')

plt.title("Observer vs Species Diversity")
plt.xlabel("Observer")
plt.ylabel("Number of Unique Species")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

observer_species = combined_df.groupby(['Observer', 'Scientific_Name']).size().reset_index(name='Observations')

print(observer_species.head())

top_observers = observer_counts.head(5).index

obs_data = combined_df[combined_df['Observer'].isin(top_observers)]

pivot_obs = obs_data.pivot_table(
    index='Observer',
    columns='Scientific_Name',
    aggfunc='size',
    fill_value=0
)

print(pivot_obs.head())

#●	Visit Patterns: Evaluate the Visit column to see how repeated visits affect species count or diversity.
print(combined_df['Visit'].unique())
count_col = 'Initial_Three_Min_Cnt'

visit_activity = combined_df.groupby('Visit')[count_col].sum()

print(visit_activity)

import matplotlib.pyplot as plt

ax = visit_activity.plot(kind='line', marker='o')

plt.title("Visit vs Total Bird Count")
plt.xlabel("Visit Number")
plt.ylabel("Total Bird Count")

# Add values
for x, y in zip(visit_activity.index, visit_activity.values):
    plt.text(x, y, str(int(y)), ha='center', va='bottom')

plt.grid()
plt.tight_layout()
plt.show()

visit_diversity = combined_df.groupby('Visit')['Scientific_Name'].nunique()

print(visit_diversity)

ax = visit_diversity.plot(kind='line', marker='o')

plt.title("Visit vs Species Diversity")
plt.xlabel("Visit Number")
plt.ylabel("Number of Species")

for x, y in zip(visit_diversity.index, visit_diversity.values):
    plt.text(x, y, str(int(y)), ha='center', va='bottom')

plt.grid()
plt.tight_layout()
plt.show()

visit_avg = combined_df.groupby('Visit')[count_col].mean()

print(visit_avg)

ax = visit_avg.plot(kind='line', marker='o')

plt.title("Visit vs Average Bird Count")
plt.xlabel("Visit Number")
plt.ylabel("Avg Bird Count")

for x, y in zip(visit_avg.index, visit_avg.values):
    plt.text(x, y, str(round(y, 2)), ha='center', va='bottom')

plt.grid()
plt.tight_layout()
plt.show()

# ●	Watchlist Trends: Use the PIF_Watchlist_Status and Regional_Stewardship_Status to identify trends in species that are at risk or require conservation focus.

print(combined_df['PIF_Watchlist_Status'].unique())
print(combined_df['Regional_Stewardship_Status'].unique())

combined_df['PIF_Watchlist_Status'] = (
    combined_df['PIF_Watchlist_Status']
    .astype(str)
    .str.strip()
    .str.title()
)

combined_df['Regional_Stewardship_Status'] = (
    combined_df['Regional_Stewardship_Status']
    .astype(str)
    .str.strip()
    .str.title()
)

count_col = 'Initial_Three_Min_Cnt'

watchlist_analysis = combined_df.groupby('PIF_Watchlist_Status')[count_col].sum()

print(watchlist_analysis)

import matplotlib.pyplot as plt

ax = watchlist_analysis.plot(kind='bar')

plt.title("Bird Count by PIF Watchlist Status")
plt.xlabel("Watchlist Status")
plt.ylabel("Total Bird Count")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.show()

# Remove invalid values
clean_df = combined_df[
    (combined_df['Regional_Stewardship_Status'] != 'nan') &
    (combined_df['Regional_Stewardship_Status'] != '')
]

regional_analysis = clean_df.groupby('Regional_Stewardship_Status')[count_col].sum()

print(regional_analysis)

if not regional_analysis.empty:

    ax = regional_analysis.plot(kind='bar')

    plt.title("Bird Count by Regional Stewardship Status")
    plt.xlabel("Stewardship Status")
    plt.ylabel("Total Bird Count")

    for p in ax.patches:
        ax.annotate(
            str(int(p.get_height())),
            (p.get_x() + p.get_width() / 2, p.get_height()),
            ha='center', va='bottom'
        )

    plt.tight_layout()
    plt.show()

else:
    print("No valid Regional Stewardship data to plot")

# Get actual unique values
print(combined_df['PIF_Watchlist_Status'].unique())

# Try filtering properly
at_risk = combined_df[
    combined_df['PIF_Watchlist_Status'].isin(['Yes', 'True', '1'])
]

top_species = at_risk['Scientific_Name'].value_counts().head(10)

print(top_species)

ax = top_species.plot(kind='bar')

plt.title("Top Watchlist Species")
plt.xlabel("Scientific Name")
plt.ylabel("Observations")

for p in ax.patches:
    ax.annotate(
        str(int(p.get_height())),
        (p.get_x() + p.get_width()/2, p.get_height()),
        ha='center', va='bottom'
    )

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

if not at_risk.empty:

    top_species = at_risk['Scientific_Name'].value_counts().head(10)

    print(top_species)

    if not top_species.empty:
        ax = top_species.plot(kind='bar')

        plt.title("Top Watchlist Species")
        plt.xlabel("Scientific Name")
        plt.ylabel("Observations")

        for p in ax.patches:
            ax.annotate(
                str(int(p.get_height())),
                (p.get_x() + p.get_width()/2, p.get_height()),
                ha='center', va='bottom'
            )

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    else:
        print("No species found for watchlist")

else:
    print("No watchlist species in dataset")

    # ●	AOU Code Patterns: Study the distribution of species based on their AOU_Code to correlate with regional or national conservation priorities.
    combined_df['AOU_Code'] = combined_df['AOU_Code'].astype(str).str.strip()
    aou_counts = combined_df['AOU_Code'].value_counts()

    print(aou_counts.head(10))

    import matplotlib.pyplot as plt

    top_aou = aou_counts.head(10)

    ax = top_aou.plot(kind='bar')

    plt.title("Top 10 AOU Codes by Observations")
    plt.xlabel("AOU Code")
    plt.ylabel("Number of Observations")

    for p in ax.patches:
        ax.annotate(
            str(int(p.get_height())),
            (p.get_x() + p.get_width() / 2, p.get_height()),
            ha='center', va='bottom'
        )

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    aou_species = combined_df[['AOU_Code', 'Scientific_Name']].drop_duplicates()

    print(aou_species.head())

    count_col = 'Initial_Three_Min_Cnt'

    aou_activity = combined_df.groupby('AOU_Code')[count_col].sum().sort_values(ascending=False)

    print(aou_activity.head(10))
    top_aou_activity = aou_activity.head(10)

    ax = top_aou_activity.plot(kind='bar')

    plt.title("Top AOU Codes by Bird Count")
    plt.xlabel("AOU Code")
    plt.ylabel("Total Bird Count")

    for p in ax.patches:
        ax.annotate(
            str(int(p.get_height())),
            (p.get_x() + p.get_width() / 2, p.get_height()),
            ha='center', va='bottom'
        )

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    aou_watchlist = combined_df.groupby(['AOU_Code', 'PIF_Watchlist_Status']).size().unstack(fill_value=0)

    print(aou_watchlist.head())