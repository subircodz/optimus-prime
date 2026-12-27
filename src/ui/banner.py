from colorama import Fore, Style, init

from src.version import VERSION

init(autoreset=True)

BANNER = r"""
 @@@@@@  @@@@@@@  @@@@@@@ @@@ @@@@@@@@@@  @@@  @@@  @@@@@@
@@!  @@@ @@!  @@@   @!!   @@! @@! @@! @@! @@!  @@@ !@@
@!@  !@! @!@@!@!    @!!   !!@ @!! !!@ @!@ @!@  !@!  !@@!!
!!:  !!! !!:        !!:   !!: !!:     !!: !!:  !!!     !:!
 : :. :   :          :    :    :      :    :.:: :  ::.: :

      @@@@@@@  @@@@@@@  @@@ @@@@@@@@@@  @@@@@@@@
      @@!  @@@ @@!  @@@ @@! @@! @@! @@! @@!
      @!@@!@!  @!@!!@!  !!@ @!! !!@ @!@ @!!!:!
      !!:      !!: :!!  !!: !!:     !!: !!:
       :        :   : : :    :      :   : :: :::
"""


def print_banner() -> None:
    """Render the branded command center banner."""
    lines = BANNER.splitlines()
    total = len(lines)
    print()
    for row, line in enumerate(lines):
        color = Fore.LIGHTRED_EX if row < total * 0.35 else (
            Fore.WHITE if row < total * 0.60 else Fore.LIGHTBLUE_EX
        )
        print(Style.BRIGHT + color + line)
    print()
    print(Fore.YELLOW + Style.BRIGHT + "Enterprise Website Monitoring & Operational Intelligence")
    print(Fore.WHITE + "Monitor • Diagnose • Correlate • Report")
    print(Fore.CYAN + f"{'Version':<10}: v{VERSION}")
    print(Fore.CYAN + f"{'Author':<10}: Subir Sutradhar")
    print(Fore.CYAN + f"{'Mode':<10}: Autonomous mission command")
    print()
    print(Fore.WHITE + "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print()
