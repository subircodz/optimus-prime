"""Display available Command Center commands."""


def execute(arguments: list[str]) -> bool:
    """Print the supported commands."""
    print()
    print("Available Commands")
    print("------------------")
    print(" help              Show available commands")
    print(" status            Show platform status")
    print(" team              Show all eight Autobots and their responsibilities")
    print(" investigate <url> Run Jazz browser investigation and RCA")
    print(" version           Show version 1.300")
    print(" monitor <url>     Check a website with Bumblebee")
    print(" monitor-batch <file> [options]  Monitor a URL list concurrently")
    print(" history [url]     Show saved monitoring observations")
    print(" incidents         Correlate recent failures with Prowl")
    print(" perceptor <json>  Analyze serialized monitoring observations")
    print(" wheeljack <json>  Compare recorded engineering benchmark samples")
    print(" ai-review <json>  Ask NVIDIA Nemotron Ultra to review JSON evidence")
    print(" clear             Clear the console")
    print(" exit              Shutdown Optimus Prime")
    print()
    print("Nemotron is optional. Configure NVIDIA_API_KEY in a local .env file.")
    print()
    return True
