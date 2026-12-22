
import numpy as np
import pandas as pd
from pathlib import Path


def generate_dataset(number_of_transactions=50000):

    # Reproducible random data
    rng = np.random.default_rng(42)

    # Approximately 5% fraudulent transactions
    is_fraud = rng.binomial(
        1, 0.05, number_of_transactions
    )

    fraudulent = is_fraud == 1

    # Account balance before payment
    balance = np.round(
        rng.uniform(50, 5000, number_of_transactions),
        2
    )

    # Transaction amount relative to account balance
    normal_ratio = rng.beta(
        2, 8, number_of_transactions
    )

    fraud_ratio = rng.beta(
        4, 3, number_of_transactions
    )

    ratio = np.where(
        fraudulent,
        fraud_ratio,
        normal_ratio
    )

    amount = np.round(balance * ratio, 2)
    amount = np.maximum(amount, 0.01)

    # Number of recent transactions
    transactions_last_hour = np.where(
        fraudulent,
        rng.poisson(5, number_of_transactions),
        rng.poisson(2, number_of_transactions)
    )

    # Account age in days
    account_age_days = np.where(
        fraudulent,
        rng.integers(1, 500, number_of_transactions),
        rng.integers(1, 1000, number_of_transactions)
    )

    # Whether the recipient is unfamiliar
    new_recipient = rng.binomial(
        1,
        np.where(fraudulent, 0.65, 0.25)
    )

    # Average historical transaction amount
    average_previous_amount = np.round(
        rng.uniform(10, 500, number_of_transactions),
        2
    )

    # Simulate users without payment history
    no_history = rng.random(
        number_of_transactions
    ) < 0.1

    transactions_last_hour[no_history] = 0
    new_recipient[no_history] = 1
    average_previous_amount[no_history] = 0

    # Combine the generated data
    dataset = pd.DataFrame({
        "amount_gbp": amount,
        "sender_balance_gbp": balance,
        "amount_to_balance_ratio": amount / balance,
        "transactions_last_hour": transactions_last_hour,
        "account_age_days": account_age_days,
        "new_recipient": new_recipient,
        "average_previous_amount_gbp": average_previous_amount,
        "is_fraud": is_fraud
    })

    # Create the output directory
    output_directory = (
        Path(__file__).resolve().parent / "data"
    )

    output_directory.mkdir(exist_ok=True)

    # Save the dataset
    output_file = output_directory / "transactions.csv"

    dataset.to_csv(output_file, index=False)

    # Display results
    print("Dataset generated successfully!")
    print(f"Total transactions: {len(dataset)}")

    print(
        "Normal transactions:",
        (dataset["is_fraud"] == 0).sum()
    )

    print(
        "Fraudulent transactions:",
        (dataset["is_fraud"] == 1).sum()
    )

    print(f"Saved to: {output_file}")

    print("\nFirst five transactions:")
    print(dataset.head())


if __name__ == "__main__":
    generate_dataset()
