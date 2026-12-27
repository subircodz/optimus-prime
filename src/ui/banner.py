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


def print_banner():
    lines = BANNER.splitlines()
    total = len(lines)

    print()

    # Banner
    for row, line in enumerate(lines):

        if row < total * 0.35:
            color = Fore.LIGHTRED_EX

        elif row < total * 0.60:
            color = Fore.WHITE

        else:
            color = Fore.LIGHTBLUE_EX

        print(Style.BRIGHT + color + line)
    print()
    print(Fore.YELLOW + Style.BRIGHT +
          "Enterprise Website Monitoring & Automation Platform")

    print(Fore.WHITE +
          "Monitor • Analyze • Automate • Optimize")

    print(Fore.CYAN +
          f"{'Version':<10}: v{VERSION}")

    print(Fore.CYAN +
          f"{'Author':<10}: Subir Sutradhar")

    print(Fore.CYAN +
          f"{'Status':<10}: Release candidate")

    print()

    print(Fore.WHITE +
          "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print()
 

if __name__ == "__main__":
    print_banner()