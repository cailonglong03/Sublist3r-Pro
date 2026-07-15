import sys


class Colors:
    """Terminal color utilities with Windows support."""

    IS_WINDOWS = sys.platform == 'win32'

    # ANSI color codes
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    WHITE = '\033[97m'
    DARK = '\033[90m'
    BOLD = '\033[1m'
    END = '\033[0m'

    if IS_WINDOWS:
        try:
            import colorama
            colorama.init()
        except ImportError:
            GREEN = YELLOW = RED = BLUE = CYAN = MAGENTA = WHITE = DARK = BOLD = ''
            END = ''

    @staticmethod
    def status_icon(status):
        """Return a colored status icon based on HTTP status code."""
        if status is None:
            return f"{Colors.DARK}?{Colors.END}"
        if 200 <= status < 300:
            return f"{Colors.GREEN}✓{Colors.END}"
        if 300 <= status < 400:
            return f"{Colors.BLUE}➢{Colors.END}"
        if 400 <= status < 500:
            return f"{Colors.YELLOW}✗{Colors.END}"
        return f"{Colors.RED}✗{Colors.END}"

    @staticmethod
    def cdn_badge(cdn_name):
        """Return a colored CDN badge string."""
        if not cdn_name:
            return f"{Colors.DARK}-{Colors.END}"
        cdn_lower = cdn_name.lower()
        if 'cloudflare' in cdn_lower:
            return f"{Colors.YELLOW}{cdn_name}{Colors.END}"
        if 'cloudfront' in cdn_lower or 'aws' in cdn_lower:
            return f"{Colors.CYAN}{cdn_name}{Colors.END}"
        return f"{Colors.MAGENTA}{cdn_name}{Colors.END}"

    @staticmethod
    def source(name):
        return f"{Colors.CYAN}{name}{Colors.END}"

    @staticmethod
    def success(text):
        return f"{Colors.GREEN}{text}{Colors.END}"

    @staticmethod
    def error(text):
        return f"{Colors.RED}{text}{Colors.END}"

    @staticmethod
    def info(text):
        return f"{Colors.BLUE}{text}{Colors.END}"

    @staticmethod
    def header(text):
        return f"{Colors.BOLD}{Colors.WHITE}{text}{Colors.END}"

    @staticmethod
    def banner():
        return f"""{Colors.CYAN}
                 ____       _     _ _           _         ____
                / ___|  ___| |__ | (_)_ __  ___| |_ ___  |  _ \\ _ __ ___ _ __
                \\___ \\ / __| '_ \\| | | '_ \\/ __| __/ _ \\ | |_) | '__/ _ \\ '_ \\
                 ___) | (__| | | | | | |_) \\__ \\ ||  __/ |  __/| | |  __/ | | |
                |____/ \\___|_| |_|_|_| .__/|___/\\__\\___| |_|   |_|  \\___|_| |_|
                                     |_|
                {Colors.END}
        {Colors.DARK}Enhanced Subdomain Enumeration Tool | v1.1.0{Colors.END}
        """
