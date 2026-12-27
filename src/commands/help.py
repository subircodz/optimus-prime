"""Display available Command Center commands."""


def execute(arguments: list[str]) -> bool:
    """Print the supported commands."""

    print()
    print("Available Commands")
    print("------------------")
    print(" help              Show available commands")
    print(" status            Show platform status")
    print(" version           Show platform version")
    print(" monitor <url>     Check a website with Bumblebee")
    print(" history [url]     Show saved monitoring observations")
    print(" incidents         Correlate recent failures with Prowl")
    print(" clear             Clear the console")
    print(" exit              Shutdown Optimus Prime")
    print()
    return True
