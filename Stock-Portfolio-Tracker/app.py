
import streamlit as st
import pandas as pd
import yfinance as yf
import os
import csv
from datetime import datetime

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Stock Portfolio Tracker",
    page_icon="📈",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_FILE = os.path.join(BASE_DIR, "constituents.csv")
REPORT_FILE = os.path.join(BASE_DIR, "portfolio_summary.csv")

# ==========================================
# CUSTOM WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] {
        background-color: #111C30;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 0;
    }

    .subtitle {
        color: #94A3B8;
        font-size: 14px;
        margin-top: 5px;
    }

    div[data-testid="stMetric"] {
        background-color: #17263D;
        border: 1px solid #263B59;
        padding: 20px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #A9BBD1;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #FFFFFF;
        margin-top: 20px;
    }

    .stButton button {
        background-color: #2563EB;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: 600;
    }

    .stButton button:hover {
        background-color: #1D4ED8;
        color: white;
    }

    hr {
        border-color: #263B59;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD STOCK DATASET
# ==========================================

@st.cache_data
def load_stocks():
    if not os.path.exists(DATASET_FILE):
        return pd.DataFrame()

    df = pd.read_csv(DATASET_FILE, encoding="utf-8-sig")

    required = {"Symbol", "Security"}

    if not required.issubset(df.columns):
        return pd.DataFrame()

    df = df.dropna(subset=["Symbol", "Security"])
    df["Symbol"] = df["Symbol"].astype(str).str.strip().str.upper()
    df["Security"] = df["Security"].astype(str).str.strip()

    return df.drop_duplicates(subset=["Symbol"])


# ==========================================
# GET STOCK MARKET PRICE
# ==========================================

@st.cache_data(ttl=300)
def get_stock_price(symbol):

    try:
        yahoo_symbol = symbol.replace(".", "-")

        stock = yf.Ticker(yahoo_symbol)
        history = stock.history(period="5d")

        if history.empty:
            return None

        closing_prices = history["Close"].dropna()

        if closing_prices.empty:
            return None

        return float(closing_prices.iloc[-1])

    except Exception:
        return None


# ==========================================
# SESSION STATE
# ==========================================

if "portfolio" not in st.session_state:
    st.session_state.portfolio = {}


# ==========================================
# LOAD DATA
# ==========================================

stocks_df = load_stocks()

if stocks_df.empty:
    st.error(
        "Stock dataset could not be loaded. "
        "Please check your constituents.csv file."
    )
    st.stop()

stock_options = stocks_df["Symbol"].tolist()

company_names = dict(
    zip(stocks_df["Symbol"], stocks_df["Security"])
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 📊 FinTrack")
    st.caption("Stock Portfolio Management")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Add Stocks",
            "My Holdings",
            "Reports"
        ]
    )

    st.divider()

    st.markdown("### 📌 Dataset Information")
    st.metric("Available Stocks", len(stocks_df))
    st.metric("Portfolio Holdings", len(st.session_state.portfolio))

    st.divider()

    st.caption("FinTrack | Python Internship Project")


# ==========================================
# CALCULATE PORTFOLIO
# ==========================================

def calculate_portfolio():

    records = []

    for symbol, details in st.session_state.portfolio.items():

        current_price = get_stock_price(symbol)

        if current_price is None:
            continue

        buy_price = details["buy_price"]
        quantity = details["quantity"]

        invested = buy_price * quantity
        current_value = current_price * quantity

        profit_loss = current_value - invested

        return_percent = (
            (profit_loss / invested) * 100
            if invested else 0
        )

        records.append({
            "Symbol": symbol,
            "Company": details["company"],
            "Quantity": quantity,
            "Buy Price": buy_price,
            "Current Price": current_price,
            "Invested Amount": invested,
            "Current Value": current_value,
            "Profit/Loss": profit_loss,
            "Return (%)": return_percent
        })

    return pd.DataFrame(records)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<p class="main-title">📈 Stock Portfolio Tracker</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Monitor your investments. '
    'Analyze performance. Track your financial portfolio.</p>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# DASHBOARD PAGE
# ==========================================

if page == "Dashboard":

    st.markdown("### Overview")

    if not st.session_state.portfolio:

        st.info(
            "Your portfolio is empty. "
            "Go to Add Stocks to start building your portfolio."
        )

        st.markdown("### Get started")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("#### 🔍 Search")
            st.write("Find stocks from the available dataset.")

        with col2:
            st.markdown("#### ➕ Add")
            st.write("Enter your purchase price and quantity.")

        with col3:
            st.markdown("#### 📊 Track")
            st.write("Monitor your portfolio performance.")

    else:

        with st.spinner("Fetching available market prices..."):
            df = calculate_portfolio()

        if df.empty:

            st.warning(
                "Market prices are currently unavailable "
                "for your holdings. Please try again later."
            )

        else:

            total_investment = df["Invested Amount"].sum()
            total_value = df["Current Value"].sum()
            total_profit = df["Profit/Loss"].sum()

            total_return = (
                total_profit / total_investment * 100
                if total_investment else 0
            )

            # METRIC CARDS

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Total Investment",
                f"₹{total_investment:,.2f}"
            )

            c2.metric(
                "Current Value",
                f"₹{total_value:,.2f}"
            )

            c3.metric(
                "Total Profit / Loss",
                f"₹{total_profit:,.2f}",
                f"{total_return:.2f}%"
            )

            c4.metric(
                "Total Holdings",
                len(df)
            )

            st.divider()

            # HOLDINGS TABLE

            st.markdown("### 📋 Portfolio Holdings")

            display_df = df.copy()

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Buy Price": st.column_config.NumberColumn(
                        format="₹%.2f"
                    ),
                    "Current Price": st.column_config.NumberColumn(
                        format="₹%.2f"
                    ),
                    "Invested Amount": st.column_config.NumberColumn(
                        format="₹%.2f"
                    ),
                    "Current Value": st.column_config.NumberColumn(
                        format="₹%.2f"
                    ),
                    "Profit/Loss": st.column_config.NumberColumn(
                        format="₹%.2f"
                    ),
                    "Return (%)": st.column_config.NumberColumn(
                        format="%.2f%%"
                    )
                }
            )

            st.divider()

            # CHART

            st.markdown("### 📊 Stock-wise Portfolio Value")

            chart_df = df.set_index("Symbol")[["Current Value"]]

            st.bar_chart(chart_df)

            st.caption(
                "Prices show the latest available closing data, "
                "not necessarily live trading prices."
            )


# ==========================================
# ADD STOCKS PAGE
# ==========================================

elif page == "Add Stocks":

    st.markdown("### ➕ Add Stock to Your Portfolio")

    st.write(
        "Select a company and enter your purchase information."
    )

    with st.form("add_stock_form"):

        selected_symbol = st.selectbox(
            "Select Stock",
            stock_options,
            format_func=lambda symbol:
                f"{symbol} - {company_names[symbol]}"
        )

        buy_price = st.number_input(
            "Purchase Price per Share (₹)",
            min_value=0.01,
            value=100.00,
            step=1.0
        )

        quantity = st.number_input(
            "Number of Shares",
            min_value=1,
            value=1,
            step=1
        )

        submitted = st.form_submit_button(
            "➕ Add to Portfolio",
            use_container_width=True
        )

        if submitted:

            if selected_symbol in st.session_state.portfolio:

                old = st.session_state.portfolio[selected_symbol]

                old_quantity = old["quantity"]
                new_quantity = old_quantity + quantity

                total_cost = (
                    old["buy_price"] * old_quantity
                    + buy_price * quantity
                )

                average_price = total_cost / new_quantity

                old["quantity"] = new_quantity
                old["buy_price"] = average_price

            else:

                st.session_state.portfolio[selected_symbol] = {
                    "company": company_names[selected_symbol],
                    "buy_price": buy_price,
                    "quantity": quantity
                }

            st.success(
                f"{selected_symbol} added to your portfolio!"
            )


# ==========================================
# MY HOLDINGS PAGE
# ==========================================

elif page == "My Holdings":

    st.markdown("### 💼 My Portfolio Holdings")

    if not st.session_state.portfolio:

        st.info("No stocks have been added yet.")

    else:

        for symbol, details in list(
            st.session_state.portfolio.items()
        ):

            with st.container(border=True):

                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

                with col1:
                    st.markdown(f"**{symbol}**")
                    st.caption(details["company"])

                with col2:
                    st.write("Purchase Price")
                    st.write(f"₹{details['buy_price']:.2f}")

                with col3:
                    st.write("Quantity")
                    st.write(details["quantity"])

                with col4:
                    if st.button(
                        "🗑️",
                        key=f"remove_{symbol}"
                    ):
                        del st.session_state.portfolio[symbol]
                        st.rerun()


# ==========================================
# REPORTS PAGE
# ==========================================

elif page == "Reports":

    st.markdown("### 📑 Portfolio Reports")

    if not st.session_state.portfolio:

        st.info("Add stocks before generating a report.")

    else:

        with st.spinner("Preparing portfolio report..."):
            df = calculate_portfolio()

        if df.empty:

            st.warning("No market prices are currently available.")

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="⬇️ Download Portfolio CSV",
                data=csv_data,
                file_name="portfolio_summary.csv",
                mime="text/csv",
                use_container_width=True
            )

            if st.button(
                "💾 Save Performance Log",
                use_container_width=True
            ):

                timestamp = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                log_df = df.copy()
                log_df.insert(0, "Timestamp", timestamp)

                file_exists = (
                    os.path.exists(REPORT_FILE)
                    and os.path.getsize(REPORT_FILE) > 0
                )

                log_df.to_csv(
                    REPORT_FILE,
                    mode="a",
                    header=not file_exists,
                    index=False
                )

                st.success(
                    "Performance log saved successfully!"
                )

                st.caption(f"Saved file: {REPORT_FILE}")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center style='color:#94A3B8;'>"
    "FinTrack | Stock Portfolio Performance Tracker<br>"
    "Built with Python, Streamlit, Pandas and Yahoo Finance"
    "</center>",
    unsafe_allow_html=True
)
