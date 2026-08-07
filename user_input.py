"""
user_input.py

Collects all user inputs required to run the automation.
"""


def get_user_input():
    """Collect user inputs and return them as a dictionary."""

    print("=" * 60)
    print("INTEROP AUTOMATION FRAMEWORK")
    print("=" * 60)
    print()

    # ---------------------------------
    # WebUI IP 
    # ---------------------------------

    webui_ip = input("WebUI IP      : ").strip()

    # ---------------------------------
    # Upstream IP
    # ---------------------------------

    upstream_ip = input("Upstream IP   : ").strip()

    while True:

        print()
        print("=" * 60)
        print("TARGET DEVICES")
        print("=" * 60)
        print("1. Android")
        print("2. Windows")
        print("3. Linux")
        print("4. Mac")
        print("5. All Devices")
        print("6. Exit")

        device_choice = input("Choice : ").strip()

        device_map = {
            "1": "Android",
            "2": "Windows",
            "3": "Linux",
            "4": "Mac",
            "5": "All Devices",
        }

        if device_choice == "6":
            raise SystemExit

        if device_choice not in device_map:
            print("\nInvalid choice. Please try again.")
            continue

        target_os = device_map[device_choice]

        # ------------------------------
        # Test Menu
        # ------------------------------

        while True:

            print()
            print("=" * 60)
            print("TARGET TESTS")
            print("=" * 60)
            print("1. Throughput")
            print("2. YouTube Streaming")
            print("3. Video Streaming")
            print("4. Mixed Traffic")
            print("0. Back")
            print("-1. Exit")

            test_choice = input("Choice : ").strip()

            test_map = {
                "1": "Throughput",
                "2": "YouTube Streaming",
                "3": "Video Streaming",
                "4": "Mixed Traffic",
            }

            if test_choice == "-1":
                raise SystemExit

            if test_choice == "0":
                break

            if test_choice not in test_map:
                print("\nInvalid choice. Please try again.")
                continue

            selected_test = test_map[test_choice]

            return {
                "webui_ip": webui_ip,
                "upstream_ip": upstream_ip,
                "target_os": target_os,
                "selected_test": selected_test,
            }