"""
throughput.py

Handles Throughput Test automation.
"""


class ThroughputTest:

    def __init__(
        self,
        interop,
        args
    ):

        self.interop = interop

        self.page = (
            interop.page
        )

        self.args = args

    # ======================================================
    # Increment Capacity
    # ======================================================

    def set_increment_capacity(self):

        if (
            self.args.increment_capacity
            is None
        ):
            return

        self.page.locator(
            "#wc_incremental_d"
        ).fill(
            str(
                self.args.increment_capacity
            )
        )

    # ======================================================
    # Run Throughput Test
    # ======================================================

    def run(self):

        # --------------------------------------------------
        # Open Throughput Test
        # --------------------------------------------------

        self.interop.open_test(
            "Throughput"
        )

        # --------------------------------------------------
        # Clear previous values
        # --------------------------------------------------

        self.clear_form()

        # --------------------------------------------------
        # Generate instance name
        # --------------------------------------------------

        instance_name = (
            self.interop.generate_instance_name(
                self.args.command
            )
        )

        # --------------------------------------------------
        # Configure test
        # --------------------------------------------------

        self.configure_test(
            instance_name
        )

        # --------------------------------------------------
        # Run test
        # --------------------------------------------------

        self.interop.run_test()

        # --------------------------------------------------
        # Wait for completion
        # --------------------------------------------------

        self.interop.wait_for_test_completion(
            instance_name
        )

        print(
            "✓ Throughput Test Completed"
        )

    # ======================================================
    # Configure Throughput Test
    # ======================================================

    def configure_test(
        self,
        instance_name
    ):

        self.set_instance_name(
            instance_name
        )

        self.set_duration(
            self.args.duration
        )

        self.set_upstream_port()

        self.set_traffic_type(
            self.args.type
        )

        self.set_traffic_direction(
            self.args.direction
        )

        self.set_rate(
            self.args.direction,
            self.args.rate
        )

        self.set_packet_size(
            self.args.packet
        )

        self.set_load_type(
            self.args.load
        )

        self.set_increment_capacity()

        print(
            f"✓ Throughput Configured "
            f"({instance_name})"
        )

    # ======================================================
    # Instance Name
    # ======================================================

    def set_instance_name(
        self,
        name
    ):

        self.page.locator(
            "#wc_instance_name_d"
        ).fill(
            str(name)
        )

    # ======================================================
    # Duration
    # ======================================================

    def set_duration(
        self,
        minutes
    ):

        self.page.locator(
            "#wc_duration_d"
        ).fill(
            str(minutes)
        )

    # ======================================================
    # Upstream Port
    # ======================================================

    def set_upstream_port(self):

        upstream_ip = (
            self.args.upstream
        )

        self.page.wait_for_function(
            """
            () => {

                const sel =
                    document.querySelector(
                        "#wc_port_B_d"
                    );

                return (
                    sel &&
                    sel.options.length > 1
                );
            }
            """
        )

        options = self.page.locator(
            "#wc_port_B_d option"
        ).all()

        for option in options:

            text = (
                option
                .text_content()
                .strip()
            )

            if upstream_ip in text:

                value = (
                    option
                    .get_attribute(
                        "value"
                    )
                )

                self.page.locator(
                    "#wc_port_B_d"
                ).select_option(
                    value
                )

                return

        raise Exception(
            f"Upstream IP "
            f"'{upstream_ip}' not found."
        )

    # ======================================================
    # Traffic Type
    # ======================================================

    def set_traffic_type(
        self,
        traffic_type
    ):

        traffic_map = {

            "tcp":
                "lf_tcp",

            "udp":
                "lf_udp",
        }

        traffic_type = (
            traffic_type.lower()
        )

        if traffic_type not in traffic_map:

            raise ValueError(
                f"Unsupported traffic type: "
                f"{traffic_type}"
            )

        self.page.locator(
            "#wc_traffic_type_d"
        ).select_option(
            traffic_map[
                traffic_type
            ]
        )

    # ======================================================
    # Traffic Direction
    # ======================================================

    def set_traffic_direction(
        self,
        direction
    ):

        direction_map = {

            "dl":
                "wc_download",

            "ul":
                "wc_upload",

            "bi":
                "wc_bidirectional",
        }

        direction = (
            direction.lower()
        )

        if direction not in direction_map:

            raise ValueError(
                f"Unsupported direction: "
                f"{direction}"
            )

        self.page.locator(
            "#wc_traffic_direction_d"
        ).select_option(
            direction_map[
                direction
            ]
        )

    # ======================================================
    # Rate
    # ======================================================

    def set_rate(
        self,
        direction,
        rate
    ):

        direction = (
            direction.lower()
        )

        if direction == "dl":

            self.set_download_rate(
                rate
            )

        elif direction == "ul":

            self.set_upload_rate(
                rate
            )

        elif direction == "bi":

            self.set_download_rate(
                rate
            )

            self.set_upload_rate(
                rate
            )

        else:

            raise ValueError(
                f"Invalid direction: "
                f"{direction}"
            )

    # ======================================================
    # Download Rate
    # ======================================================

    def set_download_rate(
        self,
        rate
    ):

        self.page.locator(
            "#wc_download_rate_d"
        ).fill(
            str(rate)
        )

    # ======================================================
    # Upload Rate
    # ======================================================

    def set_upload_rate(
        self,
        rate
    ):

        self.page.locator(
            "#wc_upload_rate_d"
        ).fill(
            str(rate)
        )

    # ======================================================
    # Packet Size
    # ======================================================

    def set_packet_size(
        self,
        size
    ):

        self.page.locator(
            "#wc_packet_size_d"
        ).fill(
            str(size)
        )

    # ======================================================
    # Load Type
    # ======================================================

    def set_load_type(
        self,
        load_type
    ):

        load_map = {

            "per-client":
                "wc_per_client_load",

            "intended":
                "wc_intended_load",
        }

        if load_type not in load_map:

            raise ValueError(
                f"Unsupported load type: "
                f"{load_type}"
            )

        self.page.locator(
            "#wc_load_type"
        ).select_option(
            load_map[
                load_type
            ]
        )

    # ======================================================
    # Clear Form
    # ======================================================

    def clear_form(self):

        form = self.page.locator(
            "#Throuhput_test_form"
        )

        form.locator(
            'button[onclick="clear_form(this)"]'
        ).click()

        form.locator(
            "#wc_instance_name_d"
        ).wait_for(
            state="visible"
        )

        print(
            "✓ Throughput Form Cleared"
        )