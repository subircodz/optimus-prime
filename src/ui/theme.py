"""
Optimus Prime
Theme Manager

Centralized color palette for the entire Command Center.

No module should import Colorama directly.
Always use Theme constants.
"""

from colorama import Fore, Style, init

init(autoreset=True)


class Theme:
    """
    Global color palette.
    """

    # --------------------------------------------------
    # Autobots
    # --------------------------------------------------

    OPTIMUS = Fore.LIGHTRED_EX
    BUMBLEBEE = Fore.YELLOW
    RATCHET = Fore.WHITE
    IRONHIDE = Fore.RED
    JAZZ = Fore.CYAN
    WHEELJACK = Fore.BLUE
    PERCEPTOR = Fore.MAGENTA
    PROWL = Fore.LIGHTMAGENTA_EX

    # --------------------------------------------------
    # Status
    # --------------------------------------------------

    SUCCESS = Fore.GREEN
    WARNING = Fore.YELLOW
    ERROR = Fore.RED
    INFO = Fore.CYAN
    NORMAL = Fore.WHITE
    MUTED = Fore.LIGHTBLACK_EX

    # --------------------------------------------------
    # Decorations
    # --------------------------------------------------

    TITLE = Fore.LIGHTRED_EX
    SUBTITLE = Fore.YELLOW
    BORDER = Fore.WHITE

    # --------------------------------------------------
    # Styles
    # --------------------------------------------------

    BRIGHT = Style.BRIGHT
    DIM = Style.DIM
    NORMAL_STYLE = Style.NORMAL

    RESET = Style.RESET_ALL