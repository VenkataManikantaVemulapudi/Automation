"""
main.py

Entry point for the Interop Automation Framework.
"""


from cli import (
    parse_args,
    parse_test
)

from interop import Interop

from throughput import ThroughputTest


# ==========================================================
# Execute One Test
# ==========================================================

def execute_test(
    interop,
    test_args,
    index,
    total
):

    # ------------------------------------------------------
    # Update current arguments
    # ------------------------------------------------------

    interop.args = test_args

    # ------------------------------------------------------
    # Create fresh test window
    # ------------------------------------------------------

    interop.create_new_test()

    # ------------------------------------------------------
    # Prepare devices
    # ------------------------------------------------------

    interop.clear_selected_devices()

    interop.filter_devices()

    interop.select_all_devices()

    selected = (
        interop.get_selected_device_count()
    )

    if selected == 0:

        print(
            f"⚠ No {test_args.os} "
            f"devices available."
        )

        return False

    # ------------------------------------------------------
    # Test Information
    # ------------------------------------------------------

    print()

    print(
        f"Running Test "
        f"{index} of {total}"
    )

    print(
        f"Command   : "
        f"{test_args.command}"
    )

    print(
        f"Traffic   : "
        f"{test_args.type.upper()}"
    )

    print(
        f"Direction : "
        f"{test_args.direction.upper()}"
    )

    print(
        f"Duration  : "
        f"{test_args.duration} min"
    )

    # ------------------------------------------------------
    # Execute Throughput
    # ------------------------------------------------------

    if test_args.command == "throughput":

        ThroughputTest(
            interop,
            test_args
        ).run()

        return True

    # ------------------------------------------------------
    # Unsupported Test
    # ------------------------------------------------------

    print(
        f"⚠ Test "
        f"'{test_args.command}' "
        f"is not implemented yet."
    )

    return False


# ==========================================================
# Prepare Test Slot
# ==========================================================

def prepare_test_slot(
    interop,
    remaining_tests
):

    """
    Prepare the WebUI to start ONE test.

    Rules:

    1. Check ONLY the last test tab.
    2. If its spinner is active:
       a test is running.
    3. Wait for that test to finish.
    4. Check instance count.
    5. If a slot exists:
       proceed.
    6. If no slot exists:
       clean completed instances.
    """

    while True:

        # ==================================================
        # STEP 1
        # Check whether last test is running
        # ==================================================

        running = (
            interop.is_last_test_running()
        )

        # --------------------------------------------------
        # Running test found
        # --------------------------------------------------

        if running:

            print()
            print(
                "⚠ A test is currently running."
            )

            interop.wait_for_last_test_completion()

            # Check again after completion.
            continue

        # ==================================================
        # STEP 2
        # No test is running.
        #
        # Now check instance slots.
        # ==================================================

        available = (
            interop.get_available_test_slots()
        )

        # --------------------------------------------------
        # Slot available
        # --------------------------------------------------

        if available > 0:

            print()
            print(
                "✓ No test is running."
            )

            print(
                f"✓ {available} "
                f"test slot(s) available."
            )

            print(
                "✓ Ready to start next test."
            )

            return

        # ==================================================
        # STEP 3
        # No slot available
        # ==================================================

        print()
        print(
            "⚠ Maximum test instance "
            "limit reached."
        )

        print(
            "No test is currently running."
        )

        print(
            "Completed test instances must "
            "be saved/deleted before continuing."
        )

        # --------------------------------------------------
        # Completed tests are ONLY used for cleanup.
        # --------------------------------------------------

        completed_count = (
            interop.get_completed_test_count()
        )

        if completed_count == 0:

            raise RuntimeError(
                "No test is running and no "
                "test instance slot is available, "
                "but no completed test instances "
                "were detected for cleanup."
            )

        # --------------------------------------------------
        # Ask user to save/delete reports
        # --------------------------------------------------

        interop.wait_for_report_cleanup(
            completed_count=completed_count,
            remaining_count=remaining_tests
        )

        # --------------------------------------------------
        # Loop again and re-check state.
        # --------------------------------------------------


# ==========================================================
# Run One-Test Batch
# ==========================================================

def run_batch(
    interop,
    tests,
    start_index
):

    remaining_tests = (
        len(tests) - start_index
    )

    # ------------------------------------------------------
    # Prepare slot
    #
    # This guarantees:
    #
    #   no test running
    #   AND
    #   at least one slot available
    #
    # before starting the next test.
    # ------------------------------------------------------

    prepare_test_slot(
        interop,
        remaining_tests
    )

    # ------------------------------------------------------
    # IMPORTANT:
    #
    # We deliberately execute ONLY ONE test.
    #
    # Even though WebUI supports 10 stored
    # instances, only one test is allowed to
    # run at a time.
    # ------------------------------------------------------

    position = start_index

    test_args = tests[
        position
    ]

    print()
    print(
        "=" * 60
    )

    print(
        "STARTING TEST"
    )

    print(
        "=" * 60
    )

    print(
        f"Test      : "
        f"{position + 1} of {len(tests)}"
    )

    print(
        "Execution : "
        "ONE TEST AT A TIME"
    )

    print(
        "=" * 60
    )

    success = execute_test(
        interop,
        test_args,
        position + 1,
        len(tests)
    )

    if success:

        print()
        print(
            "✓ Test execution completed."
        )

    else:

        print()
        print(
            "⚠ Test execution was not successful."
        )

    # ------------------------------------------------------
    # Move to next test
    # ------------------------------------------------------

    return (
        position + 1
    )


# ==========================================================
# Run Test Group
# ==========================================================

def run_test_group(
    interop,
    os_name,
    tests
):

    print()
    print(
        "=" * 60
    )

    print(
        f"OS GROUP : "
        f"{os_name.upper()}"
    )

    print(
        "=" * 60
    )

    current_index = 0

    total_tests = len(tests)

    # ------------------------------------------------------
    # Execute until all tests are completed
    # ------------------------------------------------------

    while current_index < total_tests:

        current_index = run_batch(
            interop,
            tests,
            current_index
        )

        remaining = (
            total_tests -
            current_index
        )

        # --------------------------------------------------
        # All tests completed
        # --------------------------------------------------

        if remaining == 0:

            print()
            print(
                f"✓ All {total_tests} "
                f"{os_name} test(s) completed."
            )

            break

        # --------------------------------------------------
        # Tests remain
        # --------------------------------------------------

        print()
        print(
            "=" * 60
        )

        print(
            "TESTS REMAIN"
        )

        print(
            "=" * 60
        )

        print(
            f"Remaining Tests : "
            f"{remaining}"
        )

        print(
            "The next test will start only "
            "after the previous test is no "
            "longer running."
        )

        print(
            "=" * 60
        )


# ==========================================================
# Main
# ==========================================================

def main():

    # ------------------------------------------------------
    # Parse CLI arguments
    # ------------------------------------------------------

    args = parse_args()

    # ------------------------------------------------------
    # Start browser session
    # ------------------------------------------------------

    interop = Interop(
        args
    )

    try:

        interop.start()

        # ==================================================
        # Execute Queue
        # ==================================================

        while True:

            # --------------------------------------------------
            # Parse all queued commands
            # --------------------------------------------------

            all_groups = {}

            for command in args.test:

                test_groups = parse_test(
                    command,
                    args
                )

                for (
                    os_name,
                    tests
                ) in test_groups.items():

                    all_groups.setdefault(
                        os_name,
                        []
                    ).extend(
                        tests
                    )

            # --------------------------------------------------
            # Execute each OS group
            # --------------------------------------------------

            for (
                os_name,
                tests
            ) in all_groups.items():

                run_test_group(
                    interop,
                    os_name,
                    tests
                )

            # ==================================================
            # Queue Complete
            # ==================================================

            print()
            print(
                "=" * 60
            )

            print(
                "ALL QUEUED TESTS COMPLETED"
            )

            print(
                "=" * 60
            )

            print()
            print(
                "1. Add another test"
            )

            print(
                "2. Exit"
            )

            print()

            choice = input(
                "> "
            ).strip()

            # --------------------------------------------------
            # Exit
            # --------------------------------------------------

            if choice == "2":

                break

            # --------------------------------------------------
            # Add another test
            # --------------------------------------------------

            elif choice == "1":

                command = input(
                    "\nEnter test command:\n> "
                ).strip()

                if not command:

                    print(
                        "No command entered."
                    )

                    continue

                args.test = [
                    command
                ]

            # --------------------------------------------------
            # Invalid
            # --------------------------------------------------

            else:

                print(
                    "Invalid choice."
                )

    except KeyboardInterrupt:

        print()
        print()
        print(
            "⚠ Automation interrupted by user."
        )

    finally:

        interop.close()


# ==========================================================
# Entry Point
# ==========================================================

if __name__ == "__main__":

    main()