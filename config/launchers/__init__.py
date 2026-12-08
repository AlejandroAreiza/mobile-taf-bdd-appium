import json
import os
import re
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from appium.options.android import UiAutomator2Options
from dotenv import load_dotenv

from config.drivers.android_driver.android_mobile_driver import AndroidMobileDriver
from config.drivers.mobile_driver import MobileDriver
from config.drivers.mobile_driver_factory import MobileDriverFactory
from config.dto import DesiredCapabilitiesDto
from config.utils.data_provider import DataProvider
from config.utils.logger import Logger

PROJECT_ROOT = Path(__file__).parent.parent.parent
LAUNCH_FILES_FOLDER = PROJECT_ROOT / "config" / "launch_files"

__all__ = [
    "ABC",
    "AndroidMobileDriver",
    "DataProvider",
    "DesiredCapabilitiesDto",
    "LAUNCH_FILES_FOLDER",
    "Logger",
    "MobileDriver",
    "MobileDriverFactory",
    "PROJECT_ROOT",
    "UiAutomator2Options",
    "abstractmethod",
    "json",
    "load_dotenv",
    "os",
    "re",
    "subprocess",
]
