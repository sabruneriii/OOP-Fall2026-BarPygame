# Virgin Bartending Game

A two-dimensional, single-player, non-alcoholic bartending game developed using Python 3.10 and Pygame for CSCI375: Object-Oriented Programming and Design Patterns.

## Project Information

| Field | Information |
|---|---|
| Course | CSCI375 – OOP & Design Patterns |
| Section | 1 |
| Semester | Fall 2026 |
| Major | Computer Science |
| Department | Computer Science |
| Repository | https://github.com/sabruneriii/OOP-Fall2026-BarPygame |

### Team Members

| Mav Username | GitHub Username |
|---|---|
| sabruneriii | sabruneriii |
| swbrassard | SamBrassard |

## Project Overview

Virgin Bartending Game is a proof-of-concept bartending video game in which players prepare non-alcoholic drinks for NPC customers within a limited amount of time.

The player must select the correct glass, liquid ingredient, and garnish for each requested drink. Correct selections advance drink preparation, while incorrect selections count as mistakes and reduce the score earned for that order.

The completed implementation includes a playable level with three customers, a scoring system that rewards accuracy and speed, adjustable audio settings, and a persistent local high-score leaderboard.

The project emphasizes object-oriented architecture, separation of responsibilities, automated testing, and the implementation of three design patterns: State, Strategy, and Template Method.

## Gameplay

### Level 1

The implemented level contains three sequential customer orders and a 180-second time limit.

Each order has three preparation stages:

1. **Glass Selection:** Choose the correct glass for the requested drink.
2. **Liquid Selection:** Choose the correct liquid ingredient.
3. **Garnish Selection:** Choose the correct garnish.

An incorrect selection records a mistake without advancing the preparation stage. A correct selection advances to the next stage.

When all three stages are completed, the order is scored and the next customer's order begins.

The timer runs continuously throughout the level. Completing all three orders successfully finishes the level. If the timer expires, the game ends the session and preserves points earned from previously completed orders.

Incomplete orders do not earn points.

### Controls

The game uses a graphical interface with mouse-driven selection buttons.

- **Mouse:** Navigate menus, select drink components, and adjust audio controls.
- **Escape:** Return to the previous screen where supported.
- **Keyboard:** Enter a player name on the score-submission screen.
- **Enter:** Submit a valid player name.
- **Backspace:** Delete characters from the entered name.

### Scoring

Each completed order receives points based on preparation accuracy and elapsed time.

The standard scoring strategy calculates:

```text
Accuracy = max(0, 1000 - 100 × mistakes)

Speed = max(0, 300 - 5 × ceil(elapsed_seconds))

Order Score = Accuracy + Speed
```

The maximum possible score for one order is 1,300 points, and the maximum possible score for all three orders is 3,900 points.

The final score is the sum of all completed order scores.

### High Scores

After successfully completing Level 1, players may enter a name to save their score or skip submission.

The local leaderboard:

- Stores up to ten scores.
- Sorts entries from highest to lowest.
- Validates player names and score values.
- Saves scores in versioned JSON format.
- Uses atomic file replacement to protect against incomplete writes.
- Displays an error when saved data cannot be loaded.

High scores are stored locally in `virgin-bartending-game/data/high_scores.json`.

## Requirements

The project is configured to run through Docker Compose.

The development environment uses:

- Python 3.10
- Pygame
- Docker Engine and Docker Compose
- Make
- Windows with WSL2 Ubuntu and WSLg for graphical execution

Additional Python dependencies are installed from the repository's `requirements.txt`.

The Docker image includes the development and documentation tools needed to run tests, perform static analysis, and generate UML diagrams.

A separate Python virtual environment is not required when using Docker.

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/sabruneriii/OOP-Fall2026-BarPygame.git
cd OOP-Fall2026-BarPygame
```

Build the Docker image:

```bash
make build
```

The repository contains one Docker Compose service named `game`.

The Docker container mounts the project directory so local source-code and asset changes are available inside the container.

## Running the Game

From the repository root, run:

```bash
make run
```

This command starts the Pygame application inside Docker using WSLg for graphical display and PulseAudio integration.

The game opens in a 1280 × 720 window and targets 60 frames per second.

For graphical execution on Windows, run the command from a working WSL2 environment with WSLg and Docker available.

### Main Menu

The main menu provides access to:

- Play
- Settings
- High Scores
- Exit

Selecting Play opens the level-selection screen, where the player can start Level 1.

The Settings screen allows the player to adjust music and sound-effects volume.

## Development Commands

All commands below are executed from the repository root.

| Command | Description |
|---|---|
| `make build` | Build the Docker image |
| `make run` | Launch the graphical game |
| `make run-test` | Run the pytest suite |
| `make run-test-coverage` | Run tests and generate a coverage report |
| `make check-style` | Check code formatting with Flake8 |
| `make fix-style` | Apply automatic formatting with autopep8 |
| `make check-types` | Run strict mypy type checking |
| `make run-security-check` | Run Bandit security analysis |
| `make create-uml` | Generate PlantUML diagrams |
| `make create-docs` | Generate Python API documentation |
| `make all` | Run style, type, security, and unit-test checks |
| `make reset-high-scores` | Delete the local high-score JSON file |
| `make clean-uml` | Remove generated UML images |

The `make reset-high-scores` target deletes the local leaderboard without modifying any game source files or artwork.

## Automated Testing and Quality Assurance

The project uses pytest to validate application behavior, gameplay logic, data models, persistence, rendering, and other implemented functionality.

The test suite includes unit tests, integration tests, and parameterized tests. Hypothesis is also available for property-based testing.

The application additionally uses:

- **Flake8:** Python style and formatting checks.
- **mypy:** Static type checking with strict settings.
- **Bandit:** Security-oriented static analysis.
- **Coverage.py / pytest-cov:** Statement coverage reporting.

At the final coverage review, the `bartending_game` package achieved **100% statement coverage**, with 1,263 statements and zero uncovered statements.

This measurement covers the application package and does not imply complete branch coverage or coverage of the optional sprite-preparation utilities.

### Running Tests

```bash
make run-test
```

To generate a statement-coverage report:

```bash
make run-test-coverage
```

The HTML coverage report is generated in:

```text
virgin-bartending-game/docs/htmlcov/
```

To run all standard quality checks:

```bash
make all
```

The automated tests run headlessly using SDL's dummy video driver, without requiring the graphical game window.

## Object-Oriented Design Patterns

Three design patterns are implemented in the finished application.

### 1. State Pattern

The State pattern manages the different graphical screens of the game.

`GameApp` acts as the context and maintains a reference to the active `GameState`.

`GameState` defines the shared interface for:

- `handle_event()`
- `update()`
- `render()`

The six concrete states are:

- `MainMenuState`
- `LevelSelectState`
- `GameplayState`
- `SettingsState`
- `ScoreSubmissionState`
- `HighScoresState`

`GameApp` delegates input handling, updates, and rendering to the current state. Navigation callbacks allow the application to transition between screens.

### 2. Strategy Pattern

The Strategy pattern separates scoring calculations from gameplay progression.

`ScoringStrategy` defines the abstract scoring interface, while `StandardScoringStrategy` implements the accuracy-and-speed formula.

`GameplayState` receives a scoring strategy through dependency injection, using `StandardScoringStrategy` by default.

This design allows scoring algorithms to be changed or substituted without rewriting the gameplay workflow.

### 3. Template Method Pattern

The Template Method pattern provides a shared selection algorithm for the three minigames.

`SelectionMinigame` defines `make_selection()`, which validates the input, checks available options, determines the correct answer, and returns a `SelectionResult`.

The subclasses implement stage-specific rules through `available_options()` and `correct_option()`:

- `GlassSelection`
- `LiquidSelection`
- `GarnishSelection`

`DrinkPreparation` coordinates progression between these minigames and records incorrect choices.

This separation avoids duplicating selection-validation logic across all three preparation stages.

## Software Architecture

The application separates graphical presentation, gameplay logic, data models, scoring, and persistence.

### Project Structure

```text
OOP-Fall2026-BarPygame/
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
├── README.md
└── virgin-bartending-game/
    ├── main.py
    ├── Makefile
    ├── bartending_game/
    │   ├── application/
    │   │   ├── app.py
    │   │   └── states/
    │   ├── gameplay/
    │   │   ├── session.py
    │   │   ├── preparation.py
    │   │   └── minigames/
    │   ├── models/
    │   ├── scoring/
    │   ├── persistence/
    │   ├── presentation/
    │   └── config.py
    ├── assets/
    │   ├── audio/
    │   └── images/
    ├── data/
    │   └── levels/
    ├── docs/
    │   ├── uml/
    │   └── sprite-preparation/
    ├── tests/
    └── tools/
```

### Architectural Responsibilities

**Application:** Manages the main Pygame loop, graphical states, navigation, and shared application services.

**Gameplay:** Manages timed sessions, customer order progression, drink preparation, and selection minigames.

**Models:** Provides validated customer, drink, level, settings, and high-score data structures.

**Scoring:** Defines the scoring interface and its standard implementation.

**Persistence:** Loads level definitions and manages the local leaderboard.

**Presentation:** Handles images, audio, selection panels, buttons, and other graphical elements.

## UML Documentation

The project includes UML documentation following the 4+1 architectural view model, along with diagrams of the implemented design patterns and important subsystems.

The PlantUML source files are located in:

```text
virgin-bartending-game/docs/uml/
```

The collection includes eleven diagrams:

| Diagram | Purpose |
|---|---|
| `01_logical_view.puml` | Main classes and architectural relationships |
| `02_use_case_view.puml` | Player interactions and game functionality |
| `03_process_view_sequence.puml` | Gameplay and score-submission sequence |
| `03_process_view_state_machine.puml` | Application screen and session transitions |
| `04_development_view.puml` | Package organization and dependencies |
| `05_physical_view.puml` | Local execution and deployment environment |
| `06_state_pattern.puml` | State pattern class relationships |
| `07_strategy_pattern.puml` | Strategy pattern class relationships |
| `08_template_method_pattern.puml` | Template Method class relationships |
| `09_gameplay_session.puml` | Gameplay and session management classes |
| `10_high_score_persistence.puml` | Score submission and persistence classes |

To regenerate all diagram images:

```bash
make create-uml
```

Generated PNG files are stored in:

```text
virgin-bartending-game/docs/uml/png/
```

### API Documentation

The project uses pdoc to generate browsable HTML documentation for the `bartending_game` Python package.

To generate the documentation:

```bash
make create-docs
```

The documentation homepage is located at:

```text
virgin-bartending-game/docs/code-docs/index.html
```

The generated pages describe the application's modules, classes, methods, and available docstrings.

## Sprite Development Utilities

The `tools/` directory contains four standalone Python utilities used during asset preparation.

| Utility | Purpose |
|---|---|
| `create_sprite_grid.py` | Generate a labeled coordinate-grid reference over a sprite sheet |
| `extract_customer_sprites.py` | Extract customer illustrations from character sheets |
| `extract_drink_sprite.py` | Extract individual sprites using supplied crop coordinates |
| `select_sprite_region.py` | Interactively identify source-image crop coordinates |

These scripts were used during development to prepare image assets. They are not needed to run the completed game.

The test suite includes `test_sprites.py`, which checks the expected game sprites for existence, successful loading, transparency, and visible image contents.

## Data and Persistence

### Level Definitions

Level configuration is loaded from:

```text
virgin-bartending-game/data/levels/level_1.json
```

Level 1 defines the level name, 180-second time limit, and three customer/drink pairs.

Customer and drink definitions are stored in the Python catalog at:

```text
virgin-bartending-game/bartending_game/models/catalog.py
```

### Leaderboard

Completed scores are stored in a local JSON file:

```text
virgin-bartending-game/data/high_scores.json
```

The file is created as necessary, and the leaderboard retains the ten highest scores.

Leaderboard data is local to the project environment. No online account, remote database, or network connection is required during gameplay.

## Current Scope and Limitations

This project is a playable proof of concept rather than a full commercial game.

The current implementation includes one level, three predefined customers, three predefined drinks, and three selection-based minigames.

The game does not include a separate tutorial screen, additional playable levels, or an online leaderboard.

The optional sprite utilities are development tools rather than runtime components.

## Project Status

The main gameplay features, scoring system, graphical state transitions, settings, persistent leaderboard, automated tests, and UML architecture documentation have been implemented.

The project demonstrates object-oriented design through clear class responsibilities, abstract interfaces, inheritance, composition, dependency injection, and the State, Strategy, and Template Method design patterns.