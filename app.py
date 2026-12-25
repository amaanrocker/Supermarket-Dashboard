# Supermarket Sales Data Analysis Dashboard
# ------------------------------------------------
# This beginner-friendly Python project loads a sample supermarket sales CSV file,
# cleans the data, performs simple sales analysis using Pandas and NumPy,
# creates charts using Matplotlib and Seaborn, and displays everything
# in an interactive Streamlit web dashboard.

import matplotlib
# Use the non-GUI "Agg" backend so charts render safely inside Streamlit on Windows
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

# ------------------------------------------------
# 1. PAGE SETUP
# ------------------------------------------------
# Configure the browser tab title, icon, and wide page layout.
st.set_page_config(
    page_title="Supermarket Sales Data Analysis",
    page_icon="🛒",
    layout="wide",
)

# Set a clean visual style for all Seaborn and Matplotlib charts.
sns.set_theme(style="whitegrid")

# Main title and introduction
st.title("Supermarket Sales Data Analysis")
st.write(
    "A simple college-level Data Visualization dashboard built with "
    "**Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit**."
)

# Clearly inform the user that the CSV file contains realistic sample data
st.info(
    "**Note:** This project uses a realistic **sample dataset** "
    "(`data/supermarket_sales.csv`) created for learning and demonstration. "
    "It includes a few missing values, duplicate rows, and invalid entries "
    "so you can see how data cleaning works in practice."
)

# ------------------------------------------------
# 2. LOAD THE DATASET
# ------------------------------------------------
# Read the CSV file into a Pandas DataFrame (like an Excel table in Python).
DATA_FILE = "data/supermarket_sales.csv"

try:
    raw_df = pd.read_csv(DATA_FILE)
except FileNotFoundError:
    st.error(
        f"Could not find `{DATA_FILE}`. "
        "Please make sure you run Streamlit from inside the project folder."
    )
    st.stop()

# Make a copy so we keep the original raw data untouched for comparison.
df = raw_df.copy()

# ------------------------------------------------
# 3. DATA CLEANING
# ------------------------------------------------
# Save the starting row count and missing values count before cleaning.
rows_before = len(df)
missing_before = df.isnull().sum()

# Step 3a: Remove duplicate rows (exact repeated entries)
duplicate_count = int(df.duplicated().sum())
df = df.drop_duplicates()

# Step 3b: Correct data types
# Convert the 'Date' column from text to a real datetime type.
# errors='coerce' turns any unreadable date into NaT (missing) instead of crashing.
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Convert numeric columns to proper numbers (float or integer).
numeric_columns = ["Unit Price", "Quantity", "Tax 5%", "Total Sales", "Rating"]
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Step 3c: Check for and remove invalid values
# Valid rules for a supermarket sale:
#   - Date must not be missing
#   - Quantity must be greater than 0 (if present)
#   - Unit Price must be greater than 0 (if present)
#   - Rating must be between 1 and 10 (if present)
invalid_date = df["Date"].isnull()
invalid_quantity = df["Quantity"].notnull() & (df["Quantity"] <= 0)
invalid_price = df["Unit Price"].notnull() & (df["Unit Price"] <= 0)
invalid_rating = df["Rating"].notnull() & ((df["Rating"] < 1) | (df["Rating"] > 10))

invalid_date_count = int(invalid_date.sum())
invalid_quantity_count = int(invalid_quantity.sum())
invalid_price_count = int(invalid_price.sum())
invalid_rating_count = int(invalid_rating.sum())

invalid_mask = invalid_date | invalid_quantity | invalid_price | invalid_rating
invalid_rows_count = int(invalid_mask.sum())
df = df[~invalid_mask]

# Step 3d: Handle missing values
# For text (categorical) columns, fill blanks with the most common value (mode).
for col in ["City", "Payment Method"]:
    if df[col].isnull().sum() > 0:
        most_common_value = df[col].mode()[0]
        df[col] = df[col].fillna(most_common_value)

# For Rating, fill missing values with the median rating.
if df["Rating"].isnull().sum() > 0:
    median_rating = round(float(df["Rating"].median()), 1)
    df["Rating"] = df["Rating"].fillna(median_rating)

# For Unit Price, fill missing values with the median price of the dataset.
if df["Unit Price"].isnull().sum() > 0:
    median_unit_price = round(float(df["Unit Price"].median()), 2)
    df["Unit Price"] = df["Unit Price"].fillna(median_unit_price)

# If Tax 5% or Total Sales were missing, recalculate them from Unit Price and Quantity.
missing_sales_mask = df["Tax 5%"].isnull() | df["Total Sales"].isnull()
if missing_sales_mask.sum() > 0:
    subtotal = df.loc[missing_sales_mask, "Unit Price"] * df.loc[missing_sales_mask, "Quantity"]
    df.loc[missing_sales_mask, "Tax 5%"] = np.round(subtotal * 0.05, 2)
    df.loc[missing_sales_mask, "Total Sales"] = np.round(subtotal * 1.05, 2)

# Make sure Quantity is stored as a whole number (integer).
df["Quantity"] = df["Quantity"].astype(int)

# Extract Year-Month and Month Name for monthly trend analysis.
df["Month Number"] = df["Date"].dt.month
df["Month Name"] = df["Date"].dt.strftime("%b")

# Save after-cleaning counts for the Data Cleaning Report tab.
rows_after = len(df)
missing_after = df[raw_df.columns].isnull().sum()

# ------------------------------------------------
# 4. SIDEBAR FILTERS (INTERACTIVITY)
# ------------------------------------------------
st.sidebar.header("Filter Data")
st.sidebar.write("Use these filters to explore specific parts of the data:")

all_cities = sorted(df["City"].unique())
selected_cities = st.sidebar.multiselect("Select City", all_cities, default=all_cities)

all_categories = sorted(df["Product Category"].unique())
selected_categories = st.sidebar.multiselect(
    "Select Product Category", all_categories, default=all_categories
)

all_payments = sorted(df["Payment Method"].unique())
selected_payments = st.sidebar.multiselect(
    "Select Payment Method", all_payments, default=all_payments
)

# Apply the sidebar filters to create the filtered DataFrame
filtered_df = df[
    df["City"].isin(selected_cities)
    & df["Product Category"].isin(selected_categories)
    & df["Payment Method"].isin(selected_payments)
]

# Stop politely if filters leave zero rows
if filtered_df.empty:
    st.warning(
        "No sales match your selected filters. "
        "Please select at least one city, category, and payment method."
    )
    st.stop()

# ------------------------------------------------
# 5. DATA ANALYSIS (PANDAS + NUMPY)
# ------------------------------------------------
# Convert Total Sales column to a NumPy array for basic statistics
sales_values = filtered_df["Total Sales"].to_numpy()

total_sales = float(np.sum(sales_values))
average_sales = float(np.mean(sales_values))
median_sales = float(np.median(sales_values))
std_sales = float(np.std(sales_values))
min_sales = float(np.min(sales_values))
max_sales = float(np.max(sales_values))
average_rating = float(np.mean(filtered_df["Rating"].to_numpy()))
total_orders = len(filtered_df)

# Group data for key questions
category_sales = (
    filtered_df.groupby("Product Category")["Total Sales"]
    .sum()
    .sort_values(ascending=False)
)
best_category = category_sales.index[0]
best_category_sales = float(category_sales.iloc[0])

city_sales = (
    filtered_df.groupby("City")["Total Sales"]
    .sum()
    .sort_values(ascending=False)
)
top_city = city_sales.index[0]
top_city_sales = float(city_sales.iloc[0])

monthly_sales = (
    filtered_df.groupby(["Month Number", "Month Name"])["Total Sales"]
    .sum()
    .reset_index()
    .sort_values("Month Number")
)
best_month_row = monthly_sales.loc[monthly_sales["Total Sales"].idxmax()]
best_month_name = best_month_row["Month Name"]
best_month_sales = float(best_month_row["Total Sales"])

payment_sales = (
    filtered_df.groupby("Payment Method")["Total Sales"]
    .agg(Transactions="count", Total_Sales="sum", Average_Sale="mean")
    .sort_values("Total_Sales", ascending=False)
)
top_payment = payment_sales.index[0]

# ------------------------------------------------
# 6. KEY METRICS (TOP KPI CARDS)
# ------------------------------------------------
st.subheader("Key Sales Summary")
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Average Sale", f"${average_sales:,.2f}")
col3.metric("Best-Selling Category", best_category, f"${best_category_sales:,.0f}")
col4.metric("Total Orders / Avg Rating", f"{total_orders} orders", f"{average_rating:.1f} / 10")

# ------------------------------------------------
# 7. DASHBOARD TABS
# ------------------------------------------------
tab_charts, tab_cleaning, tab_data = st.tabs(
    ["Charts & Insights", "Data Cleaning Report", "Dataset Preview"]
)

# ==================== TAB 1: CHARTS & INSIGHTS ====================
with tab_charts:
    st.markdown("### 1. Sales Comparisons (Bar Charts)")
    row1_col1, row1_col2 = st.columns(2)

    # Chart 1: Bar Chart - Sales by Product Category
    with row1_col1:
        fig1, ax1 = plt.subplots(figsize=(6.5, 4.2))
        sns.barplot(
            x=category_sales.values,
            y=category_sales.index,
            hue=category_sales.index,
            palette="Blues_r",
            legend=False,
            ax=ax1,
        )
        ax1.set_title("Total Sales by Product Category", fontsize=12, fontweight="bold")
        ax1.set_xlabel("Total Sales ($)")
        ax1.set_ylabel("Product Category")
        # Add dollar labels at the end of each bar
        for index, value in enumerate(category_sales.values):
            ax1.text(value + (category_sales.max() * 0.015), index, f"${value:,.0f}", va="center", fontsize=9)
        ax1.set_xlim(0, category_sales.max() * 1.18)
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # Chart 2: Bar Chart - Sales by City
    with row1_col2:
        fig2, ax2 = plt.subplots(figsize=(6.5, 4.2))
        sns.barplot(
            x=city_sales.index,
            y=city_sales.values,
            hue=city_sales.index,
            palette="Greens_r",
            legend=False,
            ax=ax2,
        )
        ax2.set_title("Total Sales by City", fontsize=12, fontweight="bold")
        ax2.set_xlabel("City")
        ax2.set_ylabel("Total Sales ($)")
        # Add dollar labels on top of each bar
        for index, value in enumerate(city_sales.values):
            ax2.text(index, value + (city_sales.max() * 0.02), f"${value:,.0f}", ha="center", fontsize=9)
        ax2.set_ylim(0, city_sales.max() * 1.15)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    st.markdown("### 2. Payment Methods & Monthly Trends")
    row2_col1, row2_col2 = st.columns(2)

    # Chart 3: Pie Chart - Sales Share by Payment Method
    with row2_col1:
        fig3, ax3 = plt.subplots(figsize=(6.2, 4.2))
        colors = sns.color_palette("pastel", n_colors=len(payment_sales))
        ax3.pie(
            payment_sales["Total_Sales"],
            labels=payment_sales.index,
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        )
        ax3.set_title("Sales Share by Payment Method", fontsize=12, fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

    # Chart 4: Line Chart - Monthly Sales Trends
    with row2_col2:
        fig4, ax4 = plt.subplots(figsize=(6.5, 4.2))
        ax4.plot(
            monthly_sales["Month Name"],
            monthly_sales["Total Sales"],
            marker="o",
            linewidth=2.5,
            color="#2E86AB",
        )
        ax4.fill_between(
            monthly_sales["Month Name"],
            monthly_sales["Total Sales"],
            color="#2E86AB",
            alpha=0.12,
        )
        ax4.set_title("Monthly Sales Trend (2025)", fontsize=12, fontweight="bold")
        ax4.set_xlabel("Month")
        ax4.set_ylabel("Total Sales ($)")
        ax4.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close(fig4)

    st.markdown("### 3. Sales Distribution & Correlation")
    row3_col1, row3_col2 = st.columns(2)

    # Chart 5: Histogram - Distribution of Total Sales
    with row3_col1:
        fig5, ax5 = plt.subplots(figsize=(6.5, 4.2))
        sns.histplot(
            filtered_df["Total Sales"],
            bins=20,
            kde=True,
            color="#F18F01",
            ax=ax5,
        )
        # Draw a vertical dashed line to mark the average sale
        ax5.axvline(
            average_sales,
            color="#C73E1D",
            linestyle="--",
            linewidth=2,
            label=f"Average: ${average_sales:,.2f}",
        )
        ax5.set_title("Distribution of Total Sales per Order", fontsize=12, fontweight="bold")
        ax5.set_xlabel("Total Sales ($)")
        ax5.set_ylabel("Number of Orders")
        ax5.legend()
        plt.tight_layout()
        st.pyplot(fig5)
        plt.close(fig5)

    # Chart 6: Correlation Heatmap
    with row3_col2:
        fig6, ax6 = plt.subplots(figsize=(6.5, 4.2))
        correlation_cols = ["Unit Price", "Quantity", "Tax 5%", "Total Sales", "Rating"]
        corr_matrix = filtered_df[correlation_cols].corr()
        sns.heatmap(
            corr_matrix,
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            vmin=-1,
            vmax=1,
            linewidths=0.5,
            ax=ax6,
        )
        ax6.set_title("Correlation Heatmap of Numeric Features", fontsize=12, fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig6)
        plt.close(fig6)

    # Payment Method Table & Quick Insights
    st.markdown("### 4. Payment Method Analysis & Key Insights")
    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        payment_display = payment_sales.copy()
        payment_display["Total_Sales"] = payment_display["Total_Sales"].map("${:,.2f}".format)
        payment_display["Average_Sale"] = payment_display["Average_Sale"].map("${:,.2f}".format)
        payment_display.columns = ["Number of Orders", "Total Sales", "Average Sale"]
        st.dataframe(payment_display, width="stretch")

    with insight_col2:
        st.markdown(
            f"""
            - **Best-selling category:** `{best_category}` (`${best_category_sales:,.2f}`)
            - **Top-performing city:** `{top_city}` (`${top_city_sales:,.2f}`)
            - **Highest sales month:** `{best_month_name}` (`${best_month_sales:,.2f}`)
            - **Most revenue by payment method:** `{top_payment}`
            - **NumPy sales summary:** Median `${median_sales:,.2f}`, Std Dev `${std_sales:,.2f}`, Min `${min_sales:,.2f}`, Max `${max_sales:,.2f}`
            """
        )

# ==================== TAB 2: DATA CLEANING REPORT ====================
with tab_cleaning:
    st.subheader("Data Cleaning Summary")
    st.write("Here is what our Python script checked and fixed automatically:")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows Before Cleaning", rows_before)
    c2.metric("Duplicate Rows Removed", duplicate_count)
    c3.metric("Invalid Rows Removed", invalid_rows_count)
    c4.metric("Rows After Cleaning", rows_after)

    st.markdown("#### Invalid Values Found and Removed")
    invalid_summary = pd.DataFrame(
        {
            "Check Performed": [
                "Missing or unreadable dates",
                "Quantity <= 0",
                "Unit Price <= 0",
                "Rating outside 1 to 10",
            ],
            "Rows Flagged": [
                invalid_date_count,
                invalid_quantity_count,
                invalid_price_count,
                invalid_rating_count,
            ],
        }
    )
    st.dataframe(invalid_summary, width="stretch", hide_index=True)

    st.markdown("#### Missing Values: Before vs After Cleaning")
    missing_summary = pd.DataFrame(
        {
            "Column": raw_df.columns,
            "Missing Before": missing_before.values,
            "Missing After": missing_after.values,
        }
    )
    st.dataframe(missing_summary, width="stretch", hide_index=True)

    st.markdown("#### Column Data Types After Cleaning")
    dtype_summary = pd.DataFrame(
        {
            "Column": df.columns,
            "Data Type": [str(dtype) for dtype in df.dtypes],
        }
    )
    st.dataframe(dtype_summary, width="stretch", hide_index=True)

# ==================== TAB 3: DATASET PREVIEW ====================
with tab_data:
    st.subheader("Cleaned & Filtered Dataset")
    st.write(f"Showing **{len(filtered_df)}** cleaned transactions matching your sidebar filters.")
    st.dataframe(filtered_df.head(50), width="stretch", hide_index=True)

    st.subheader("Statistical Summary (`describe()`)")
    st.dataframe(
        filtered_df[["Unit Price", "Quantity", "Tax 5%", "Total Sales", "Rating"]].describe().round(2),
        width="stretch",
    )
