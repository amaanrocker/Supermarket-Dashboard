# Supermarket Sales Data Analysis

A simple, beginner-friendly college-level **Data Visualization** project built with Python. It loads a sample supermarket sales CSV dataset, cleans the data, runs basic sales analysis, creates charts, and displays everything inside an interactive Streamlit dashboard.

> **Note about the dataset:** `data/supermarket_sales.csv` is a **realistic sample dataset** (608 rows, including 600 base sales across 2025 plus a few intentional duplicate, missing, and invalid rows). It was created for learning and demonstration so that every data cleaning step visibly works.

## Features

- **Data Cleaning (`Pandas` + `NumPy`)**
  - Checks missing values before and after cleaning
  - Removes duplicate rows
  - Converts `Date` to datetime and numeric columns to numbers
  - Checks and removes invalid values (`Quantity <= 0`, `Unit Price <= 0`, `Rating` outside `1–10`)
  - Handles missing values using mode (text), median (`Rating`, `Unit Price`), and recalculates missing `Tax 5%` and `Total Sales`
- **Data Analysis**
  - Total sales and average sales
  - Best-selling product category
  - Sales by city
  - Monthly sales trends (Jan–Dec 2025)
  - Payment method analysis
  - NumPy summary statistics (mean, median, standard deviation, min, max)
- **Visualizations (`Matplotlib` + `Seaborn`)**
  1. Bar chart: Total Sales by Product Category
  2. Bar chart: Total Sales by City
  3. Pie chart: Sales Share by Payment Method
  4. Line chart: Monthly Sales Trend
  5. Histogram: Distribution of Total Sales per Order
  6. Correlation heatmap of numeric columns
- **Interactive Dashboard (`Streamlit`)**
  - Sidebar filters for City, Product Category, and Payment Method
  - Clean KPI cards at the top
  - Three tabs: **Charts & Insights**, **Data Cleaning Report**, and **Dataset Preview**

## Project Structure

```text
Supermarket/
├── app.py                     # Main Streamlit dashboard and analysis code
├── data/
│   └── supermarket_sales.csv  # Sample supermarket sales dataset
├── requirements.txt           # Required Python libraries
├── README.md                  # Project overview and run instructions
└── .gitignore                 # Files ignored by Git
```

## How to Run on Your Computer (Step-by-Step)

1. **Check that Python is installed**  
   Open Command Prompt or PowerShell and run:
   ```powershell
   python --version
   ```
   (Python 3.9 or higher is recommended.)

2. **Open this project folder in your terminal**
   ```powershell
   cd "C:\Users\mohda\OneDrive\Desktop\Supermarket"
   ```

3. **Install the required libraries**
   ```powershell
   pip install -r requirements.txt
   ```
   *(Optional)* If you prefer using a virtual environment first:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Start the Streamlit dashboard**
   ```powershell
   streamlit run app.py
   ```

5. **View the app**  
   Your browser will automatically open `http://localhost:8501`. Use the filters on the left sidebar to explore the data, and press `Ctrl + C` in the terminal whenever you want to stop the app.
