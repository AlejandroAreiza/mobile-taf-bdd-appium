# Mobile Test Automation Framework

---

## Introduction

### The App Under Test: Swag Labs

**Swag Labs** (`com.swaglabsmobileapp`) is a demo e-commerce Android app by Sauce Labs, built for practicing mobile test automation. It simulates a real shopping journey:

- **Login** with predefined test users (`standard_user`, `locked_out_user`, `problem_user`, ...) that trigger different behaviors
- **Product catalog** with list/grid views, sorting, and product details
- **Shopping cart** to add and remove items
- **Checkout** with shipping info, order overview, and order confirmation

The APK is in `business/app/SwagLabs.apk`. The [Exploratory Testing](docs/exploratory_testing.md) notes describe the app in more detail.

### The Framework

This is a BDD mobile test automation framework built with Behave, Python, and Appium. It's designed to scale and stay easy to maintain through a layered architecture and built-in quality checks.

### Key Features

- **BDD Testing**: Business-readable test scenarios using Gherkin syntax enabling collaboration between business stakeholders and technical teams
- **Page Object Model**: Clean architecture separating test logic from UI implementation for enhanced maintainability and scalability
- **Cross-Platform Ready**: Built for Android with extensible architecture supporting iOS integration
- **Local or Cloud Execution**: Run on a local emulator (optionally headless) or on BrowserStack real devices with a single flag
- **Nox Sessions**: Automated task runner providing isolated, reproducible test environments and streamlined CI/CD workflows

---

## Architecture

### Layers

```mermaid
flowchart LR
    NX["nox -s run_test<br/>--local · --browserstack<br/>--headless · --tags"] -->|"behave -D target=…"| BH["Behave"]
    BH --> F["Feature files<br/>(Gherkin)"]
    BH --> ENV["environment.py<br/>Behave hooks"]
    F --> ST["Step definitions"]
    ST --> SL["SwapLabs<br/>(app facade)"]
    SL --> SC["Screens<br/>Login · Products · Cart<br/>Checkout · Overview"]
    SC --> MD["MobileDriver<br/>(abstract contract)"]
    AD["AndroidMobileDriver"] -. implements .-> MD
    ENV --> LF["LauncherFactory"]
    LF -->|creates| LL["LocalLauncher"]
    LF -->|creates| BL["BrowserStackLauncher"]
    LL -->|"MobileDriverFactory<br/>+ local capabilities"| AD
    BL -->|"BrowserStack capabilities<br/>+ .env credentials"| AD
    AD -->|W3C WebDriver| AP["Appium server<br/>UiAutomator2"]
    AD -->|W3C WebDriver| BS["BrowserStack<br/>real devices"]
    AP --> APP["Swag Labs app<br/>on Android emulator"]
    BS --> APP2["Swag Labs app<br/>on real device"]
    LL -.->|"start / stop"| NS["Nox sessions<br/>start_appium · start_emulator<br/>stop_appium · stop_emulator"]
    NS -.-> AP
```

| Layer | Responsibility |
| --- | --- |
| **Runner** | `nox -s run_test` translates `--local`, `--browserstack` and `--headless` into Behave arguments and starts Behave. Nox sessions also start and stop Appium and the emulator for local runs |
| **Tests** | Feature files describe *what* the user does and expects. Step definitions connect each Gherkin step to the app |
| **Business** | `SwapLabs` facade groups the Screen Objects, which hold locators and screen-specific interactions |
| **Driver** | `MobileDriver` contract, with `AndroidMobileDriver` as the implementation and `MobileDriverFactory` creating it |
| **Launchers** | `LocalLauncher` (emulator + local Appium) or `BrowserStackLauncher` (cloud devices), chosen by `LauncherFactory` from the run target |

### Checkout Flow

```mermaid
sequenceDiagram
    autonumber
    participant Nox
    participant Behave as Behave hooks
    participant Steps as Step definitions
    participant App as SwapLabs screens
    participant Driver as AndroidMobileDriver
    participant Device as Swag Labs (Android)

    Nox->>Behave: run_test → behave -D target=local --tags=@regression
    Behave->>Nox: before_all: LocalLauncher runs start_appium, start_emulator
    Behave->>Driver: before_scenario: launcher.start_scenario()
    Driver->>Device: launch app (fresh state)
    Steps->>App: LoginScreen.login(user, password)
    App->>Driver: type_text / click
    Driver->>Device: interact with elements
    Steps->>App: ProductsScreen.add_product_to_cart(product)
    Steps->>App: ProductsScreen.get_cart_badge_count()
    Driver-->>Steps: badge count
    Steps->>App: go_to_cart() → CartScreen.tap_checkout()
    Steps->>App: CheckoutScreen.fill_checkout_information(...)
    Steps->>App: CheckoutOverviewScreen.tap_finish()
    Steps->>App: get_confirmation_text()
    Driver-->>Steps: "THANK YOU FOR YOU ORDER"
    Steps->>Steps: assert text matches
    Behave->>Behave: after_scenario: screenshot on failure, Allure results
    Behave->>Nox: after_all: LocalLauncher runs stop_emulator, stop_appium
```

Adding a platform, such as iOS, means implementing `MobileDriver`. Features, steps and screens stay unchanged.

### Project Structure

```text
.
|-- business/                # Business logic layer
|   |-- app/                 # Specific folder to place your (APK/IPA)
|   |-- screens/             # Screen/Page Object Model classes
|-- config/                  # Configuration layer
|   |-- dto/                 # Data Transfer Objects
|   |-- drivers/             # Driver factory (Android/iOS)
|   |   |-- android_driver/  # Android-driver implementation
|   |   |-- ios_driver/      # iOS-driver implementation
|   |-- launch_files/        # local & BrowserStack desired capabilities
|   |-- launchers/           # Local & BrowserStack launchers (start/stop per target)
|   |-- utils/               # Reusable utilities across the framework
|-- tests/                   # Test layer
|   |-- features/            # BDD feature files
|   |-- steps/               # Step definitions
|   |-- environment.py       # Behave hooks (setup/teardown)
|-- docs/                    # setup-guide, exploratory-testing, test-cases
|-- .env.example             # BrowserStack credentials template (copy to .env)
|-- README.md                # README first
|-- noxfile.py               # Nox automation sessions
|-- pyproject.toml           # Dependencies and tool configurations
```

---

## Documentation

- **[Setup Guide](docs/setup-guide.md)** - Complete installation guide
- **[Exploratory Testing](docs/exploratory_testing.md)** - Familiarization with the app. Findings and Ideas
- **[Test Cases](docs/test_cases.md)** - Test Case documentation

---

## Setup

### Prerequisites

Install required tools first: **[Setup Guide](docs/setup-guide.md)** - Python, Java, Node.js, Android SDK, and Appium

### Quick Start

```bash
# omit if already cloned
git clone https://github.com/AlejandroAreiza/mobile-taf-bdd-appium.git
cd mobile-taf-bdd-appium
```

```bash
# Verify all requirements are installed (if not go to SetUp Guide):
nox -s verify_requirements

# Install project dependencies:
nox -s install

# Create Android emulator (Pixel API 35).
nox -s create_emulator

# Run tests
nox -s run_test

# Get Test Results (Allure)
nox -s allure_serve
```

### Running on BrowserStack (optional)

```bash
# 1. Create your .env from the template and fill in your credentials
cp .env.example .env

# 2. Upload the APK to BrowserStack and put the returned bs:// id in BROWSERSTACK_APP
curl -u "$BROWSERSTACK_USERNAME:$BROWSERSTACK_ACCESS_KEY" \
  -X POST "https://api-cloud.browserstack.com/app-automate/upload" \
  -F "file=@business/app/SwagLabs.apk"

# 3. Run
nox -s run_test -- --browserstack
```

Each run is grouped in a BrowserStack build named `Swag Labs Run <date time>`, with one session per scenario named after it and marked passed/failed.

---

## Quick Tasks

```bash
nox -l               # list all tasks
nox -s format        # Format code with black & isort
nox -s quality_check # Run linter and type checking
nox -s clean         # Clean environment, reports and .venv
```

---

## Test Results

Test reports and logs are generated in `reports/` after each run

### Bonus: Allure Reports (Optional)

For enhanced reporting with interactive dashboards, charts, and test history:

**1. Install Allure CLI:**

```bash
# macOS
brew install allure

# Windows
scoop install allure
```

**2. Generate and view reports:**

```bash
# Run tests
nox -s run_test

# Generate static HTML report
nox -s allure_generate

# Auto-generate and serve report (opens in browser)
nox -s allure_serve
```

**Features:**

- Interactive test execution timeline
- Step-by-step test breakdown with Allure decorators
- Automatic failure screenshots
- Test history and trends
- Detailed error stack traces

---

## Advanced Test Execution

Run specific tests using nox with Behave parameters:

```bash
# Run all tests (local emulator, default)
nox -s run_test

# Choose where to run: --local (default) or --browserstack
nox -s run_test -- --local --tags=@regression
nox -s run_test -- --browserstack --tags=@regression   # needs .env (see .env.example)

# Run the local emulator without a window (e.g. in CI)
nox -s run_test -- --headless --tags=@regression

# Run specific feature file
nox -s run_test -- user_authentication.feature

# Run tests with tags
nox -s run_test -- --tags=@regression
nox -s run_test -- --tags=@smoke

# Run specific scenario by name
nox -s run_test -- -n "Login attempt with invalid credentials"

# Run a single scenario (or a single Examples row) by line number
nox -s run_test -- user_authentication.feature:20
```

---

## Known Bugs 🐛

During testing, the following bugs were identified in the Swag Labs application:

### 1. Typo in Order Confirmation Message - Priority Low

**Severity:** Low
**Description:** The order confirmation popup displays "THANK YOU FOR YOU ORDER" instead of the grammatically correct "THANK YOU FOR YOUR ORDER".
**Location:** Checkout Overview screen
**Expected:** "THANK YOU FOR YOUR ORDER"
**Actual:** "THANK YOU FOR YOU ORDER"

### 2. Checkout Allows Empty Cart Purchase - Priority Critical

**Severity:** Critical
**Description:** The checkout process completes successfully even when all products are removed from the cart during the checkout overview step. The system should prevent order completion when the cart is empty.
**Steps to Reproduce:**

1. Add products to cart
2. Proceed to checkout and fill in shipping information
3. On the checkout overview screen, remove all products by swiping left
4. Tap "Finish" button
5. Order completes successfully with confirmation popup

**Expected:** Order should fail or display error when cart is empty
**Actual:** Order completes successfully and displays "THANK YOU FOR YOU ORDER" popup

---

## Future Improvements

Ideas to enhance the test automation framework:

### 1. Docker Integration

- Containerize test environment for complete isolation
- Include Appium server, Android emulator, and dependencies in Docker Compose
- Enable consistent execution in CICD

### 2. Jira Integration

- Automatic bug creation on test failures with screenshots and logs
- Link test cases to Jira requirements for traceability

### 3. Enhanced Logging with Observer Pattern

- Implement subscriber pattern for centralized log management
- Real-time log streaming to multiple outputs (console, file, external services)

### 4. Method Chaining for Fluent API

- Implement chainable methods in screen classes for improved readability
- Example: `login_screen.enter_username("user").enter_password("pass").tap_login()`
- Reduce code verbosity and enhance test maintainability

### 5. iOS Driver Implementation

- Complete cross-platform support with iOS driver
- Platform-specific configurations with unified test layer

### 6. Decouple the Framework from Nox

- Today `LocalLauncher` starts and stops the emulator and Appium by calling `nox -s ...`, so local runs need Nox installed
- Move that logic into a framework module (e.g. `config/utils/environment_manager.py`) used by both `LocalLauncher` and the Nox sessions
- Keeps Nox as an optional convenience layer and allows running plain `behave` from an IDE, a debugger, or CI

---

## Author

**Alejandro Areiza**
Senior SDET

🌌 Code Explorer | 🚀 Tech Innovator | 🧠 Problem Solver. I'm Alex, a passionate Engineer on a mission to turn dreams into reality through code.

[https://github.com/AlejandroAreiza](https://github.com/AlejandroAreiza)
