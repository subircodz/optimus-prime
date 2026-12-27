"""Display every Command Center command and practical examples."""

from src.ui.theme import Theme

COMMANDS = [
    ("run <file>", "AUTONOMOUS MISSION", "Optimus commands the complete monitoring and analysis mission."),
    ("monitor <url>", "SINGLE CHECK", "One website availability check."),
    ("monitor-batch <file> [options]", "BATCH CHECK", "Bounded HTTP monitoring with Excel failure report."),
    ("investigate <url>", "BROWSER RCA", "Jazz inspects one website in Chromium."),
    ("history [url]", "EVIDENCE", "Show saved monitoring observations."),
    ("incidents", "INCIDENTS", "Ask Prowl to correlate saved failures."),
    ("perceptor <observations.json>", "METRICS", "Run Perceptor against an observation export."),
    ("wheeljack <benchmarks.json>", "BENCHMARKS", "Compare recorded benchmark samples."),
    ("ai-review <evidence.json>", "AI REVIEW", "Ask NVIDIA Nemotron Ultra to review local JSON evidence."),
    ("team", "ROSTER", "Show all eight Autobots and their responsibilities."),
    ("status", "STATUS", "Show command center status."),
    ("version", "VERSION", "Show current version."),
    ("clear", "CONSOLE", "Clear the terminal."),
    ("help", "HELP", "Show this complete command reference."),
    ("exit / quit", "SHUTDOWN", "Exit Optimus Prime."),
]


def execute(arguments: list[str]) -> bool:
    """Print the full command catalogue and copy-ready examples."""
    print()
    print(f"{Theme.BRIGHT}{Theme.TITLE}OPTIMUS PRIME | COMMANDER'S FIELD MANUAL{Theme.RESET}")
    print(f"{Theme.MUTED}{'=' * 104}{Theme.RESET}")
    print(f"{Theme.SUCCESS}RECOMMENDED: one command runs the complete mission and produces a consolidated report.{Theme.RESET}")
    print()
    for command, category, description in COMMANDS:
        print(f"{Theme.SUBTITLE}{command:<36}{Theme.RESET} {Theme.MUTED}[{category}]{Theme.RESET}")
        print(f"  {description}")
    print()
    print(f"{Theme.BRIGHT}{Theme.INFO}AUTONOMOUS MISSION OPTIONS{Theme.RESET}")
    print("  run targets.txt")
    print("  run targets.txt --workers 10 --retries 1 --timeout 8")
    print("  run targets.txt --browser-limit 25 --output reports/final.json")
    print("  run targets.txt --no-browser")
    print("  run targets.txt --no-ai")
    print()
    print(f"{Theme.BRIGHT}{Theme.INFO}ADVANCED COMMAND EXAMPLES{Theme.RESET}")
    print("  monitor https://example.com")
    print("  monitor-batch targets.txt --workers 10 --retries 1 --timeout 8 --output reports/batch.xlsx")
    print("  investigate https://example.com")
    print("  history")
    print("  incidents")
    print("  perceptor observations.json")
    print("  wheeljack benchmarks.json")
    print("  ai-review evidence.json")
    print()
    print(f"{Theme.WARNING}SAFETY: use only targets you own or are authorised to monitor. Keep concurrency low for third-party sites.{Theme.RESET}")
    print()
    return True
