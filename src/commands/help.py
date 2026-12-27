"""Display available Command Center commands."""


def execute(arguments: list[str]) -> bool:
    """Print the supported commands."""

    print()
    print("Available Commands")
    print("------------------")
    print(" help              Show available commands")
    print(" status            Show platform status")
    print(" team              Show the Autobot team and responsibilities")
    print(" investigate <url> Run Jazz browser investigation and RCA")
    print(" version           Show platform version")
    print(" monitor <url>     Check a website with Bumblebee")
    print(" monitor-batch <file> [options]  Monitor a URL list concurrently")
    print(" history [url]     Show saved monitoring observations")
    print("   options: --workers 50 --retries 2 --timeout 10 --batch-id ID --output report.xlsx [--browser]")
    print(" incidents         Correlate recent failures with Prowl")
    print(" clear             Clear the console")
    print(" exit              Shutdown Optimus Prime")
    print()
    return True
