import streamlit as st
import pandas as pd
from db import get_connection

# ---- PAGE CONFIG ----
st.set_page_config(page_title="Cross Market Dashboard", layout="wide")

# ---- DB CONNECTION ----
conn = get_connection()
cursor = conn.cursor()

# ---- SIDEBAR ----
page = st.sidebar.selectbox(
    "Select Page",
    ["Market Overview", "SQL Query Runner", "Top Crypto Analysis"]
)

# =====================================================
# PAGE 1 : MARKET OVERVIEW
# =====================================================
if page == "Market Overview":
    st.title("📊 Market Overview")

    col1, col2 = st.columns(2)
    start_date = col1.date_input("Start Date", pd.to_datetime("2020-01-01"))
    end_date = col2.date_input("End Date", pd.to_datetime("today"))

    if start_date > end_date:
        st.error("Start date must be before end date")
        st.stop()

    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    # Master date range
    date_df = pd.DataFrame({"date": pd.date_range(start=start_str, end=end_str)})

    def fetch_df(query, cols):
        cursor.execute(query)
        return pd.DataFrame(cursor.fetchall(), columns=cols)

    btc_df = fetch_df(
        f"""
        SELECT date, price_usd
        FROM crypto_prices
        WHERE coin_id='bitcoin'
        AND date BETWEEN '{start_str}' AND '{end_str}'
        """,
        ["date", "bitcoin"]
    )

    oil_df = fetch_df(
        f"""
        SELECT date, price_usd
        FROM oil_prices
        WHERE date BETWEEN '{start_str}' AND '{end_str}'
        """,
        ["date", "oil"]
    )

    nifty_df = fetch_df(
        f"""
        SELECT date, close
        FROM stock_prices
        WHERE ticker='^NSEI'
        AND date BETWEEN '{start_str}' AND '{end_str}'
        """,
        ["date", "nifty"]
    )

    sp500_df = fetch_df(
        f"""
        SELECT date, close
        FROM stock_prices
        WHERE ticker='^GSPC'
        AND date BETWEEN '{start_str}' AND '{end_str}'
        """,
        ["date", "sp500"]
    )

    for df_ in [date_df, btc_df, oil_df, nifty_df, sp500_df]:
        df_["date"] = pd.to_datetime(df_["date"])

    df = date_df.merge(btc_df, on="date", how="left") \
                .merge(oil_df, on="date", how="left") \
                .merge(nifty_df, on="date", how="left") \
                .merge(sp500_df, on="date", how="left")

    df[["bitcoin", "oil", "nifty", "sp500"]] = df[["bitcoin", "oil", "nifty", "sp500"]].ffill().bfill().round(2)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Bitcoin Avg ($)", round(df["bitcoin"].mean(), 2))
    c2.metric("Oil Avg ($)", round(df["oil"].mean(), 2))
    c3.metric("NIFTY Avg", round(df["nifty"].mean(), 2))
    c4.metric("S&P 500 Avg", round(df["sp500"].mean(), 2))

    st.subheader("📅 Daily Market Snapshot")
    st.dataframe(df, use_container_width=True)

# =====================================================
# PAGE 2 : SQL QUERY RUNNER
# =====================================================
elif page == "SQL Query Runner":
    st.title("🧮 SQL Query Runner")
    st.write("Run predefined SQL analytics queries")

   
   
    # -------------------- QUERIES --------------------
    queries = {

"1. Top 3 cryptocurrencies by max price": """
SELECT coin_id, MAX(price_usd)  AS max_price
FROM crypto_prices
WHERE date BETWEEN '2025-01-01' AND '2026-01-01'
GROUP BY coin_id
ORDER BY max_price DESC
LIMIT 3;""",

"2. Coins with price above $100": """
SELECT DISTINCT coin_id
FROM crypto_prices
WHERE price_usd > 100;
""",

"3. Coins with price increase in last 30 days": """
SELECT c.coin_id, c.price_usd AS current_price, p.price_usd AS price_past
FROM crypto_prices c
JOIN crypto_prices p 
  ON c.coin_id = p.coin_id
WHERE c.date = (SELECT MAX(date) FROM crypto_prices)
  AND p.date = (SELECT MAX(date) FROM crypto_prices WHERE coin_id = c.coin_id)
ORDER BY c.price_usd DESC;
""",

"4. Avg Bitcoin price last 90 days": """
SELECT ROUND(AVG(price_usd), 2) AS avg_bitcoin_price
FROM crypto_prices
WHERE coin_id='bitcoin'
AND date >= DATE_SUB((SELECT MAX(date) FROM crypto_prices), INTERVAL 90 DAY);
""",

"5. Most recent date in crypto_prices": """
SELECT coin_id, date, price_usd
FROM crypto_prices
WHERE date = (SELECT MAX(date) FROM crypto_prices)
ORDER BY coin_id;
""",

    "6. Highest Bitcoin price (last 365 days)": """
    SELECT MAX(price_usd) AS highest_price
    FROM crypto_prices
    WHERE coin_id='bitcoin'
    AND date >= CURDATE() - INTERVAL 365 DAY;
    """,

    "7. Avg daily Ethereum price (last 1 year)": """
    SELECT ROUND(AVG(price_usd),2) AS avg_eth_price
    FROM crypto_prices
    WHERE coin_id='ethereum'
    AND date >= CURDATE() - INTERVAL 365 DAY;
    """,

    "8. Bitcoin daily prices – March 2025": """
    SELECT date, price_usd
    FROM crypto_prices
    WHERE coin_id = 'bitcoin'
    AND date BETWEEN '2025-03-01' AND '2025-03-31'
    ORDER BY date;
    """,

    "9. Coin with highest avg price (1 year)": """
    SELECT coin_id, ROUND(AVG(price_usd),2) AS avg_price
    FROM crypto_prices
    WHERE date >= CURDATE() - INTERVAL 365 DAY
    GROUP BY coin_id
    ORDER BY avg_price DESC
    LIMIT 1;
    """,

    "10. Bitcoin % change (Sep 2024 → Sep 2025)": """
    SELECT ((MAX(price_usd) - MIN(price_usd)) / MIN(price_usd)) * 100 AS percent_change
    FROM crypto_prices
    WHERE coin_id='bitcoin'
    AND date BETWEEN '2024-09-01' AND '2025-09-30';
    """,

    "11. Highest oil price (last 5 years)": """
    SELECT MAX(price_usd) AS max_oil
    FROM oil_prices
    WHERE date >= CURDATE() - INTERVAL 5 YEAR;
    """,

    "12. Avg oil price per year": """
    SELECT YEAR(date) AS year, ROUND(AVG(price_usd),2) AS avg_price
    FROM oil_prices
    GROUP BY YEAR(date);
    """,

    "13. Top 10 highest oil prices": """
    SELECT date, price_usd
    FROM oil_prices
    ORDER BY price_usd DESC
    LIMIT 10;
    """,

    "14. Lowest oil price (last 10 years)": """
    SELECT MIN(price_usd) AS min_oil
    FROM oil_prices
    WHERE date >= CURDATE() - INTERVAL 10 YEAR;
    """,

    "15. Oil price volatility per year": """
    SELECT YEAR(date) AS year, (MAX(price_usd) - MIN(price_usd)) AS volatility
    FROM oil_prices
    GROUP BY YEAR(date);
    """,

    "16. All prices for a given stock ticker": """
    SELECT *
    FROM stock_prices
    WHERE ticker='^GSPC';
    """,

    "17. Highest closing price – NASDAQ": """
    SELECT MAX(close) AS highest_close
    FROM stock_prices
    WHERE ticker='^IXIC';
    """,

    "18. Top 5 S&P 500 high-low difference days": """
    SELECT date, high, low, ROUND(high - low, 2) AS price_difference
    FROM stock_prices
    WHERE ticker = '^GSPC'
    AND high IS NOT NULL AND low IS NOT NULL
    ORDER BY price_difference DESC
    LIMIT 5;
    """,

    "19. Monthly avg closing price per ticker": """
    SELECT ticker, YEAR(date) AS year, MONTH(date) AS month, ROUND(AVG(close),2) AS avg_close
    FROM stock_prices
    GROUP BY ticker, year, month;
    """,

    "20. Avg NSEI trading volume (2024)": """
    SELECT ROUND(AVG(volume),2) AS avg_volume
    FROM stock_prices
    WHERE ticker='^NSEI'
    AND YEAR(date)=2024;
    """,

       "21. Bitcoin vs S&P 500 daily % change correlation)": """
       SELECT
           c.date,
           c.price_usd AS bitcoin,
           s.close AS sp500
       FROM crypto_prices c
       Join stock_prices s ON c.date=s.date
       WHERE c.coin_id='bitcoin' and s.ticker='^GSPC'
       ORDER BY c.date;
       """,

    "22. Bitcoin vs S&P 500 (same dates)": """
    SELECT c.date, c.price_usd AS bitcoin, s.close AS sp500
    FROM crypto_prices c
    JOIN stock_prices s ON c.date=s.date
    WHERE s.ticker='^GSPC'
    AND c.coin_id='bitcoin';
    """,

    "23. Ethereum vs NASDAQ (2025)": """
    SELECT c.date, c.price_usd AS eth, s.close AS nasdaq
    FROM crypto_prices c
    JOIN stock_prices s ON c.date=s.date
    WHERE c.coin_id='ethereum'
    AND s.ticker='^IXIC'
    AND YEAR(c.date)=2025;
    """,

    "24. Bitcoin vs S&P 500 prices": """
    SELECT s.date, s.close AS sp500_close, 
    (SELECT c.price_usd FROM crypto_prices c WHERE c.coin_id='bitcoin' AND DATE(c.date)=s.date LIMIT 1) AS bitcoin_price
    FROM stock_prices s
    WHERE s.ticker='^GSPC'
    ORDER BY s.date DESC
    LIMIT 100;
    """,

    "25. Top 3 crypto vs NIFTY": """
    SELECT c.date, c.coin_id, c.price_usd, s.close AS nifty
    FROM crypto_prices c
    JOIN stock_prices s ON c.date=s.date
    WHERE c.coin_id IN ('bitcoin','ethereum','tether')
    AND s.ticker='^NSEI';
    """,

    "26. S&P 500 vs Oil prices": """
    SELECT s.date, s.close AS sp500, o.price_usd AS oil
    FROM stock_prices s
    JOIN oil_prices o ON s.date=o.date
    WHERE s.ticker='^GSPC';
    """,

    "27. Bitcoin vs Ethereum Average monthly prices": """
    SELECT coin_id, date,price_usd
    from crypto_prices
    where coin_id='bitcoin'
    order by date
    limit 1000;
    """,

    "28. NASDAQ vs Ethereum": """
    SELECT s.date, s.close AS nasdaq, c.price_usd AS ethereum
    FROM stock_prices s
    JOIN crypto_prices c ON s.date=c.date
    WHERE s.ticker='^IXIC'
    AND c.coin_id='ethereum';
    """,

    "29. Top 3 cryptos with stocks (2025)": """
    SELECT c.date, c.coin_id, c.price_usd, s.close
    FROM crypto_prices c
    JOIN stock_prices s ON c.date=s.date
    WHERE c.coin_id IN ('bitcoin','ethereum','tether')
    AND YEAR(c.date)=2025;
    """,

    "30. Multi-join: Bitcoin + Oil + S&P 500": """
    SELECT
    c.date,
    c.price_usd AS bitcoin,
    (
        SELECT o.price_usd
        FROM oil_prices o
        WHERE o.date <= c.date
        ORDER BY o.date DESC
        LIMIT 1
    ) AS oil,
    (
        SELECT s.close
        FROM stock_prices s
        WHERE s.date = c.date AND s.ticker = '^GSPC'
    ) AS sp500
FROM crypto_prices c
WHERE c.coin_id = 'bitcoin'
ORDER BY c.date;
    """
    }

    selected_query = st.selectbox("📌 Select a Query", list(queries.keys()))

    if st.button("▶ Run Query"):
        try:
            df = pd.read_sql(queries[selected_query], conn)

            # Fill missing values
            if 'bitcoin' in df.columns:
                df['bitcoin'] = df['bitcoin'].ffill().bfill()
            if 'sp500' in df.columns:
                df['sp500'] = df['sp500'].ffill().bfill()
            if 'nifty' in df.columns:
                df['nifty']=df['nifty'].ffill().bfill()
            if 'oil' in df.columns:
                df['oil'] = df['oil'].ffill().bfill()

            # Calculate daily % change for correlation queries
            if 'bitcoin' in df.columns:
                for col in ['nifty', 'sp500']:
                    if col in df.columns:
                        df[f'{col}_pct_change'] = df[col].pct_change().fillna(0) * 100
                if 'nifty' in df.columns:
                    corr = df['bitcoin'].pct_change().corr(df['nifty_pct_change'])
                    st.metric("Bitcoin vs NIFTY % Change Correlation", round(corr, 4))
                if 'sp500' in df.columns:
                    corr = df['bitcoin'].pct_change().corr(df['sp500_pct_change'])
                    st.metric("Bitcoin vs S&P 500 % Change Correlation", round(corr, 4))

            st.dataframe(df, use_container_width=True)

        except Exception as e:
            st.error("❌ Error executing query")
            st.exception(e)

# =====================================================
# PAGE 3 : TOP 3 CRYPTO ANALYSIS
# =====================================================
elif page == "Top Crypto Analysis":

    # Page title
    st.title("🚀 Page 3 : Top 3 Crypto Analysis")

    # Short description
    st.write(
        "Analyze daily price trends of top cryptocurrencies "
        "for a selected time period."
    )

    # -------------------------------------------------
    # Step 1: Top cryptocurrencies list
    # -------------------------------------------------
    TOP_COINS = ["bitcoin", "ethereum", "tether",]

    # Dropdown to select cryptocurrency
    selected_coin = st.selectbox(
        "🪙 Select Cryptocurrency",
        TOP_COINS
    )

    # -------------------------------------------------
    # Step 2: Date filter
    # -------------------------------------------------
    col1, col2 = st.columns(2)

    start_date = col1.date_input(
        "Start Date",
        pd.to_datetime("2024-01-01")
    )

    end_date = col2.date_input(
        "End Date",
        pd.to_datetime("today")
    )

    # Validate date range
    if start_date > end_date:
        st.error("❌ Start date must be before End date")
        st.stop()

    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    # -------------------------------------------------
    # Step 3: SQL query to fetch daily prices
    # -------------------------------------------------
    query = f"""
        SELECT 
            date,
            price_usd
        FROM crypto_prices
        WHERE coin_id = '{selected_coin}'
        AND date BETWEEN '{start_str}' AND '{end_str}'
        ORDER BY date;
    """

    df = pd.read_sql(query, conn)

    # If no data found
    if df.empty:
        st.warning("⚠ No data available for this selection")
        st.stop()

    # -------------------------------------------------
    # Step 4: Data cleaning
    # -------------------------------------------------
    df["date"] = pd.to_datetime(df["date"])
    df["price_usd"] = df["price_usd"].astype(float)

    # -------------------------------------------------
    # Step 5: Daily price trend (line chart)
    # -------------------------------------------------
    st.subheader(
        f"📈 Daily Price Trend – {selected_coin.capitalize()}"
    )

    st.line_chart(
        df.set_index("date")["price_usd"]
    )

    # -------------------------------------------------
    # Step 6: Daily price table
    # -------------------------------------------------
    st.subheader("📋 Daily Price Data")

    st.dataframe(
        df,
        use_container_width=True
    )