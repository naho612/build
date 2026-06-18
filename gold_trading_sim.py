import numpy as np
import pandas as pd

def simulate_gold_prices(days=60, start_price=2000):
    """
    Simulates gold price data over 60 days using a realistic volatility model (GBM)
    structured around AMD (Accumulation, Manipulation, Distribution) phases.
    """
    np.random.seed(42)  # For reproducibility

    # Define phases
    # Accumulation: 0-25 days
    # Manipulation: 25-35 days
    # Distribution: 35-60 days

    prices = [start_price]
    dt = 1 # daily steps

    # Phase parameters (mu, sigma)
    # Accumulation: low drift, low volatility
    acc_mu, acc_sigma = 0.0001, 0.005
    # Manipulation: negative drift (fake out), higher volatility
    man_mu, man_sigma = -0.005, 0.015
    # Distribution: positive drift, moderate volatility
    dis_mu, dis_sigma = 0.008, 0.01

    for t in range(1, days):
        if t <= 25:
            mu, sigma = acc_mu, acc_sigma
        elif t <= 35:
            mu, sigma = man_mu, man_sigma
        else:
            mu, sigma = dis_mu, dis_sigma

        shock = np.random.normal(0, 1)
        price = prices[-1] * np.exp((mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * shock)
        prices.append(price)

    dates = pd.date_range(start="2023-01-01", periods=days)
    df = pd.DataFrame({'Date': dates, 'Price': prices})
    return df

def calculate_moving_averages(df):
    """
    Calculates 7-day and 30-day Simple Moving Averages.
    """
    df['SMA7'] = df['Price'].rolling(window=7).mean()
    df['SMA30'] = df['Price'].rolling(window=30).mean()
    return df

def run_trading_simulation(df, initial_balance=10000):
    """
    Implements a 'Golden Cross' strategy and prints a daily ledger.
    Golden Cross: Buy when SMA7 > SMA30. Sell when SMA7 < SMA30.
    """
    balance = initial_balance
    position = 0 # Amount of gold held
    ledger = []

    print(f"{'Date':<12} | {'Phase':<13} | {'Price':<8} | {'SMA7':<8} | {'SMA30':<8} | {'Action':<6} | {'Balance':<10}")
    print("-" * 85)

    for i in range(len(df)):
        date = df.loc[i, 'Date'].strftime('%Y-%m-%d')
        price = df.loc[i, 'Price']
        sma7 = df.loc[i, 'SMA7']
        sma30 = df.loc[i, 'SMA30']

        # Identify AMD Phase for labeling
        if i <= 25:
            phase = "Accumulation"
        elif i <= 35:
            phase = "Manipulation"
        else:
            phase = "Distribution"

        action = "HOLD"

        # We need at least 30 days of data for SMA30
        if not pd.isna(sma7) and not pd.isna(sma30):
            # Golden Cross Logic
            if sma7 > sma30 and position == 0:
                # Buy
                position = balance / price
                balance = 0
                action = "BUY"
                ledger.append({'Date': date, 'Action': 'BUY', 'Price': price, 'Balance': balance})
            elif sma7 < sma30 and position > 0:
                # Sell
                balance = position * price
                position = 0
                action = "SELL"
                ledger.append({'Date': date, 'Action': 'SELL', 'Price': price, 'Balance': balance})

        print(f"{date:<12} | {phase:<13} | {price:8.2f} | {sma7 if not pd.isna(sma7) else 0:8.2f} | {sma30 if not pd.isna(sma30) else 0:8.2f} | {action:<6} | {balance + (position * price):10.2f}")

    final_value = balance + (position * df.iloc[-1]['Price'])
    roi = ((final_value - initial_balance) / initial_balance) * 100

    print("-" * 85)
    print(f"Initial Portfolio Value: ${initial_balance:.2f}")
    print(f"Final Portfolio Value:   ${final_value:.2f}")
    print(f"Total ROI:               {roi:.2f}%")
    return ledger

if __name__ == "__main__":
    df = simulate_gold_prices()
    df = calculate_moving_averages(df)
    run_trading_simulation(df)
