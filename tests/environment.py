import allure

from tests import LauncherFactory, Logger

logger = Logger.get_logger(__name__)


def before_all(context):
    logger.info("=" * 80)
    logger.info("STARTING TEST SUITE")
    target = context.config.userdata.get("target", "local")
    headless = context.config.userdata.getbool("headless", False)
    logger.info(f"TARGET: {target} | HEADLESS: {headless}")
    context.launcher = LauncherFactory.create_launcher(target, headless=headless)
    context.launcher.start()


def before_scenario(context, scenario):
    logger.info("_" * 80)
    logger.info(f"SCENARIO: {scenario.name}")
    context.driver = context.launcher.start_scenario(scenario.name)


def after_scenario(context, scenario):
    passed = scenario.status == "passed"
    reason = ""
    if not passed:
        logger.error("✗ FAILED")
        failed_step = next(
            (s for s in scenario.steps if s.status in ("failed", "error")), None
        )
        if failed_step:
            reason = f"{failed_step.name}: {failed_step.exception or failed_step.status}"
            logger.error(f"Error: {reason}")
        try:
            allure.attach(
                context.driver.driver.get_screenshot_as_png(),
                name="failure_screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e}")
    else:
        logger.info("✓ PASSED")
    logger.info("─" * 80)
    context.launcher.end_scenario(passed, reason)


def after_all(context):
    if hasattr(context, "launcher"):
        context.launcher.stop()
    logger.info("TEST SUITE COMPLETED")
    logger.info("=" * 80)
