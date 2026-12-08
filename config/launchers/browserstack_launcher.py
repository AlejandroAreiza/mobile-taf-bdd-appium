from datetime import datetime

from config.launchers import (
    LAUNCH_FILES_FOLDER,
    AndroidMobileDriver,
    Logger,
    MobileDriver,
    UiAutomator2Options,
    json,
    load_dotenv,
    os,
)
from config.launchers.launcher import Launcher


class BrowserStackLauncher(Launcher):
    """Runs tests on a BrowserStack real device, one session per scenario."""

    CAPABILITIES_PATH = LAUNCH_FILES_FOLDER / "browserstack_desired_capabilities.json"
    CREDENTIAL_KEYS = ("userName", "accessKey", "app")
    DEFAULT_BUILD_NAME = "Swag Labs Run"

    def __init__(self) -> None:
        self.logger = Logger.get_logger(__name__)
        self._config: dict = {}
        self._driver: MobileDriver | None = None
        self._build_name = ""

    def start(self) -> None:
        load_dotenv()
        with open(self.CAPABILITIES_PATH, "r", encoding="utf-8") as f:
            self._config = json.load(f)
        for key in self.CREDENTIAL_KEYS:
            self._config[key] = os.path.expandvars(self._config[key])
        missing = [k for k in self.CREDENTIAL_KEYS if "${" in self._config[k]]
        if missing:
            raise RuntimeError(f"Missing BrowserStack values in .env for: {missing}")
        self._build_name = (
            f"{self.DEFAULT_BUILD_NAME} {datetime.now():%Y-%m-%d %H:%M}"
        )
        self.logger.info(f"BrowserStack build: {self._build_name}")

    def start_scenario(self, scenario_name: str) -> MobileDriver:
        hub_url = (
            f"https://{self._config['userName']}:{self._config['accessKey']}"
            "@hub-cloud.browserstack.com/wd/hub"
        )
        platform = self._config["platforms"][0]

        options = UiAutomator2Options()
        options.platform_name = platform["platformName"]
        options.device_name = platform["deviceName"]
        options.platform_version = platform["platformVersion"]
        options.app = self._config["app"]
        options.set_capability(
            "bstack:options",
            {
                "appiumVersion": self._config["appiumVersion"],
                "buildName": self._build_name,
                "sessionName": scenario_name,
            },
        )

        driver = AndroidMobileDriver(appium_server_url=hub_url)
        driver.start_session(options)
        self.logger.info(f"BrowserStack session started: {driver.driver.session_id}")
        self._driver = driver
        return driver

    def end_scenario(self, passed: bool, reason: str = "") -> None:
        if self._driver:
            self._set_session_status(passed, reason)
            try:
                self._driver.quit()
                self.logger.info("BrowserStack session ended")
            except Exception as e:
                self.logger.error(f"Failed to quit BrowserStack session: {e}")
            self._driver = None

    def stop(self) -> None:
        if self._driver:
            self.end_scenario(passed=False, reason="Session still open at end of suite")

    def _set_session_status(self, passed: bool, reason: str) -> None:
        """Mark the session as passed/failed on the BrowserStack dashboard."""
        if self._driver is None:
            return
        payload = {
            "action": "setSessionStatus",
            "arguments": {
                "status": "passed" if passed else "failed",
                "reason": reason[:255],
            },
        }
        try:
            self._driver.driver.execute_script(
                f"browserstack_executor: {json.dumps(payload)}"
            )
        except Exception as e:
            self.logger.error(f"Failed to set BrowserStack session status: {e}")
