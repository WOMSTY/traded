import os
import pandas as pd
import matplotlib.pyplot as plt
from data import get_data
from features import calculate_features

def plot_features(features_df, ticker):
    """
    Plots key econophysics features for a given ticker.

    Args:
        features_df (pd.DataFrame): DataFrame with calculated features.
        ticker (str): The ticker symbol.
    """
    plots_dir = 'plots'
    if not os.path.exists(plots_dir):
        os.makedirs(plots_dir)

    fig, axes = plt.subplots(3, 1, figsize=(14, 12), sharex=True)
    fig.suptitle(f'Econophysics Features for {ticker}', fontsize=16)

    # Plot Volatility
    features_df['volatility'].plot(ax=axes[0], title='Rolling Volatility (20-day)')
    axes[0].grid(True)

    # Plot Hurst Exponent
    features_df['hurst'].plot(ax=axes[1], title='Hurst Exponent (100-day)')
    axes[1].axhline(0.5, color='r', linestyle='--', label='Random Walk (H=0.5)')
    axes[1].legend()
    axes[1].grid(True)

    # Plot Tail Exponent
    features_df['tail_exponent'].plot(ax=axes[2], title='Tail Exponent (Hill Estimator, 252-day)')
    axes[2].grid(True)

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])

    # Save the plot
    plot_path = os.path.join(plots_dir, f'{ticker}_features.png')
    plt.savefig(plot_path)
    print(f"Plot saved to {plot_path}")
    plt.close()

def main():
    """
    Main function to run the analysis pipeline.
    """
    # Define the assets to analyze
    tickers = ['SPY', 'QQQ', 'GLD']

    # Get the data
    data = get_data(tickers)

    if not data:
        print("No data loaded. Exiting.")
        return

    # Combine data into a single DataFrame
    all_df = pd.concat(data.values(), axis=1, keys=data.keys())
    all_df.columns = all_df.columns.swaplevel(0, 1)

    # Calculate and plot features for each ticker
    for ticker in tickers:
        print(f"\nProcessing {ticker}...")
        features = calculate_features(all_df, ticker)

        # Display the head of the features DataFrame
        print(f"Features for {ticker} (head):")
        print(features.head())

        # Plot the features
        plot_features(features, ticker)

if __name__ == '__main__':
    main()
