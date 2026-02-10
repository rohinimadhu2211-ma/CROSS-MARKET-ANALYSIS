📊 Cross Market Analysis – Streamlit Dashboard
📌 Project Overview
The Cross Market Analysis Dashboard is a Streamlit-based web application designed to analyze and compare multiple financial markets in one place.
This project brings together Cryptocurrency, Stock Market, and Oil Price data to provide meaningful insights, comparisons, and trends.
The application allows users to:
View market summaries
Run analytical SQL queries
Compare assets across markets
Analyze daily price trends interactively
🎯 Objectives
Analyze Bitcoin, Ethereum, and other cryptocurrencies
Compare crypto prices with Stock indices (S&P 500, NIFTY, NASDAQ)
Analyze Oil prices alongside crypto and stocks
Perform cross-market correlation analysis
Provide an interactive and user-friendly dashboard
🛠️ Technologies Used
🔹 Programming & Frameworks
Python
Streamlit – Web application framework
Pandas – Data analysis and manipulation
🔹 Database
MySQL (or compatible SQL database)
SQL queries for analytics and joins
🔹 Visualization
Streamlit built-in charts
Line charts for daily price trends
Metrics and tables for summary insights
📄 Application Pages
🟢 Page 1: Market Overview
Select date range
Displays:
Bitcoin average price
Oil average price
NIFTY average
S&P 500 average
Daily market snapshot table
Forward-filled missing values for continuity
🟡 Page 2: SQL Query Runner
Predefined analytical SQL queries
Covers:
Crypto analysis
Oil price analysis
Stock market analysis
Cross-market joins
Displays query results in tabular format
Calculates daily percentage change correlation when applicable
🔵 Page 3: Top Crypto Analysis
User can select cryptocurrencies (Top coins)
Date range filter
Displays:
Daily price trend (Line chart)
Daily price table
Helps analyze individual crypto performance over time
🔍 Key Features
Cross-market comparison (Crypto vs Stocks vs Oil)
Daily % change correlation analysis
Interactive filters (date & asset selection)
Clean and responsive Streamlit UI
SQL-based analytics for real-world datasets
