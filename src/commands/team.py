"""Display the complete Autobot roster and implementation status."""

from src.ui.icons import Icons
from src.ui.theme import Theme

TEAM = (
    (Icons.OPTIMUS, "Optimus Prime", "Mission coordination and specialist orchestration", "ACTIVE"),
    (Icons.IRONHIDE, "Ironhide", "URL safety policy and outbound destination validation", "ACTIVE"),
    (Icons.BUMBLEBEE, "Bumblebee", "HTTP transport, availability checks, retries and concurrency", "ACTIVE"),
    (Icons.RATCHET, "Ratchet", "HTTP diagnostics and evidence classification", "ACTIVE"),
    (Icons.JAZZ, "Jazz", "Browser inspection, frontend evidence and qualified RCA", "OPTIONAL"),
    (Icons.PROWL, "Prowl", "Cross-target incident correlation and timelines", "ACTIVE"),
    (Icons.WHEELJACK, "Wheeljack", "Recorded benchmark comparison and engineering experiment analysis", "ACTIVE"),
    (Icons.PERCEPTOR, "Perceptor", "Service metrics, latency percentiles and robust anomaly signals", "ACTIVE"),
)


def execute(arguments: list[str]) -> bool:
    """Print all eight specialists and distinguish optional browser support."""

    print()
    print(f"{Theme.BRIGHT}{Theme.TITLE}AUTOBOT TEAM{Theme.RESET}")
    print(f"{Theme.MUTED}{'=' * 112}{Theme.RESET}")
    for icon, name, responsibility, status in TEAM:
        color = Theme.SUCCESS if status == "ACTIVE" else Theme.INFO
        print(f"{color}{icon} {name:<18}{Theme.RESET} {responsibility}")
        print(f"{Theme.MUTED}{'':20}Status: {status}{Theme.RESET}")
    print()
    print(
        f"{Theme.MUTED}Shared services are not Autobots: Evidence Store, "
        "Excel Report Engine, Nemotron client, CLI and configuration.{Theme.RESET}"
    )
    print()
    return True
