
import re
import json
from pathlib import Path

VCD_FILE = Path("Simulation/traffic_light.vcd")
JSON_FILE = Path("Simulation/traffic_data.json")

SIGNALS = [
    "ns_red",
    "ns_yellow",
    "ns_green",
    "ew_red",
    "ew_yellow",
    "ew_green"
]

TIME_UNITS = {
    "s": 1,
    "ms": 1e-3,
    "us": 1e-6,
    "ns": 1e-9,
    "ps": 1e-12,
    "fs": 1e-15
}


def convert_vcd():

    if not VCD_FILE.exists():
        raise FileNotFoundError(
            f"VCD file not found: {VCD_FILE}"
        )

    text = VCD_FILE.read_text(encoding="utf-8", errors="replace")

    # Automatically detect the VCD timescale.
    timescale_match = re.search(
        r"\$timescale\s*(\d+)\s*(s|ms|us|ns|ps|fs)\s*\$end",
        text,
        re.DOTALL
    )

    if not timescale_match:
        raise ValueError("Could not detect VCD timescale.")

    timescale = int(timescale_match.group(1))
    unit = timescale_match.group(2)

    seconds_per_tick = timescale * TIME_UNITS[unit]

    print("VCD timescale:", timescale, unit)

    # Find the identifiers corresponding to our six outputs.
    identifiers = {}
    lines = text.splitlines()

    in_header = True
    current_time = 0

    values = {
        name: 0 for name in SIGNALS
    }

    events = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Read signal declarations.
        if in_header:

            match = re.match(
                r"\$var\s+\S+\s+\d+\s+(\S+)\s+(\S+)",
                line
            )

            if match:
                code, name = match.groups()

                if name in SIGNALS and name not in identifiers:
                    identifiers[name] = code

            if "$enddefinitions" in line:
                in_header = False

            continue

        # Read simulation timestamp.
        if line.startswith("#"):

            current_time = int(line[1:])
            continue

        changed = False

        # Read single-bit signal changes.
        match = re.match(
            r"([01xXzZ])(\S+)",
            line
        )

        if match:

            bit, code = match.groups()

            for name, identifier in identifiers.items():

                if code == identifier:

                    new_value = 1 if bit == "1" else 0

                    if values[name] != new_value:
                        values[name] = new_value
                        changed = True

        # Read vector signal changes if present.
        match = re.match(
            r"[bB]([01xXzZ]+)\s+(\S+)",
            line
        )

        if match:

            bits, code = match.groups()

            for name, identifier in identifiers.items():

                if code == identifier:

                    new_value = 1 if "1" in bits else 0

                    if values[name] != new_value:
                        values[name] = new_value
                        changed = True

        # Record only actual output changes.
        if changed:

            snapshot = {
                name: values[name]
                for name in SIGNALS
            }

            events.append({
                "time": current_time * seconds_per_tick,
                "signals": snapshot
            })

    # Verify that all required signals were found.
    missing = set(SIGNALS) - set(identifiers)

    if missing:
        raise ValueError(
            "Missing VCD signals: "
            + ", ".join(sorted(missing))
        )

    if not events:
        raise ValueError("No signal transitions were recorded.")

    # Save the converted data.
    JSON_FILE.write_text(
        json.dumps(events, indent=2),
        encoding="utf-8"
    )

    print("\n===================================")
    print(" VCD CONVERSION SUCCESSFUL")
    print("===================================")
    print("Signals found:", len(identifiers))
    print("Recorded transitions:", len(events))
    print("First timestamp:", events[0]["time"], "seconds")
    print("Last timestamp:", events[-1]["time"], "seconds")
    print("Output file:", JSON_FILE)
    print("===================================")


if __name__ == "__main__":
    convert_vcd()
