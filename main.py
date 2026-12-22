"""Command-line entry point for the fuzzy temperature controller."""
import argparse
from pathlib import Path

from src.fuzzy_temperature.dataset import process_dataset

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "data" / "pune_daily_temperature_imd.csv"


def create_plot(results, output_path):
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit(
            "Plotting requires matplotlib. Install it with: python -m pip install -r requirements.txt"
        ) from exc

    samples = range(1, len(results) + 1)
    measured = [row["measured_temperature_c"] for row in results]
    setpoints = [row["setpoint_c"] for row in results]
    heater = [row["heater_power_percent"] for row in results]

    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    axes[0].plot(samples, measured, label="Daily mean outdoor temperature")
    axes[0].plot(samples, setpoints, linestyle="--", label="Assumed setpoint")
    axes[0].set_ylabel("Temperature (°C)")
    axes[0].set_title("Mamdani Fuzzy Controller — Pune IMD Daily Temperature")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(samples, heater, label="Recommended heater command")
    axes[1].set_xlabel("Daily sample")
    axes[1].set_ylabel("Heater command (%)")
    axes[1].set_ylim(0, 100)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.tight_layout()
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description="Run the Mamdani fuzzy controller on a temperature dataset."
    )
    parser.add_argument(
        "--input",
        default=str(DEFAULT_INPUT),
        help="Input CSV (default: normalized Pune IMD dataset)",
    )
    parser.add_argument(
        "--output",
        default=str(ROOT / "results" / "fuzzy_controller_results.csv"),
        help="Output results CSV",
    )
    parser.add_argument("--plot", action="store_true", help="Generate an optional PNG plot")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(
            f"Input dataset not found: {input_path}\n"
            "First run: python scripts/download_imd_pune_dataset.py\n"
            "To use the original synthetic example instead, pass "
            "--input data/temperature_dataset.csv"
        )

    results = process_dataset(str(input_path), args.output)

    print("\nFUZZY TEMPERATURE CONTROLLER")
    print("=" * 94)
    headers = ["ID", "Date", "Setpoint °C", "Daily mean °C", "Error °C", "Heater %"]
    print(f"{headers[0]:<7}{headers[1]:<14}{headers[2]:>14}{headers[3]:>16}{headers[4]:>12}{headers[5]:>12}")
    print("-" * 94)
    for row in results:
        date_value = str(row.get("timestamp", "-"))
        print(
            f"{str(row['sample_id']):<7}"
            f"{date_value:<14}"
            f"{row['setpoint_c']:>14.1f}"
            f"{row['measured_temperature_c']:>16.1f}"
            f"{row['error_c']:>12.1f}"
            f"{row['heater_power_percent']:>12.2f}"
        )
    print("-" * 94)
    print(f"Processed {len(results)} rows.")
    print(f"Results saved to: {args.output}")

    if args.plot:
        plot_path = ROOT / "visualizations" / "controller_output.png"
        create_plot(results, plot_path)
        print(f"Plot saved to: {plot_path}")


if __name__ == "__main__":
    main()
