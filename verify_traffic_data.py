
import re
import sys

VCD_FILE = "Simulation/traffic_light.vcd"

SIGNALS = [
    "ns_red", "ns_yellow", "ns_green",
    "ew_red", "ew_yellow", "ew_green"
]

VALID_STATES = {
    (0, 0, 1, 1, 0, 0): "North-South GREEN",
    (0, 1, 0, 1, 0, 0): "North-South YELLOW",
    (1, 0, 0, 1, 0, 0): "ALL RED",
    (1, 0, 0, 0, 0, 1): "East-West GREEN",
    (1, 0, 0, 0, 1, 0): "East-West YELLOW",
}


def read_vcd(filename):
    with open(filename, "r") as f:
        content = f.read()

    # Read VCD timescale
    match = re.search(
        r"\$timescale\s+(\d+)\s*(s|ms|us|ns|ps|fs)\s+\$end",
        content
    )

    if not match:
        raise ValueError("Could not determine VCD timescale.")

    scale_value = int(match.group(1))
    scale_unit = match.group(2)

    unit_seconds = {
        "s": 1,
        "ms": 1e-3,
        "us": 1e-6,
        "ns": 1e-9,
        "ps": 1e-12,
        "fs": 1e-15
    }

    time_scale = scale_value * unit_seconds[scale_unit]

    if "$enddefinitions $end" not in content:
        raise ValueError("VCD header is incomplete.")

    header, body = content.split("$enddefinitions $end", 1)

    id_to_signal = {}

    # CORRECT ORDER:
    # $var type width identifier signal_name $end
    for line in header.splitlines():
        parts = line.strip().split()

        if len(parts) >= 6 and parts[0] == "$var":
            identifier = parts[3]
            signal_name = parts[4]

            if signal_name in SIGNALS:
                id_to_signal[identifier] = signal_name

    missing = set(SIGNALS) - set(id_to_signal.values())

    if missing:
        raise ValueError(
            "Missing signals in VCD: " + ", ".join(sorted(missing))
        )

    values = {name: None for name in SIGNALS}
    events = []

    current_time = 0
    changes_at_time = False

    def save_timestamp():
        if changes_at_time and all(
            values[name] is not None for name in SIGNALS
        ):
            state = tuple(values[name] for name in SIGNALS)
            events.append((current_time * time_scale, state))

    # Read signal changes and group changes by timestamp
    for line in body.splitlines():
        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            save_timestamp()
            current_time = int(line[1:])
            changes_at_time = False
            continue

        if line[0] in "01xXzZ":
            value = line[0].lower()
            identifier = line[1:]

        elif line[0] in "bB":
            parts = line[1:].split()

            if len(parts) != 2:
                continue

            value, identifier = parts
            value = value.lower()

        else:
            continue

        if identifier not in id_to_signal:
            continue

        signal = id_to_signal[identifier]

        if value in ("0", "1"):
            values[signal] = int(value)
        else:
            values[signal] = None

        changes_at_time = True

    save_timestamp()

    return events


def main():
    print("================================")
    print(" TRAFFIC CONTROLLER VERIFICATION")
    print("================================")

    try:
        events = read_vcd(VCD_FILE)

    except Exception as error:
        print("ERROR:", error)
        sys.exit(1)

    if not events:
        print("ERROR: No usable signal events found.")
        sys.exit(1)

    invalid = []
    distinct_states = set()

    for timestamp, state in events:
        state_name = VALID_STATES.get(state)

        if state_name is None:
            invalid.append((timestamp, state))

        else:
            distinct_states.add(state_name)

    print("Events checked:", len(events))
    print("Distinct valid states:", len(distinct_states))

    for state in VALID_STATES.values():
        if state in distinct_states:
            print("State:", state)

    missing_states = set(VALID_STATES.values()) - distinct_states

    if invalid:
        print("\nVERIFICATION FAILED!")

        for timestamp, state in invalid[:20]:
            print(
                f"Invalid state at {timestamp:.9g} seconds: {state}"
            )

        if len(invalid) > 20:
            print("Additional invalid events:", len(invalid) - 20)

        sys.exit(1)

    if missing_states:
        print("\nVERIFICATION INCOMPLETE!")
        print("States not observed:", ", ".join(sorted(missing_states)))
        sys.exit(1)

    print("\nVERIFICATION PASSED!")
    print("All five expected traffic-light states were observed.")
    print("No conflicting signal combinations detected.")


if __name__ == "__main__":
    main()
