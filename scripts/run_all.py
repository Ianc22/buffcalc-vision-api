# scripts/run_all.py

from visions_geom.tools.batch_runner import BatchRunner
from visions_geom.tools.json_aggregator import JSONAggregator

if __name__ == "__main__":
    runner = BatchRunner(
        input_dir="screenshots/",
        output_dir="results/"
    )
    runner.run()

    aggregator = JSONAggregator("results/")
    out = aggregator.aggregate()

    print(f"Aggregated JSON saved to: {out}")


# python scripts/run_all.py