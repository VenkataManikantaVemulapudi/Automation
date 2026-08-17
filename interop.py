"""
interop.py

Handles Interop WebUI automation.
"""


from datetime import datetime

from playwright.sync_api import (
    sync_playwright
)


class Interop:

    # ==========================================================
    # WebUI Maximum Test Instances
    # ==========================================================

    MAX_TEST_INSTANCES = 10

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(
        self,
        args
    ):

        self.args = args

        self.playwright = None

        self.browser = None

        self.context = None

        self.page = None

    # ==========================================================
    # Start Automation
    # ==========================================================

    def start(self):

        self.start_browser()

        self.open_webui()

        self.login()

        self.connect_lanforge()

        self.open_testing_page()

    # ==========================================================
    # Browser
    # ==========================================================

    def start_browser(self):

        self.playwright = (
            sync_playwright().start()
        )

        self.browser = (
            self.playwright.firefox.launch(
                headless=False,
                slow_mo=300
            )
        )

        self.context = (
            self.browser.new_context()
        )

        self.page = (
            self.context.new_page()
        )

        print(
            "✓ Browser Started"
        )

    # ==========================================================
    # Open WebUI
    # ==========================================================

    def open_webui(self):

        url = (
            self.args.webui
            .strip()
        )

        if not url.startswith(
            (
                "http://",
                "https://"
            )
        ):

            url = (
                f"http://{url}"
            )

        if ":5454" not in url:

            url += ":5454"

        if not url.endswith("/"):

            url += "/"

        self.page.goto(
            url
        )

        print(
            "✓ WebUI Opened"
        )

    # ==========================================================
    # Login
    # ==========================================================

    def login(self):

        self.page.locator(
            "#interop_label_div"
        ).click()

        self.page.get_by_role(
            "textbox",
            name="E-mail"
        ).fill(
            "tester@lanforge.com"
        )

        self.page.get_by_role(
            "textbox",
            name="password"
        ).fill(
            "lanforge"
        )

        self.page.get_by_role(
            "button",
            name="Sign In"
        ).click()

        self.page.wait_for_selector(
            "#search_ip"
        )

        print(
            "✓ Login Successful"
        )

    # ==========================================================
    # Connect LANforge
    # ==========================================================

    def connect_lanforge(self):

        self.page.locator(
            "#search_ip"
        ).fill(
            self.args.webui
        )

        self.page.get_by_role(
            "button",
            name="Connect"
        ).click()

        self.page.wait_for_selector(
            ".phone_card"
        )

        print(
            "✓ LANforge Connected"
        )

    # ==========================================================
    # Open Testing Page
    # ==========================================================

    def open_testing_page(self):

        self.page.locator(
            "#dashboard_test"
        ).click()

        self.page.wait_for_timeout(
            1000
        )

        print(
            "✓ Testing Page Opened"
        )

    # ==========================================================
    # Get Existing Test Instance Count
    # ==========================================================

    def get_test_instance_count(self):

        tabs = self.page.locator(
            "button.tabsbutton"
        )

        count = 0

        for i in range(
            tabs.count()
        ):

            tab = tabs.nth(i)

            try:

                if tab.is_visible():

                    count += 1

            except Exception:

                continue

        return count

    # ==========================================================
    # Get Last Test Instance
    # ==========================================================

    def get_last_test_instance(self):

        """
        Returns the LAST test instance before '+'.

        The '+' button is not treated as a test instance.
        """

        tabs = self.page.locator(
            "button.tabsbutton"
        )

        count = tabs.count()

        if count == 0:

            return None

        # Scan backwards so the last visible
        # test instance is returned.
        for i in range(
            count - 1,
            -1,
            -1
        ):

            tab = tabs.nth(i)

            try:

                if not tab.is_visible():
                    continue

            except Exception:

                continue

            instance_name = (
                tab.get_attribute(
                    "data-div"
                )
            )

            if instance_name:

                return {
                    "tab": tab,
                    "instance_name":
                        instance_name
                }

        return None

    # ==========================================================
    # Check Last Test Running
    # ==========================================================

    def is_last_test_running(self):

        """
        IMPORTANT:

        Only the LAST test instance is checked.

        Running state is determined by the spinner
        associated with that last test.

        Spinner visible -> running
        Spinner hidden  -> not running
        """

        last_test = (
            self.get_last_test_instance()
        )

        if not last_test:

            print(
                "No existing test instances found."
            )

            return False

        instance_name = (
            last_test[
                "instance_name"
            ]
        )

        print(
            f"Last Test Instance : "
            f"{instance_name}"
        )

        spinner = self.page.locator(
            f'i[data-spinner_div="{instance_name}"]'
        )

        if spinner.count() == 0:

            print(
                "Spinner             : "
                "Not Found"
            )

            print(
                "Test Running        : NO"
            )

            return False

        try:

            visible = spinner.evaluate(
                """
                element => {

                    const style =
                        getComputedStyle(
                            element
                        );

                    return (
                        style.display !== "none" &&
                        style.visibility !== "hidden" &&
                        style.opacity !== "0"
                    );
                }
                """
            )

        except Exception:

            return False

        if visible:

            print(
                "Spinner             : "
                "Visible"
            )

            print(
                "Test Running        : YES"
            )

            return True

        print(
            "Spinner             : "
            "Hidden"
        )

        print(
            "Test Running        : NO"
        )

        return False

    # ==========================================================
    # Wait For Last Test Completion
    # ==========================================================

    def wait_for_last_test_completion(
        self,
        timeout=900000
    ):

        """
        Wait only for the LAST test.

        Default timeout:
            15 minutes
        """

        last_test = (
            self.get_last_test_instance()
        )

        if not last_test:

            print(
                "✓ No test is running."
            )

            return

        instance_name = (
            last_test[
                "instance_name"
            ]
        )

        spinner = self.page.locator(
            f'i[data-spinner_div="{instance_name}"]'
        )

        if spinner.count() == 0:

            print(
                "✓ Last test is not running."
            )

            return

        try:

            running = spinner.evaluate(
                """
                element => {

                    const style =
                        getComputedStyle(
                            element
                        );

                    return (
                        style.display !== "none" &&
                        style.visibility !== "hidden" &&
                        style.opacity !== "0"
                    );
                }
                """
            )

        except Exception:

            running = False

        if not running:

            print(
                "✓ Last test is not running."
            )

            return

        print()
        print(
            "⚠ A test is currently running."
        )

        print(
            f"  Instance : "
            f"{instance_name}"
        )

        print(
            "Waiting for the running "
            "test to complete..."
        )

        self.page.wait_for_function(
            """
            (instance) => {

                const spinner =
                    document.querySelector(
                        `i[data-spinner_div="${instance}"]`
                    );

                if (!spinner) {
                    return true;
                }

                const style =
                    getComputedStyle(
                        spinner
                    );

                return (
                    style.display === "none" ||
                    style.visibility === "hidden" ||
                    style.opacity === "0"
                );
            }
            """,
            arg=instance_name,
            timeout=timeout
        )

        print(
            "✓ Running test completed"
        )

    # ==========================================================
    # Get Available Test Slots
    # ==========================================================

    def get_available_test_slots(self):

        existing = (
            self.get_test_instance_count()
        )

        available = (
            self.MAX_TEST_INSTANCES -
            existing
        )

        if available < 0:

            available = 0

        print()
        print(
            "-" * 60
        )

        print(
            f"Existing Test Instances : "
            f"{existing}"
        )

        print(
            f"Maximum Instances       : "
            f"{self.MAX_TEST_INSTANCES}"
        )

        print(
            f"Available Slots         : "
            f"{available}"
        )

        print(
            "-" * 60
        )

        return available

    # ==========================================================
    # Print Test Instance Status
    # ==========================================================

    def print_test_instance_status(self):

        total = (
            self.get_test_instance_count()
        )

        available = (
            self.MAX_TEST_INSTANCES -
            total
        )

        if available < 0:

            available = 0

        running = (
            self.is_last_test_running()
        )

        print()
        print(
            "=" * 60
        )

        print(
            "TEST INSTANCE STATUS"
        )

        print(
            "=" * 60
        )

        print(
            f"Total Instances     : "
            f"{total}"
        )

        print(
            f"Last Test Running   : "
            f"{'YES' if running else 'NO'}"
        )

        print(
            f"Available Slots     : "
            f"{available}"
        )

        print(
            "=" * 60
        )

        return {
            "total": total,
            "running": running,
            "available": available
        }

    # ==========================================================
    # Create New Test
    # ==========================================================

    def create_new_test(self):

        plus = self.page.locator(
            "#add_further_test"
        )

        plus.wait_for(
            state="visible"
        )

        plus.click()

        self.page.wait_for_timeout(
            1000
        )

        print(
            "✓ New Test Window Opened"
        )

    # ==========================================================
    # Device Filter
    # ==========================================================

    def filter_devices(self):

        filter_map = {

            "all":
                "All",

            "android":
                "android",

            "windows":
                "Windows",

            "linux":
                "Linux",

            "mac":
                "Mac",
        }

        if self.args.os not in filter_map:

            raise ValueError(
                f"Unsupported OS: "
                f"{self.args.os}"
            )

        option = filter_map[
            self.args.os
        ]

        filters = self.page.locator(
            "#testing_page_filter"
        )

        count = filters.count()

        print(
            f"Found {count} filter(s)"
        )

        for i in range(count):

            filter_locator = (
                filters.nth(i)
            )

            try:

                visible = (
                    filter_locator.is_visible()
                )

            except Exception:

                continue

            print(
                f"Filter {i}: "
                f"visible={visible}"
            )

            if visible:

                filter_locator.select_option(
                    option
                )

                self.page.wait_for_timeout(
                    500
                )

                print(
                    f"✓ "
                    f"{self.args.os.capitalize()} "
                    f"Filter Applied"
                )

                return

        raise Exception(
            "No visible "
            "testing_page_filter found."
        )

    # ==========================================================
    # Select Devices
    # ==========================================================

    def select_all_devices(self):

        button = self.page.locator(
            "#select_all_test_mobiles"
        )

        button.wait_for(
            state="visible"
        )

        button.click()

        self.page.wait_for_timeout(
            500
        )

        print(
            "✓ All Devices Selected"
        )

    # ==========================================================
    # Clear Selected Devices
    # ==========================================================

    def clear_selected_devices(self):

        self.page.wait_for_selector(
            "#Test_ALL",
            state="attached"
        )

        text = (
            self.page.locator(
                "#Test_ALL"
            )
            .text_content()
            .strip()
        )

        try:

            selected = int(
                text
                .replace("(", "")
                .replace(")", "")
            )

        except ValueError:

            selected = 0

        if selected == 0:

            return

        print(
            f"Clearing "
            f"{selected} selected device(s)..."
        )

        self.page.locator(
            "#select_all_test_mobiles"
        ).click()

        self.page.wait_for_function(
            """
            () => {

                const e =
                    document.querySelector(
                        "#Test_ALL"
                    );

                return (
                    e &&
                    e.textContent.trim() === "(0)"
                );
            }
            """
        )

        print(
            "✓ All Devices Deselected"
        )

    # ==========================================================
    # Get Selected Device Count
    # ==========================================================

    def get_selected_device_count(self):

        self.page.wait_for_selector(
            "#Test_ALL"
        )

        text = (
            self.page.locator(
                "#Test_ALL"
            )
            .text_content()
            .strip()
        )

        count = int(
            text
            .replace("(", "")
            .replace(")", "")
        )

        print(
            f"Selected Devices : "
            f"{count}"
        )

        return count

    # ==========================================================
    # Open Required Test
    # ==========================================================

    def open_test(
        self,
        test_name
    ):

        test_map = {

            "Throughput":
                "#Throuhput_test_actionbtn",

            "Interoperability":
                "#Interopability_test_actionbtn",

            "Real Browser":
                "#Real_Browser_test_actionbtn",

            "Video Streaming":
                "#Video_Streaming_test_actionbtn",

            "QoS":
                "#qos_test_actionbtn",

            "FTP":
                "#ftp_test_actionbtn",

            "HTTP":
                "#http_test_actionbtn",

            "Multicast":
                "#multicast_test_actionbtn",

            "Speed Test":
                "#speed_test_actionbtn",

            "Ping":
                "#ping_test_actionbtn",

            "Mixed Traffic":
                "#mixed_traffic_test_actionbtn",

            "RVR":
                "#rvr_test_actionbtn",

            "YouTube Streaming":
                "#youtube_test_actionbtn",

            "Zoom Call":
                "#zoom_test_actionbtn",

            "Port Reset":
                "#port_reset_test_actionbtn",

            "Microsoft Teams":
                "#teams_test_actionbtn",
        }

        if test_name not in test_map:

            raise ValueError(
                f"Unsupported test: "
                f"{test_name}"
            )

        selector = test_map[
            test_name
        ]

        self.page.locator(
            selector
        ).click()

        self.page.wait_for_timeout(
            500
        )

        print(
            f"✓ {test_name} Opened"
        )

    # ==========================================================
    # Generate Instance Name
    # ==========================================================

    def generate_instance_name(
        self,
        test_name
    ):

        timestamp = (
            datetime.now().strftime(
                "%d%b%Y_%H%M%S"
            )
        )

        return (
            f"{test_name}_"
            f"{timestamp}"
        )

    # ==========================================================
    # Run Test
    # ==========================================================

    def run_test(self):

        button = self.page.locator(
            "#run_test"
        )

        button.wait_for(
            state="visible"
        )

        button.click()

        print(
            "✓ Test Started"
        )

    # ==========================================================
    # Wait For Test Completion
    # ==========================================================

    def wait_for_test_completion(
        self,
        instance_name
    ):

        # ------------------------------------------------------
        # Wait for spinner to appear
        # ------------------------------------------------------

        self.page.wait_for_function(
            """
            (instance) => {

                const spinner =
                    document.querySelector(
                        `i[data-spinner_div="${instance}"]`
                    );

                if (!spinner) {
                    return false;
                }

                const style =
                    getComputedStyle(
                        spinner
                    );

                return (
                    style.display !== "none" &&
                    style.visibility !== "hidden" &&
                    style.opacity !== "0"
                );
            }
            """,
            arg=instance_name,
            timeout=10000
        )

        print(
            "✓ Test started"
        )

        # ------------------------------------------------------
        # Wait for completion check mark
        # ------------------------------------------------------

        self.page.wait_for_function(
            """
            (instance) => {

                const check =
                    document.querySelector(
                        `i[data-check_div="${instance}"]`
                    );

                if (!check) {
                    return false;
                }

                const style =
                    getComputedStyle(
                        check
                    );

                return (
                    style.display !== "none" &&
                    style.visibility !== "hidden" &&
                    style.opacity !== "0"
                );
            }
            """,
            arg=instance_name,
            timeout=300000
        )

        print(
            "✓ Test completed"
        )

    # ==========================================================
    # Get Completed Test Instance Count
    # ==========================================================

    def get_completed_test_count(self):

        """
        Used ONLY for cleanup.

        This method is NOT used to determine whether
        a test is currently running.
        """

        tabs = self.page.locator(
            "button.tabsbutton"
        )

        completed = 0

        for i in range(
            tabs.count()
        ):

            tab = tabs.nth(i)

            try:

                if not tab.is_visible():
                    continue

            except Exception:

                continue

            instance_name = (
                tab.get_attribute(
                    "data-div"
                )
            )

            if not instance_name:
                continue

            check = self.page.locator(
                f'i[data-check_div="{instance_name}"]'
            )

            if check.count() == 0:
                continue

            try:

                visible = check.evaluate(
                    """
                    element => {

                        const style =
                            getComputedStyle(
                                element
                            );

                        return (
                            style.display !== "none" &&
                            style.visibility !== "hidden" &&
                            style.opacity !== "0"
                        );
                    }
                    """
                )

            except Exception:

                continue

            if visible:

                completed += 1

        print(
            f"Completed Test Instances : "
            f"{completed}"
        )

        return completed

    # ==========================================================
    # Delete Completed Test Instances
    # ==========================================================

    def delete_completed_test_instances(self):

        print()
        print(
            "Deleting completed test instances..."
        )

        deleted = 0

        while True:

            tabs = self.page.locator(
                "button.tabsbutton"
            )

            found_completed = False

            for i in range(
                tabs.count()
            ):

                tab = tabs.nth(i)

                try:

                    if not tab.is_visible():
                        continue

                except Exception:

                    continue

                instance_name = (
                    tab.get_attribute(
                        "data-div"
                    )
                )

                if not instance_name:
                    continue

                check = self.page.locator(
                    f'i[data-check_div="{instance_name}"]'
                )

                if check.count() == 0:
                    continue

                try:

                    completed = check.evaluate(
                        """
                        element => {

                            const style =
                                getComputedStyle(
                                    element
                                );

                            return (
                                style.display !== "none" &&
                                style.visibility !== "hidden" &&
                                style.opacity !== "0"
                            );
                        }
                        """
                    )

                except Exception:

                    continue

                if not completed:
                    continue

                found_completed = True

                print()
                print(
                    f"Deleting completed test: "
                    f"{instance_name}"
                )

                # --------------------------------------------------
                # Select test tab
                # --------------------------------------------------

                tab.click()

                self.page.wait_for_timeout(
                    300
                )

                # --------------------------------------------------
                # Find close button
                # --------------------------------------------------

                close_button = tab.locator(
                    "i.close_tab_button"
                )

                close_button.wait_for(
                    state="visible"
                )

                # --------------------------------------------------
                # Handle confirmation dialog
                # --------------------------------------------------

                def handle_dialog(
                    dialog
                ):

                    print(
                        f"Popup: "
                        f"{dialog.message}"
                    )

                    dialog.accept()

                self.page.once(
                    "dialog",
                    handle_dialog
                )

                # --------------------------------------------------
                # Click X
                # --------------------------------------------------

                close_button.click()

                # --------------------------------------------------
                # Wait for tab removal
                # --------------------------------------------------

                self.page.locator(
                    f'button.tabsbutton[data-div="{instance_name}"]'
                ).wait_for(
                    state="detached",
                    timeout=5000
                )

                deleted += 1

                print(
                    f"✓ Deleted: "
                    f"{instance_name}"
                )

                # DOM changed.
                # Restart scanning.
                break

            if not found_completed:

                break

        print()
        print(
            f"✓ Total completed tests deleted: "
            f"{deleted}"
        )

        return deleted

    # ==========================================================
    # Wait For User To Save Reports
    # ==========================================================

    def wait_for_report_cleanup(
        self,
        completed_count,
        remaining_count
    ):

        print()
        print(
            "=" * 60
        )

        print(
            "BATCH COMPLETED"
        )

        print(
            "=" * 60
        )

        print(
            f"Completed Tests : "
            f"{completed_count}"
        )

        print(
            f"Remaining Tests : "
            f"{remaining_count}"
        )

        print()
        print(
            "Please generate/view the reports "
            "for the completed tests."
        )

        print(
            "Save the required reports locally "
            "before deleting the test instances."
        )

        print()
        print(
            "After saving the reports:"
        )

        print(
            "1. Delete all completed test cases"
        )

        print()
        print(
            "The automation will continue only "
            "after you select option 1."
        )

        while True:

            choice = input(
                "\nEnter choice: "
            ).strip()

            if choice == "1":

                self.delete_completed_test_instances()

                return

            print(
                "Invalid choice."
            )

            print(
                "Please enter 1 after "
                "saving the reports."
            )

    # ==========================================================
    # Cancel Test
    # ==========================================================

    def cancel_test(self):

        button = self.page.locator(
            "#cancel"
        )

        button.wait_for(
            state="visible"
        )

        button.scroll_into_view_if_needed()

        button.click()

        print(
            "✓ Cancel Test button clicked"
        )

    # ==========================================================
    # Cleanup
    # ==========================================================

    def close(self):

        try:

            if self.context:

                try:
                    self.context.close()

                except BaseException:
                    pass

            if self.browser:

                try:
                    self.browser.close()

                except BaseException:
                    pass

            if self.playwright:

                try:
                    self.playwright.stop()

                except BaseException:
                    pass

        except BaseException:

            pass

        print(
            "✓ Browser Closed"
        )