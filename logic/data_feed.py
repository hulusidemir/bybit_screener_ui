import ccxt
import pandas as pd
import streamlit as st

class DataFeed:
    def __init__(self):
        """
        Initializes the data feed connection to Bybit.
        Uses Streamlit secrets for proxy configuration if available.
        """
        proxies = {}
        try:
            # This allows deploying on platforms that might be region-blocked (like Streamlit Community Cloud)
            if "PROXY" in st.secrets:
                proxies = {
                    'http': st.secrets["PROXY"],
                    'https': st.secrets["PROXY"]
                }
        except Exception:
            pass  # Ignore if secrets are not used

        # Initialize ByBit for V5 API (linear for USDT perpetuals)
        self.bybit = ccxt.bybit({
            'enableRateLimit': True,
            'options': {'defaultType': 'linear'},
            'proxies': proxies
        })
        
        try:
            self.bybit.load_markets()
        except Exception as e:
            st.error(f"FATAL: Could not connect to Bybit or load markets. App cannot proceed. Error: {e}")
            st.stop()

    @st.cache_data(ttl=600)  # Cache for 10 minutes
    def get_ticker_data_by_volume(_self, min_volume_usdt=1000000):
        """
        Fetches all active USDT perpetuals tickers and filters them by a minimum 24h volume.
        Returns a dictionary of {symbol: ticker_data} for efficient access.
        """
        try:
            if not _self.bybit.markets:
                _self.bybit.load_markets(True) # Force reload
            
            # fetch_tickers() is the most efficient way to get 24h data for all markets
            # We specify the category to only get linear perpetuals.
            all_tickers = _self.bybit.fetch_tickers(params={'category': 'linear'})
            
            filtered_tickers = {}
            for symbol, ticker in all_tickers.items():
                market = _self.bybit.markets.get(symbol)
                if not (market and market.get('active', True) and market.get('swap', False) and market.get('quote') == 'USDT'):
                    continue

                # Filter by 24h volume in the quote currency (USDT)
                if 'quoteVolume' in ticker and ticker.get('quoteVolume') is not None and ticker['quoteVolume'] > min_volume_usdt:
                    filtered_tickers[symbol] = ticker

            return filtered_tickers
        except Exception as e:
            st.error(f"Volume Filter Error: Could not fetch ticker volumes from Bybit. Error: {e}")
            return {}

    def fetch_ohlcv(self, symbol, timeframe='1h', limit=100):
        """Fetches historical OHLCV data for a given symbol and timeframe."""
        if not self.bybit: return None
        try:
            # Use market ID to avoid issues with symbols containing suffixes like ':USDT'
            market_id = self.bybit.market(symbol)['id']
            
            # Fetch OHLCV data
            ohlcv = self.bybit.fetch_ohlcv(market_id, timeframe, limit=limit)
            
            # Convert to DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
        except Exception as e:
            # Improved error logging
            print(f"Error fetching OHLCV for {symbol} ({market_id if 'market_id' in locals() else 'N/A'}): {e}")
            return None

    def fetch_long_short_ratio(self, symbol, period='1h', limit=1):
        """
        Fetches the long/short ratio for a given symbol using Bybit's v5 API.
        """
        if not self.bybit: return None
        try:
            params = {
                'category': 'linear',
                'symbol': self.bybit.market(symbol)['id'], # Use market ID
                'period': period,
                'limit': limit
            }
            # Corresponds to GET /v5/market/account-ratio
            response = self.bybit.public_get_v5_market_account_ratio(params)
            
            if response and response.get('result') and response['result'].get('list'):
                item = response['result']['list'][0]
                buy_ratio = float(item['buyRatio'])
                sell_ratio = float(item['sellRatio'])
                
                if sell_ratio == 0:
                    return buy_ratio # Return buy ratio if sell is 0 to avoid error, or handle as high number
                
                return buy_ratio / sell_ratio
            return None
        except Exception as e:
            # This endpoint may fail for some symbols or if the API changes.
            # print(f"Could not fetch long/short ratio for {symbol}: {e}")
            return None