from user_input import get_user_input
from interop_webui import InteropWebUI


def main():

    config = get_user_input()

    interop = InteropWebUI(config)

    try:

        interop.start_browser()

        interop.open_webui()

        interop.login()

        interop.connect_lanforge()

        interop.open_testing_page()

        interop.create_new_test()

        interop.filter_devices(
            config["target_os"]
        )

        interop.select_all_devices()

        interop.open_test(
            config["selected_test"]
        )

        # Configure test
        if config["selected_test"] == "Throughput":
            interop.configure_throughput()

        print()
        print("Ready to start the test.")

        input("\nPress Enter to close browser...")

    finally:

        interop.close()


if __name__ == "__main__":
    main()