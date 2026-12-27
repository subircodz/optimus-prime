"""Display the Autobot roster and the boundaries of each role."""

from src.ui.icons import Icons
from src.ui.theme import Theme

TEAM = (
    (Icons.OPTIMUS, "Optimus Prime", "Mission coordination and specialist orchestration", "ACTIVE"),
    (Icons.IRONHIDE, "Ironhide", "URL safety policy and outbound destination validation", "ACTIVE"),
    (Icons.BUMBLEBEE, "Bumblebee", "HTTP transport, availability checks, retries and concurrency", "ACTIVE"),
    (Icons.RATCHET, "Ratchet", "HTTP diagnostics and evidence classification", "ACTIVE"),
    (Icons.JAZZ, "Jazz", "Browser inspection, frontend evidence and qualified RCA", "BROWSER EXTRA"),
    (Icons.PROWL, "Prowl", "Cross-target incident correlation and timelines", "ACTIVE"),
    (Icons.WHEELJACK, "Wheeljack", "Isolated experiments and integration prototypes", "PLANNED"),
    (Icons.PERCEPTOR, "Perceptor", "Metrics, trend analysis and anomaly detection", "PLANNED"),
)


def execute(arguments: list[str]) -> bool:
    """Print every core specialist and clearly label implementation status."""

    print()
    print(f"{Theme.BRIGHT}{Theme.TITLE}AUTOBOT TEAM{Theme.RESET}")
    print(f"{Theme.MUTED}{'=' * 112}{Theme.RESET}")
    for icon, name, responsibility, status in TEAM:
        color = Theme.SUCCESS if status == "ACTIVE" else (
            Theme.INFO if status == "BROWSER EXTRA" else Theme.WARNING
        )
        print(f"{color}{icon} {name:<18}{Theme.RESET} {responsibility}")
        print(f"{Theme.MUTED}{'':20}Status: {status}{Theme.RESET}")
    print()
    print(f"{Theme.MUTED}Shared services are not Autobots: Evidence Store, Excel Report Engine, CLI and configuration.{Theme.RESET}")
    print()
    return True
