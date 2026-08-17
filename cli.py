"""
cli.py

Handles command-line argument parsing
for the Interop Automation Framework.
"""

import argparse
import copy
import shlex

from itertools import product

from defaults import DEFAULTS


# ==========================================================
# Global Parser
# ==========================================================

def parse_args():

    parser = argparse.ArgumentParser(
        prog="automation",
        description="Interop Automation Framework",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:

Run one throughput test:

python main.py --webui 192.168.212.174 --upstream 172.16.0.1 ^
--test "throughput --os android"


Run all TCP/UDP combinations:

python main.py --webui 192.168.212.174 --upstream 172.16.0.1 ^
--test "throughput --os all --type tcp,udp --direction dl,ul,bi"


Queue multiple tests:

python main.py --webui 192.168.212.174 --upstream 172.16.0.1 ^
--test "throughput --os android" ^
--test "throughput --os windows"
"""
    )

    # ======================================================
    # Session Options
    # ======================================================

    session = parser.add_argument_group(
        "Session"
    )

    session.add_argument(
        "--webui",
        required=True,
        metavar="IP",
        help="Interop WebUI IP address"
    )

    session.add_argument(
        "--upstream",
        required=True,
        metavar="IP",
        help="LANforge upstream port IP"
    )

    # ======================================================
    # Test Queue
    # ======================================================

    queue = parser.add_argument_group(
        "Test Queue"
    )

    queue.add_argument(
        "--test",
        action="append",
        required=True,
        metavar='"COMMAND"',
        help=(
            "Test command.\n"
            'Example:\n'
            '  --test "throughput --os android --duration 180"\n'
            "\n"
            "Can be specified multiple times."
        )
    )

    return parser.parse_args()


# ==========================================================
# Parse Individual Test
# ==========================================================

def parse_test(
    command,
    global_args
):

    tokens = shlex.split(
        command
    )

    parser = argparse.ArgumentParser(
        prog="test",
        add_help=False
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # ======================================================
    # Throughput
    # ======================================================

    throughput = subparsers.add_parser(
        "throughput",
        add_help=False
    )

    throughput.add_argument(
        "--os",
        default=DEFAULTS["os"],
        help="android, windows, linux, mac or all"
    )

    throughput.add_argument(
        "--duration",
        default=str(
            DEFAULTS["duration"]
        ),
        help="Duration in minutes"
    )

    throughput.add_argument(
        "--type",
        default=DEFAULTS["traffic_type"],
        help="tcp or udp"
    )

    throughput.add_argument(
        "--direction",
        default=DEFAULTS["traffic_direction"],
        help="dl, ul or bi"
    )

    throughput.add_argument(
        "--rate",
        default=str(
            DEFAULTS["rate"]
        ),
        help="Traffic rate in Mbps"
    )

    throughput.add_argument(
        "--packet",
        default=str(
            DEFAULTS["packet_size"]
        ),
        help="Packet size in bytes"
    )

    throughput.add_argument(
        "--load",
        default=DEFAULTS["load_type"],
        help="per-client or intended"
    )

    throughput.add_argument(
        "--increment-capacity",
        default=DEFAULTS["increment_capacity"],
        help="Increment capacity"
    )

    throughput.add_argument(
        "--repeat",
        default=str(
            DEFAULTS["repeat"]
        ),
        help="Repeat count"
    )

    args = parser.parse_args(
        tokens
    )

    return expand_test_args(
        args,
        global_args
    )


# ==========================================================
# Expand Test Combinations
# ==========================================================

def expand_test_args(
    args,
    global_args
):

    def values(value):

        if value is None:
            return [None]

        if isinstance(value, str):

            return [
                item.strip()
                for item in value.split(",")
                if item.strip()
            ]

        return [value]

    os_list = values(
        args.os
    )

    duration_list = values(
        args.duration
    )

    type_list = values(
        args.type
    )

    direction_list = values(
        args.direction
    )

    rate_list = values(
        args.rate
    )

    packet_list = values(
        args.packet
    )

    load_list = values(
        args.load
    )

    increment_list = values(
        args.increment_capacity
    )

    repeat_list = values(
        args.repeat
    )

    # ======================================================
    # Group tests by OS
    # ======================================================

    groups = {}

    for (
        os_name,
        duration,
        traffic_type,
        direction,
        rate,
        packet,
        load,
        increment,
        repeat

    ) in product(

        os_list,
        duration_list,
        type_list,
        direction_list,
        rate_list,
        packet_list,
        load_list,
        increment_list,
        repeat_list
    ):

        test = copy.deepcopy(
            args
        )

        test.os = os_name

        test.duration = int(
            duration
        )

        test.type = traffic_type

        test.direction = direction

        test.rate = int(
            rate
        )

        test.packet = int(
            packet
        )

        test.load = load

        test.increment_capacity = (
            increment
        )

        test.repeat = int(
            repeat
        )

        # --------------------------------------------------
        # Session information
        # --------------------------------------------------

        test.webui = (
            global_args.webui
        )

        test.upstream = (
            global_args.upstream
        )

        groups.setdefault(
            os_name,
            []
        ).append(
            test
        )

    return groups