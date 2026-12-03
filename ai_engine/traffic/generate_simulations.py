from pathlib import Path
import subprocess
import os
import sys
import sysconfig
import xml.etree.ElementTree as ET
import defusedxml.ElementTree as SafeET
import argparse
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parents[2]

NETWORK = ROOT / "simulation/traffic/network/nagpur.net.xml"
OUTPUT = ROOT / "data/raw/traffic"
SUMO_HOME = Path(sysconfig.get_path("purelib")) / "sumo"

RANDOM_TRIPS = SUMO_HOME / "tools/randomTrips.py"
SUMO_BINARY = SUMO_HOME / "bin/sumo"

os.environ["SUMO_HOME"] = str(SUMO_HOME)

for required in [
    RANDOM_TRIPS,
    SUMO_BINARY,
    SUMO_HOME / "bin/duarouter"
]:
    if not required.is_file():
        raise FileNotFoundError(
            f"Required SUMO component missing: {required}"
        )

DURATION = 14400

SCENARIOS = {
    "early_morning": 8.0,
    "morning_rush": 1.5,
    "afternoon": 4.0,
    "evening_rush": 1.2,
    "night": 12.0,
    "variable_demand": [8.0, 2.0, 4.0, 1.5]
}


def run_command(command, log_file):
    with log_file.open("w") as log:
        subprocess.run(
            [str(item) for item in command],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True
        )


def generate(name, period, seed, duration):
    folder = OUTPUT / f"{name}_seed_{seed}"
    folder.mkdir(parents=True, exist_ok=True)

    routes = folder / "traffic.rou.xml"
    trips = folder / "traffic.trips.xml"
    metrics = folder / "edge_metrics.xml"
    additional = folder / "edge_data.add.xml"

    print("\nScenario:", name, flush=True)
    print("Random seed:", seed, flush=True)
    print("Departure period:", period, flush=True)
    print("Duration:", duration / 3600, "hours", flush=True)

    started = time.time()

    periods = period if isinstance(period, list) else [period]

    print("Generating vehicle routes...", flush=True)

    run_command([
        sys.executable,
        RANDOM_TRIPS,
        "-n", NETWORK,
        "-o", trips,
        "-r", routes,
        "-b", "0",
        "-e", str(duration),
        "--period", *map(str, periods),
        "--seed", str(seed),
        "--vehicle-class", "passenger"
    ], folder / "route_generation.log")

    root = ET.Element("additional")

    ET.SubElement(root, "edgeData", {
        "id": "traffic_metrics",
        "period": "60",
        "file": str(metrics),
        "excludeEmpty": "true",
        "withInternal": "false"
    })

    ET.ElementTree(root).write(
        additional,
        encoding="UTF-8",
        xml_declaration=True
    )

    print("Running SUMO simulation...", flush=True)

    run_command([
        SUMO_BINARY,
        "--net-file", NETWORK,
        "--route-files", routes,
        "--additional-files", additional,
        "--begin", "0",
        "--end", str(duration),
        "--step-length", "1",
        "--seed", str(seed),
        "--summary-output", folder / "summary.xml",
        "--statistic-output", folder / "statistics.xml",
        "--no-step-log", "true",
        "--duration-log.statistics", "true"
    ], folder / "simulation.log")

    intervals = 0
    records = 0

    for _, element in SafeET.iterparse(metrics, events=("end",)):
        if element.tag == "edge":
            records += 1
            element.clear()
        elif element.tag == "interval":
            intervals += 1
            element.clear()

    metadata = {
        "scenario": name,
        "seed": seed,
        "duration_seconds": duration,
        "departure_period": period,
        "intervals": intervals,
        "records": records,
        "source": "SUMO simulation",
        "network_sha256": hashlib.sha256(NETWORK.read_bytes()).hexdigest(),
        "network_file": NETWORK.name,
        "runtime_seconds": round(time.time() - started, 2)
    }

    (folder / "metadata.json").write_text(
        json.dumps(metadata, indent=2)
    )

    print("Completed:", name, flush=True)
    print("Intervals:", intervals, flush=True)
    print("Traffic records:", records, flush=True)
    print("Runtime:", metadata["runtime_seconds"], "seconds", flush=True)


def main():
    global NETWORK, OUTPUT
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scenario",
        choices=["all", *SCENARIOS.keys()],
        default="all"
    )

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--duration", type=int, default=DURATION)

    parser.add_argument('--network', type=Path, default=NETWORK)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    NETWORK = args.network.resolve()
    OUTPUT = args.output.resolve()
    if not NETWORK.is_file():
        parser.error('Network file does not exist')

    if args.duration <= 0:
        parser.error("Duration must be positive")

    selected = (
        SCENARIOS.items()
        if args.scenario == "all"
        else [(args.scenario, SCENARIOS[args.scenario])]
    )

    print("UrbanTwinAI Simulation Generator")
    print("=" * 45)

    for name, period in selected:
        generate(name, period, args.seed, args.duration)

    print("\nAll selected simulations completed.")


if __name__ == "__main__":
    main()
