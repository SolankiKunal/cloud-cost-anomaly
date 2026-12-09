from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

RANDOM_SEED = 42
NUM_DAYS = 365

SERVICES = {
    "EC2": {
        "base_cost": 850,
        "growth_rate": 0.0008,
        "usage_base": 20,
        "storage_base": 100,
        "request_base": 5000,
        "cpu_base": 55,
        "memory_base": 60,
    },
    "S3": {
        "base_cost": 180,
        "growth_rate": 0.0005,
        "usage_base": 0,
        "storage_base": 500,
        "request_base": 15000,
        "cpu_base": 15,
        "memory_base": 20,
    },
    "RDS": {
        "base_cost": 550,
        "growth_rate": 0.0007,
        "usage_base": 22,
        "storage_base": 250,
        "request_base": 8000,
        "cpu_base": 60,
        "memory_base": 65,
    },
    "Lambda": {
        "base_cost": 120,
        "growth_rate": 0.0009,
        "usage_base": 5,
        "storage_base": 20,
        "request_base": 30000,
        "cpu_base": 25,
        "memory_base": 35,
    },
    "EBS": {
        "base_cost": 140,
        "growth_rate": 0.0006,
        "usage_base": 15,
        "storage_base": 350,
        "request_base": 3000,
        "cpu_base": 20,
        "memory_base": 25,
    },
    "CloudFront": {
        "base_cost": 160,
        "growth_rate": 0.0008,
        "usage_base": 10,
        "storage_base": 100,
        "request_base": 50000,
        "cpu_base": 10,
        "memory_base": 15,
    },
}

REGIONS = [
    "ap-south-1",
    "us-east-1",
    "eu-west-1",
]

ENVIRONMENTS = [
    "production",
    "staging",
    "development",
]

INSTANCE_TYPES = [
    "t3.micro",
    "t3.small",
    "t3.medium",
    "m5.large",
]


# ---------------------------------------------------------
# Utility functions
# ---------------------------------------------------------

def clip(value, minimum, maximum):
    """Keep a value inside a specified range."""
    return max(minimum, min(value, maximum))


def generate_dataset():
    """Generate a realistic synthetic cloud-cost dataset."""

    rng = np.random.default_rng(RANDOM_SEED)

    dates = pd.date_range(
        start="2025-01-01",
        periods=NUM_DAYS,
        freq="D",
    )

    records = []

    for day_index, timestamp in enumerate(dates):

        day_of_week = timestamp.dayofweek

        # Gradual growth throughout the year.
        growth_factor = 1 + (day_index / NUM_DAYS) * 0.30

        # Weekly pattern.
        # Weekend usage is slightly lower.
        if day_of_week >= 5:
            weekly_factor = 0.82
        else:
            weekly_factor = 1.0

        # Mild yearly/daily seasonal pattern.
        seasonal_factor = (
            1
            + 0.08 * np.sin(2 * np.pi * day_index / 30)
            + 0.04 * np.sin(2 * np.pi * day_index / 7)
        )

        for service, config in SERVICES.items():

            # Random variation.
            noise_factor = rng.normal(1.0, 0.05)

            base_cost = (
                config["base_cost"]
                * growth_factor
                * weekly_factor
                * seasonal_factor
                * noise_factor
            )

            # -------------------------------------------------
            # Usage-related variables
            # -------------------------------------------------

            usage_hours = (
                config["usage_base"]
                * weekly_factor
                * rng.normal(1.0, 0.08)
            )

            storage_gb = (
                config["storage_base"]
                * growth_factor
                * rng.normal(1.0, 0.05)
            )

            request_count = (
                config["request_base"]
                * weekly_factor
                * seasonal_factor
                * rng.normal(1.0, 0.10)
            )

            cpu_utilization = (
                config["cpu_base"]
                + rng.normal(0, 6)
            )

            memory_utilization = (
                config["memory_base"]
                + rng.normal(0, 6)
            )

            data_transfer_gb = (
                max(1, request_count / 1000 * rng.normal(1.0, 0.15))
            )

            # -------------------------------------------------
            # Determine anomaly
            # -------------------------------------------------

            is_anomaly = 0
            anomaly_multiplier = 1.0

            # Approximately 2% of observations become anomalies.
            if rng.random() < 0.02:

                is_anomaly = 1

                # Cost spike between 2x and 4x.
                anomaly_multiplier = rng.uniform(2.0, 4.0)

            daily_cost = (
                base_cost
                * anomaly_multiplier
            )

            # -------------------------------------------------
            # Keep generated values realistic
            # -------------------------------------------------

            usage_hours = max(0, usage_hours)
            storage_gb = max(0, storage_gb)
            request_count = max(0, request_count)
            data_transfer_gb = max(0, data_transfer_gb)

            cpu_utilization = clip(
                cpu_utilization,
                1,
                100,
            )

            memory_utilization = clip(
                memory_utilization,
                1,
                100,
            )

            daily_cost = max(1, daily_cost)

            # -------------------------------------------------
            # Select categorical information
            # -------------------------------------------------

            region = rng.choice(REGIONS)
            environment = rng.choice(
                ENVIRONMENTS,
                p=[0.65, 0.20, 0.15],
            )

            if service == "EC2":
                instance_type = rng.choice(INSTANCE_TYPES)
            else:
                instance_type = "N/A"

            records.append(
                {
                    "timestamp": timestamp,
                    "service": service,
                    "region": region,
                    "environment": environment,
                    "instance_type": instance_type,
                    "usage_hours": round(usage_hours, 2),
                    "data_transfer_gb": round(
                        data_transfer_gb,
                        2,
                    ),
                    "storage_gb": round(
                        storage_gb,
                        2,
                    ),
                    "request_count": int(
                        request_count
                    ),
                    "cpu_utilization": round(
                        cpu_utilization,
                        2,
                    ),
                    "memory_utilization": round(
                        memory_utilization,
                        2,
                    ),
                    "daily_cost": round(
                        daily_cost,
                        2,
                    ),
                    "is_anomaly": is_anomaly,
                }
            )

    return pd.DataFrame(records)


# ---------------------------------------------------------
# Save dataset
# ---------------------------------------------------------

def main():
    df = generate_dataset()

    output_directory = Path(
        "ml/data"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file = (
        output_directory
        / "cloud_cost_data.csv"
    )

    df.to_csv(
        output_file,
        index=False,
    )

    print("=" * 60)
    print("Synthetic Cloud Cost Dataset Generated")
    print("=" * 60)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nServices:")
    print(
        df["service"]
        .value_counts()
        .sort_index()
    )

    print("\nAnomaly distribution:")
    print(
        df["is_anomaly"]
        .value_counts()
        .sort_index()
    )

    print("\nFirst 5 rows:")
    print(df.head())


if __name__ == "__main__":
    main()