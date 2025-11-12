import pandas as pd
import numpy as np
from scipy.stats import entropy, skew, kurtosis
import nolds

def rolling_volatility(data, ticker, window=20):
    """Calculates rolling volatility."""
    return data[('Close', ticker)].pct_change().rolling(window=window).std()

def shannon_entropy(data, ticker, window=128, bins=10):
    """Calculates rolling Shannon entropy."""
    returns = data[('Close', ticker)].pct_change().dropna()
    def get_entropy(x):
        hist = np.histogram(x, bins=bins)[0]
        return entropy(hist / hist.sum())
    return returns.rolling(window=window).apply(get_entropy, raw=True)

def hurst_exponent(data, ticker, window=100):
    """Calculates the rolling Hurst exponent using DFA."""
    returns = data[('Close', ticker)].pct_change().dropna()
    return returns.rolling(window=window).apply(lambda x: nolds.dfa(x) if len(x) >= window else np.nan, raw=True)

def tail_exponent(data, ticker, window=252, top_quantile=0.05):
    """Calculates the rolling tail exponent (Hill estimator)."""
    returns = data[('Close', ticker)].pct_change().abs().dropna()

    def hill_estimator(series):
        if len(series) < 2 or np.isnan(series).all():
            return np.nan

        # Sort the series in descending order
        sorted_series = np.sort(series)[::-1]

        # Determine the number of top observations to use
        k = int(len(sorted_series) * top_quantile)
        if k < 2:
            return np.nan

        # Get the top k observations
        top_k = sorted_series[:k]

        # Hill estimator calculation
        log_sum = np.log(top_k[:-1] / top_k[-1]).sum()
        alpha = (k - 1) / log_sum if log_sum > 0 else np.nan
        return alpha

    return returns.rolling(window=window).apply(hill_estimator, raw=True)

def rolling_skewness(data, ticker, window=252):
    """Calculates rolling skewness."""
    return data[('Close', ticker)].pct_change().rolling(window=window).skew()

def rolling_kurtosis(data, ticker, window=252):
    """Calculates rolling kurtosis."""
    return data[('Close', ticker)].pct_change().rolling(window=window).kurt()

def calculate_features(df, ticker):
    """
    Calculates all econophysics features for a given DataFrame.

    Args:
        df (pd.DataFrame): Input DataFrame with stock data.
        ticker (str): The ticker symbol to calculate features for.

    Returns:
        pd.DataFrame: DataFrame with all calculated features.
    """
    features_df = pd.DataFrame(index=df.index)
    features_df['volatility'] = rolling_volatility(df, ticker)
    features_df['shannon_entropy'] = shannon_entropy(df, ticker)
    features_df['hurst'] = hurst_exponent(df, ticker)
    features_df['tail_exponent'] = tail_exponent(df, ticker)
    features_df['skewness'] = rolling_skewness(df, ticker)
    features_df['kurtosis'] = rolling_kurtosis(df, ticker)
    return features_df

if __name__ == '__main__':
    # Example Usage:
    from data import get_data

    # Load sample data
    sample_tickers = ['SPY']
    data = get_data(sample_tickers)

    if data:
        # Since get_data returns a dict of dataframes, we need to combine them
        # to create a multi-level column index that our functions expect.
        all_df = pd.concat(data.values(), axis=1, keys=data.keys())

        # The concat operation creates columns with the ticker as the first level
        # (e.g., ('SPY', 'Close')). The standard yfinance format is ('Close', 'SPY').
        # We swap the levels to match this standard.
        all_df.columns = all_df.columns.swaplevel(0, 1)

        # Calculate features for SPY
        print("Calculating features for SPY...")
        spy_features = calculate_features(all_df, 'SPY')

        # Display the last 5 rows of the features DataFrame
        print("\nCalculated Features (last 5 rows):")
        print(spy_features.tail())

        # Check for NaN values
        print("\nNaN values in each column:")
        print(spy_features.isnull().sum())
