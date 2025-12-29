import streamlit as st
import pandas as pd
from logic.data_feed import DataFeed
from logic.indicators import QuantLogic
import time
import datetime

st.header("SCANNER VERSION 2.0") # <-- VERSION MARKER

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="BYBIT SIGNAL SCANNER",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- STYLES ---
st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
    }
    h1, h2, h3 {
        color: #e6edf3;
        font-family: 'Courier New', monospace;
    }
    .stProgress > div > div > div > div {
        background-image: linear-gradient(90deg, #00e5ff, #ff00ff);
    }
    </style>
    """, unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_funding_countdown(ts):
    """Calculates a human-readable countdown string for a timestamp."""
    if not ts or ts == 0: return "N/A"
    now = datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000
    diff = ts - now
    if diff > 0:
        hours = int(diff // (1000 * 60 * 60))
        minutes = int((diff % (1000 * 60 * 60)) // (1000 * 60))
        return f"{hours}h {minutes}m"
    return "0h 0m"

# --- INITIALIZATION ---
@st.cache_resource
def get_feed():
    return DataFeed()

feed = get_feed()
logic = QuantLogic()

# --- SIDEBAR ---
st.sidebar.markdown("""
    <div style="text-align: center; padding: 15px; background-color: #161b22; border-radius: 8px; border: 1px solid #30363d; margin-bottom: 25px;">
        <h1 style="color: #e6edf3; margin: 0; font-size: 22px; font-family: 'Courier New', monospace;">COIN SCANNER</h1>
        <div style="height: 2px; background: linear-gradient(90deg, #00e5ff, #ff00ff); margin: 10px auto; width: 100%;"></div>
        <p style="color: #e6edf3; font-size: 11px; margin-top: 8px; font-family: 'Courier New', monospace; font-weight: bold; text-shadow: 0 0 4px rgba(0, 229, 255, 0.6);">by Hulusi DEMİR</p>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("#### ⚙️ Scanner Configuration")
timeframe = st.sidebar.selectbox("Analysis Timeframe", ["15m", "1h", "4h", "1d"], index=1)
min_volume = st.sidebar.number_input(
    "Minimum 24h Volume (in USDT)",
    value=1000000,
    step=100000,
    help="Enter the minimum 24-hour trading volume in USDT. Example: 1000000 for $1M."
)
st.sidebar.markdown(f"<p style='font-size: 0.8em; color: #8b949e; margin-top: -10px;'>Current Filter: <b>${min_volume:,.0f}</b></p>", unsafe_allow_html=True)
min_score = st.sidebar.slider("Minimum Signal Score (Absolute)", 0, 10, 2)
sort_by = st.sidebar.selectbox("Sort By", ["Score (Desc)", "Score (Asc)", "Symbol"], index=0)

# --- MAIN APP ---
st.title("📡 Bybit Market Scanner")
st.markdown("This tool scans all USDT perpetual futures on Bybit and generates a technical sentiment score based on a combination of indicators.")

if st.sidebar.button("START SCAN", type="primary", use_container_width=True):
    # --- SYMBOL LOADING AND FILTERING ---
    with st.spinner(f"Fetching symbols with 24h volume > ${min_volume:n}..."):
        tickers_to_scan = feed.get_ticker_data_by_volume(min_volume)
        if not tickers_to_scan:
            st.error("No symbols found matching the volume criteria. Try lowering the minimum volume.")
            st.stop()

    # --- SCANNING LOGIC ---
    st.markdown("---")
    
    results = []
    total_symbols = len(tickers_to_scan)
    
    progress_bar = st.progress(0, text=f"Initializing scan for {total_symbols} symbols...")
    
    for i, (symbol, ticker) in enumerate(tickers_to_scan.items()):
        progress_text = f"Scanning {symbol} ({i+1}/{total_symbols})..."
        progress_bar.progress((i + 1) / total_symbols, text=progress_text)
        
        df = feed.fetch_ohlcv(symbol, timeframe, limit=100)
        
        if df is None or df.empty or 'close' not in df or df['close'].iloc[-1] == 0:
            continue
            
        try:
            # Run quantitative analysis
            df = logic.calculate_vwap(df)
            df = logic.calculate_rsi(df)
            df = logic.calculate_mfi(df)
            df = logic.calculate_cmf(df)
            df = logic.calculate_macd(df)
            df = logic.calculate_bollinger_bands(df)
            df = logic.calculate_stoch_rsi(df)
            
            summary = logic.generate_technical_summary(df)

            # Filter by score
            if abs(summary['score']) >= min_score:
                volume_24h = ticker.get('quoteVolume', 0)
                
                # Extract data from 'info' dictionary for Bybit V5
                info = ticker.get('info', {})
                open_interest_value = float(info.get('openInterestValue', 0))
                funding_rate = float(info.get('fundingRate', 0)) * 100
                next_funding_ts = int(info.get('nextFundingTime', 0))
                
                # Fetch Long/Short Ratio
                long_short_ratio = feed.fetch_long_short_ratio(symbol)

                results.append({
                    "Symbol": symbol,
                    "Sentiment": summary['sentiment'],
                    "Score": summary['score'],
                    "Price": df['close'].iloc[-1],
                    "Volume": volume_24h,
                    "Open Interest": open_interest_value,
                    "L/S Ratio": long_short_ratio,
                    "Funding": f"{funding_rate:.4f}% ({get_funding_countdown(next_funding_ts)})",
                    "Signals": ", ".join(summary['signals'])
                })
        except Exception as e:
            print(f"Analysis failed for {symbol}: {e}")

    progress_bar.empty()

    # --- DISPLAY SUMMARY AND RESULTS ---
    st.header("Scan Summary")
    
    if not results:
        st.warning("No symbols matched the specified criteria. Try lowering the volume or score filters.")
    else:
        results_df = pd.DataFrame(results)
        
        sentiment_counts = results_df['Sentiment'].value_counts()
        strong_bullish = sentiment_counts.get("STRONG BULLISH 🚀", 0)
        bullish = sentiment_counts.get("BULLISH 🟢", 0)
        strong_bearish = sentiment_counts.get("STRONG BEARISH 🩸", 0)
        bearish = sentiment_counts.get("BEARISH 🔴", 0)
        
        summary_cols = st.columns(4)
        summary_cols[0].metric("Symbols Scanned", f"{total_symbols}")
        summary_cols[1].metric("Signals Found", f"{len(results_df)}")
        summary_cols[2].metric("Bullish (Strong/Normal)", f"{strong_bullish} / {bullish}")
        summary_cols[3].metric("Bearish (Strong/Normal)", f"{strong_bearish} / {bearish}")

        st.markdown("---")
        st.header("Detailed Results")

        st.info(
            f"**Scan Parameters:** Timeframe: `{timeframe}` | Min Volume: `${min_volume:,.0f}` | Min Score: `{min_score}`\n\n"
            "**Scoring Logic:** The 'Score' is a composite metric derived from trend (VWAP, MACD), momentum (RSI, Stoch RSI), "
            "and volume flow (MFI, CMF) indicators. A higher absolute score indicates a stronger signal."
        )

        if sort_by == "Score (Desc)":
            results_df = results_df.sort_values(by="Score", ascending=False)
        elif sort_by == "Score (Asc)":
            results_df = results_df.sort_values(by="Score", ascending=True)
        else:
            results_df = results_df.sort_values(by="Symbol")

        results_df.insert(0, '#', range(1, 1 + len(results_df)))

        # Rename columns for display
        display_df = results_df.rename(columns={
            "Volume": "Volume (24h)",
            "Funding": "Funding (Next)"
        })

        # Create Styler for formatting and coloring
        def color_funding(val):
            if isinstance(val, str):
                if val.startswith('-'):
                    return 'color: #ff4b4b' # Red
                else:
                    return 'color: #00c853' # Green
            return ''

        # Tooltip Data (for Sentiment column)
        tt_data = pd.DataFrame("", index=display_df.index, columns=display_df.columns)
        styler = display_df.style.format({
            "Price": "${:.4f}",
            "Volume (24h)": "${:,.0f}",
            "Open Interest": "${:,.0f}",
            "L/S Ratio": lambda x: "{:.2f}".format(x) if x is not None else "N/A",
            "Score": "{:.1f}"
        }).map(color_funding, subset=['Funding (Next)'])

        st.dataframe(
            styler, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "#": st.column_config.TextColumn("No.", width="small"),
                "Signals": st.column_config.TextColumn("Analysis Details", width="large"),
            }
        )
else:
    st.info("Press 'Start Scan' in the sidebar to begin.")

st.sidebar.markdown("---")
st.sidebar.info(
    "**Disclaimer:** This is a technical analysis tool and not financial advice. "
    "Market conditions are volatile. Always do your own research."
)
