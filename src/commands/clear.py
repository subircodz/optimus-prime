from src.ui.banner import print_banner
def execute(arguments: list[str]) -> bool:

    import os

    os.system("cls" if os.name == "nt" else "clear")

    print_banner()
    return True