import os
import pandas as pd
import yfinance as yf

def get_data(tickers, start_date='2010-01-01', end_date='2023-12-31'):
    """
    Downloads historical stock data for a list of tickers and caches it.

    Args:
        tickers (list): A list of stock tickers (e.g., ['SPY', 'QQQ']).
        start_date (str): The start date for the data (YYYY-MM-DD).
        end_date (str): The end date for the data (YYYY-MM-DD).

    Returns:
        dict: A dictionary of pandas DataFrames, with tickers as keys.
    """
    data_dir = 'data'
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    all_data = {}
    for ticker in tickers:
        file_path = os.path.join(data_dir, f'{ticker}.csv')
        if os.path.exists(file_path):
            print(f"Loading cached data for {ticker}...")
            all_data[ticker] = pd.read_csv(file_path, header=[0, 1], index_col=0, parse_dates=True)
        else:
            print(f"Downloading data for {ticker}...")
            try:
                data = yf.download(ticker, start=start_date, end=end_date)
                if not data.empty:
                    data.to_csv(file_path)
                    all_data[ticker] = data
                else:
                    print(f"No data found for {ticker}")
            except Exception as e:
                print(f"Could not download data for {ticker}: {e}")

    return all_data

if __name__ == '__main__':
    # Example usage:
    sample_tickers = ['SPY', 'QQQ', 'GLD']
    data = get_data(sample_tickers)
    if data:
        print("\nData loaded successfully for:")
        for ticker, df in data.items():
            print(f"- {ticker}: {df.shape[0]} rows")
            print(df.head())
