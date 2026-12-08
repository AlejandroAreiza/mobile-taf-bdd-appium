from config.launchers.browserstack_launcher import BrowserStackLauncher
from config.launchers.launcher import Launcher
from config.launchers.local_launcher import LocalLauncher


class LauncherFactory:
    @staticmethod
    def create_launcher(target: str, headless: bool = False) -> Launcher:
        target = target.lower()
        if target == "local":
            return LocalLauncher(headless=headless)
        if target == "browserstack":
            return BrowserStackLauncher()
        raise ValueError(f"Unknown target '{target}', use one of: local, browserstack")
