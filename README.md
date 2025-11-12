# Econophysics-Based Hedge Fund Analysis

This project is the foundational framework for a personal hedge fund strategy based on the principles of econophysics. It treats financial markets as complex physical systems that exhibit distinct phases (e.g., calm, trending, turbulent). The goal is to detect these market regimes by calculating a set of physico-statistical signatures and adapt trading strategies accordingly.

This initial version focuses on building the core data pipeline and feature engineering modules.

## Setup and Installation

To get started, you will need Python 3 and `pip` installed. Follow these steps to set up the environment:

1.  **Clone the repository** (if you haven't already):
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Install the required Python libraries**:
    The project relies on several libraries for data analysis, financial data retrieval, and plotting. You can install them all with the following command:
    ```bash
    pip install pandas yfinance scipy nolds matplotlib
    ```

## Usage

The main entry point for the analysis is the `main.py` script. It orchestrates the data fetching, feature calculation, and visualization pipeline.

To run the analysis:
```bash
python3 main.py
```

When you run the script for the first time, it will:
1.  Download historical daily price data for a predefined list of assets (SPY, QQQ, GLD) from Yahoo Finance.
2.  Cache the data in a newly created `data/` directory to avoid re-downloading on subsequent runs.
3.  Calculate a set of econophysics features for each asset.
4.  Generate and save plots for key features (Volatility, Hurst Exponent, Tail Exponent) in a new `plots/` directory.

## Project Structure

The project is organized into several modules to ensure a clean and scalable architecture:

-   `data.py`: Handles the downloading and caching of financial data.
-   `features.py`: Contains functions to calculate all the core econophysics signatures.
-   `regime.py`: (Placeholder) Will be used to implement market regime detection models.
-   `policy.py`: (Placeholder) Will map detected market regimes to specific trading policies.
-   `backtest.py`: (Placeholder) Will be the engine for backtesting the trading strategies.
-   `main.py`: The main script that ties everything together for analysis and visualization.
