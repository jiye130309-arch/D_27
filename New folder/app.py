import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# Page Configuration

st.set_page_config(page_title="Singapore HDB Rental Dashboard", layout="wide")
st.title("🏠 Singapore HDB Rental Dashboard")

# Load & Clean Data 

@st.cache_data
def load_data():
    median_df = pd.read_csv("MedianRentByTownAndFlatType.csv")
    
    # Convert to numeric
    median_df["median_rent"] = pd.to_numeric(median_df["median_rent"], errors="coerce")
    
    # Drop missing rent values
    median_df = median_df.dropna(subset=["median_rent"])
    median_df = median_df.dropna(subset=["town", "flat_type", "quarter"])
    
    # Extract year
    median_df["year"] = median_df["quarter"].astype(str).str[:4]
    median_df["year"] = pd.to_numeric(median_df["year"], errors="coerce")
    median_df = median_df.dropna(subset=["year"])
    median_df["year"] = median_df["year"].astype(int)
    
    return median_df

plot_df = load_data()


# Sidebar Filters

st.sidebar.header("🔍 Filters")

# Select towns
all_towns = sorted(plot_df["town"].unique())
selected_towns = st.sidebar.multiselect("Select Town(s)", all_towns, default=all_towns[:5])

# Select flat types
all_flat = sorted(plot_df["flat_type"].unique())
selected_flat = st.sidebar.multiselect("Select Flat Type(s)", all_flat, default=all_flat)

# Filter the dataframe
filtered_df = plot_df[
    (plot_df["town"].isin(selected_towns)) &
    (plot_df["flat_type"].isin(selected_flat))
]


# Key Metrics

col1, col2, col3 = st.columns(3)
avg_rent = filtered_df["median_rent"].mean()
max_rent = filtered_df["median_rent"].max()
min_rent = filtered_df["median_rent"].min()

col1.metric("📊 Average Rent", f"${avg_rent:.2f}")
col2.metric("📈 Highest Rent", f"${max_rent:.2f}")
col3.metric("📉 Lowest Rent", f"${min_rent:.2f}")


# Chart 1: Overall Rental Trends by Year

st.subheader("📈 Singapore HDB Rental Trends by Year")
yearly_rent = filtered_df.groupby("year")["median_rent"].mean().reset_index()

fig1, ax1 = plt.subplots(figsize=(12,5))
sns.lineplot(data=yearly_rent, x="year", y="median_rent", marker="o", ax=ax1)
ax1.set_title("Singapore HDB Rental Trends by Year")
ax1.set_xlabel("Year")
ax1.set_ylabel("Average Median Rent (SGD)")
st.pyplot(fig1)


# Chart 2: Rental Trends by Flat Type

st.subheader("📈 HDB Rental Trends by Flat Type")
flat_year = filtered_df.groupby(["year", "flat_type"])["median_rent"].mean().reset_index()

fig2, ax2 = plt.subplots(figsize=(12,7))
sns.lineplot(data=flat_year, x="year", y="median_rent", hue="flat_type", marker="o", ax=ax2)
ax2.set_title("HDB Rental Trends by Flat Type")
ax2.set_xlabel("Year")
ax2.set_ylabel("Average Median Rent (SGD)")
st.pyplot(fig2)


# Chart 3: Average Rent by Town

st.subheader("📊 Average HDB Rent by Town")
town_rent = filtered_df.groupby("town")["median_rent"].mean().reset_index().sort_values("median_rent", ascending=False)

fig3, ax3 = plt.subplots(figsize=(12,8))
sns.barplot(data=town_rent, x="median_rent", y="town", ax=ax3)
ax3.set_title("Average HDB Rent by Town")
ax3.set_xlabel("Average Median Rent (SGD)")
ax3.set_ylabel("Town")
st.pyplot(fig3)


# Chart 4: Rental Growth

st.subheader("📊 Top Towns with Highest Rental Growth")
town_yearly_rent = filtered_df.groupby(["town", "year"])["median_rent"].mean().reset_index()
first_rent = town_yearly_rent.groupby("town")["median_rent"].first()
last_rent = town_yearly_rent.groupby("town")["median_rent"].last()
rent_growth = ((last_rent - first_rent) / first_rent) * 100
rent_growth = rent_growth.sort_values(ascending=False).reset_index(name="rental_growth_percent")
top_10_growth = rent_growth.head(10)

fig4, ax4 = plt.subplots(figsize=(10,6))
sns.barplot(data=top_10_growth, x="rental_growth_percent", y="town", ax=ax4)
ax4.set_title("Top 10 Towns with Highest Rental Growth")
ax4.set_xlabel("Rental Growth (%)")
ax4.set_ylabel("Town")
st.pyplot(fig4)


# Raw Data Table

st.subheader("📋 Raw Filtered Data")
st.dataframe(filtered_df, use_container_width=True)
