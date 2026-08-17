import subprocess

command = [
    "python",
    "main.py",
    "--webui", "192.168.212.174",
    "--upstream", "172.16.0.1",

    "--test", "throughput --os linux",
    "--test", "throughput --os mac",
    "--test", "throughput --duration 15",
]

print("Command:")
print(" ".join(command))
print()

subprocess.run(command)