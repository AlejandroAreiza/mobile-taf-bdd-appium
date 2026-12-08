from config.launchers import (
    LAUNCH_FILES_FOLDER,
    PROJECT_ROOT,
    DataProvider,
    DesiredCapabilitiesDto,
    Logger,
    MobileDriver,
    MobileDriverFactory,
    re,
    subprocess,
)
from config.launchers.launcher import Launcher


class LocalLauncher(Launcher):
    """Runs tests on a local emulator through a local Appium server."""

    CAPABILITIES_PATH = LAUNCH_FILES_FOLDER / "local_desired_capabilities.json"
    APP_FILE_REGEX = re.compile(r"^.+\.apk$", re.IGNORECASE)

    def __init__(self, headless: bool = False) -> None:
        self.logger = Logger.get_logger(__name__)
        self._headless = headless
        self._driver: MobileDriver | None = None
        self._app_just_launched = False

    def start(self) -> None:
        capabilities = DataProvider.get_data(
            str(self.CAPABILITIES_PATH), DesiredCapabilitiesDto
        )
        capabilities.app = self._find_app(capabilities.app)

        subprocess.run(["nox", "-s", "start_appium"], check=True)
        self.logger.info("Appium server started")

        emulator_cmd = ["nox", "-s", "start_emulator"]
        if self._headless:
            emulator_cmd.extend(["--", "--headless"])
        subprocess.run(emulator_cmd, check=True)
        self.logger.info("Emulator started")

        self._driver = MobileDriverFactory.create_driver(capabilities)
        self._app_just_launched = True

    def start_scenario(self, scenario_name: str) -> MobileDriver:
        if self._driver is None:
            raise RuntimeError("LocalLauncher.start() must run before scenarios")
        if self._app_just_launched:
            self._app_just_launched = False
        else:
            self._driver.reset()
        return self._driver

    def end_scenario(self, passed: bool, reason: str = "") -> None:
        pass

    def stop(self) -> None:
        if self._driver:
            try:
                self._driver.quit()
            except Exception as e:
                self.logger.error(f"Failed to quit driver: {e}")

        subprocess.run(["nox", "-s", "stop_emulator"], check=False)
        self.logger.info("Emulator stopped")
        subprocess.run(["nox", "-s", "stop_appium"], check=False)
        self.logger.info("Appium stopped")

    def _find_app(self, app_folder_path: str) -> str:
        """Return the absolute path of the single .apk inside the app folder."""
        app_folder = PROJECT_ROOT / app_folder_path
        app_files = sorted(
            f for f in app_folder.iterdir() if self.APP_FILE_REGEX.match(f.name)
        )
        if len(app_files) != 1:
            raise FileNotFoundError(
                f"Expected exactly one .apk file in {app_folder}, "
                f"found {len(app_files)}: {[f.name for f in app_files]}"
            )
        return str(app_files[0].absolute())
