from config.launchers import ABC, MobileDriver, abstractmethod


class Launcher(ABC):
    """Owns the lifecycle of the device/app for one execution target."""

    @abstractmethod
    def start(self) -> None:
        """Prepare the target once, before the whole test suite."""

    @abstractmethod
    def start_scenario(self, scenario_name: str) -> MobileDriver:
        """Return a driver with the app ready on its first screen."""

    @abstractmethod
    def end_scenario(self, passed: bool, reason: str = "") -> None:
        """Report the scenario result and clean up after it."""

    @abstractmethod
    def stop(self) -> None:
        """Release everything once the whole test suite has finished."""
