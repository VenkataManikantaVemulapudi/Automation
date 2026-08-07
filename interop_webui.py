"""
interop_webui.py

Handles Interop WebUI automation.
"""
from datetime import datetime
from playwright.sync_api import sync_playwright

class InteropWebUI:

    def __init__(self, config):

        self.config = config

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    # ==========================================================
    # Browser
    # ==========================================================

    def start_browser(self):

        self.playwright = sync_playwright().start()

        self.browser = self.playwright.chromium.launch(
            channel="chrome",
            headless=False,
            slow_mo=300
        )

        self.context = self.browser.new_context()

        self.page = self.context.new_page()

        print("✓ Browser Started")

    # ==========================================================
    # Open WebUI
    # ==========================================================

    def open_webui(self):

        url = self.config["webui_ip"].strip()

        if not url.startswith(("http://", "https://")):
            url = f"http://{url}"

        if ":5454" not in url:
            url += ":5454"

        if not url.endswith("/"):
            url += "/"

        self.page.goto(url)

        print("✓ WebUI Opened")

    # ==========================================================
    # Login
    # ==========================================================

    def login(self):

        self.page.locator("#interop_label_div").click()

        self.page.get_by_role(
            "textbox",
            name="E-mail"
        ).fill("tester@lanforge.com")

        self.page.get_by_role(
            "textbox",
            name="password"
        ).fill("lanforge")

        self.page.get_by_role(
            "button",
            name="Sign In"
        ).click()

        self.page.wait_for_selector("#search_ip")

        print("✓ Login Successful")

    # ==========================================================
    # Connect LANforge
    # ==========================================================

    def connect_lanforge(self):

        self.page.locator("#search_ip").fill(
            self.config["webui_ip"]
        )

        self.page.get_by_role(
            "button",
            name="Connect"
        ).click()

        self.page.wait_for_selector(".phone_card")

        print("✓ LANforge Connected")



    # ==========================================================
    # Open Testing Page
    # ==========================================================

    def open_testing_page(self):

        self.page.locator("#dashboard_test").click()

        self.page.wait_for_timeout(1000)

        print("✓ Testing Page Opened")

    # ==========================================================
    # Create New Test
    # ==========================================================

    def create_new_test(self):

        self.page.locator("#add_further_test").click()

        self.page.wait_for_timeout(1000)

        print("✓ New Test Window Opened")

    # ==========================================================
    # Device Filter
    # ==========================================================

    def filter_devices(self, target_os):
        """Filter devices based on selected OS."""

        filter_map = {
            "All Devices": "All",
            "Android": "android",
            "Windows": "Windows",
            "Linux": "Linux",
            "Mac": "Mac",
        }

        option = filter_map[target_os]

        self.page.locator(
            "#testing_page_filter"
        ).select_option(option)

        self.page.wait_for_timeout(1000)

        print(f"✓ {target_os} Filter Applied")

    # ==========================================================
    # Select Devices
    # ==========================================================

    def select_all_devices(self):
        """Select all filtered devices."""

        self.page.locator(
            "#select_all_test_mobiles"
        ).click()

        self.page.wait_for_timeout(1000)

        print("✓ All Devices Selected")

    # ==========================================================
    # Open Required Test
    # ==========================================================

    def open_test(self, test_name):
        """Open the selected test."""

        test_map = {
            "Throughput": "#Throuhput_test_actionbtn",
            "Interoperability": "#Interopability_test_actionbtn",
            "Real Browser": "#Real_Browser_test_actionbtn",
            "Video Streaming": "#Video_Streaming_test_actionbtn",
            "QoS": "#qos_test_actionbtn",
            "FTP": "#ftp_test_actionbtn",
            "HTTP": "#http_test_actionbtn",
            "Multicast": "#multicast_test_actionbtn",
            "Speed Test": "#speed_test_actionbtn",
            "Ping": "#ping_test_actionbtn",
            "Mixed Traffic": "#mixed_traffic_test_actionbtn",
            "RVR": "#rvr_test_actionbtn",
            "YouTube Streaming": "#youtube_test_actionbtn",
            "Zoom Call": "#zoom_test_actionbtn",
            "Port Reset": "#port_reset_test_actionbtn",
            "Microsoft Teams": "#teams_test_actionbtn",
        }

        selector = test_map[test_name]

        self.page.locator(selector).click()

        self.page.wait_for_timeout(1000)

        print(f"✓ {test_name} Opened")

    # ==========================================================
    # Generate Instance Name
    # ==========================================================

    def generate_instance_name(self, test_name):

        # Format:
        # Throughput_06Aug2026_09:34:12

        timestamp = datetime.now().strftime("%d%b%Y_%H:%M:%S")

        return f"{test_name}_{timestamp}"

    # ==========================================================
    # Configure Throughput Test
    # ==========================================================

    def configure_throughput(self):

        # Generate unique instance name
        instance_name = self.generate_instance_name(
            self.config["selected_test"]
        )

        self.set_instance_name(instance_name)

        self.set_duration(1)

        self.set_upstream_port()

        self.set_traffic_type("TCP")

        self.set_traffic_direction("Download")

        self.set_download_rate(100)

        self.set_packet_size(1500)

        self.set_load_type("Per Client")

        print(f"✓ Throughput Configured ({instance_name})")

        return instance_name

    # ==========================================================
    # Throughput Parameters
    # ==========================================================

    def set_instance_name(self, name):

        self.page.locator(
            "#wc_instance_name_d"
        ).fill(str(name))


    def set_duration(self, minutes):

        self.page.locator(
            "#wc_duration_d"
        ).fill(str(minutes))

    def set_upstream_port(self):

        upstream_ip = self.config["upstream_ip"]

        options = self.page.locator("#wc_port_B_d option").all()

        for option in options:

            text = option.text_content().strip()

            if upstream_ip in text:

                value = option.get_attribute("value")

                self.page.locator("#wc_port_B_d").select_option(value)

                print(f"✓ Upstream Selected ({text})")

                return

        raise Exception(f"Upstream IP '{upstream_ip}' not found.")

    def set_traffic_type(self, traffic_type):

        traffic_map = {
            "TCP": "lf_tcp",
            "UDP": "lf_udp",
        }

        self.page.locator(
            "#wc_traffic_type_d"
        ).select_option(
            traffic_map[traffic_type]
        )


    def set_traffic_direction(self, direction):

        direction_map = {
            "Download": "wc_download",
            "Upload": "wc_upload",
            "Bidirectional": "wc_bidirectional",
        }

        self.page.locator(
            "#wc_traffic_direction_d"
        ).select_option(
            direction_map[direction]
        )


    def set_download_rate(self, rate):

        self.page.locator(
            "#wc_download_rate_d"
        ).fill(str(rate))


    def set_upload_rate(self, rate):

        self.page.locator(
            "#wc_upload_rate_d"
        ).fill(str(rate))


    def set_packet_size(self, size):

        self.page.locator(
            "#wc_packet_size_d"
        ).fill(str(size))


    def set_load_type(self, load_type):

        load_map = {
            "Per Client": "wc_per_client_load",
            "Intended": "wc_intended_load",
        }

        self.page.locator(
            "#wc_load_type"
        ).select_option(
            load_map[load_type]
        )
    
    # ==========================================================
    # Cleanup
    # ==========================================================

    def close(self):

        if self.context:
            self.context.close()

        if self.browser:
            self.browser.close()

        if self.playwright:
            self.playwright.stop()

        print("✓ Browser Closed")