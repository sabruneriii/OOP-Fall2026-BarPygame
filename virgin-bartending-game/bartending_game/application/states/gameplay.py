
"""Gameplay screen for a timed bartending level."""

from collections.abc import Callable

import pygame

from bartending_game.scoring.standard import StandardScoringStrategy
from bartending_game.scoring.strategy import ScoringStrategy
from bartending_game.gameplay.preparation import (
    DrinkPreparation,
    PreparationStage,
)
from bartending_game.presentation.selection_panel import SelectionPanel
from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.gameplay.minigames.base import SelectionResult
from bartending_game.gameplay.session import (
    GameSession,
    SessionStatus,
)
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button


class GameplayState(GameState):
    """Display an active gameplay session and its current order."""

    BACKGROUND_PATH = "images/backgrounds/bar_background.jpg"

    TEXT_COLOR = (255, 255, 255)
    SUBTEXT_COLOR = (220, 225, 235)
    PANEL_COLOR = (30, 40, 55)

    ORDER_PANEL_RECT = pygame.Rect(500, 145, 730, 540)

    BACK_RECT = pygame.Rect(30, 625, 180, 60)

    CUSTOMER_SIZE = (300, 420)

    STAGE_SOUNDS = {
        PreparationStage.GLASS: "glass_bottle",
        PreparationStage.LIQUID: "pouring",
        PreparationStage.GARNISH: "fruit_peeling",
    }

    def __init__(
        self,
        assets: AssetManager,
        session: GameSession,
        on_back: Callable[[], None],
        on_ui_click: Callable[[], None] | None = None,
        on_game_sound: Callable[[str], None] | None = None,
        scoring_strategy: ScoringStrategy | None = None,
        on_level_complete: Callable[[int], None] | None = None,
    ) -> None:
        """Prepare the gameplay screen and its shared services."""
        if not isinstance(session, GameSession):
            raise TypeError("session must be a GameSession.")

        self._assets = assets
        self._session = session
        self._on_back = on_back
        self._on_ui_click = on_ui_click
        self._on_game_sound = on_game_sound
        self._on_level_complete = on_level_complete

        self._scoring_strategy = (
            scoring_strategy
            if scoring_strategy is not None
            else StandardScoringStrategy()
        )

        self._order_start_time = self._session.remaining_time
        self._order_scores: list[int] = []

        self._background = assets.get_scaled_image(
            self.BACKGROUND_PATH,
            config.WINDOW_SIZE,
        )

        self._back_button = Button(
            self.BACK_RECT,
            self._on_back,
            label="Back",
        )

        self._customer_sprite: pygame.Surface | None = None
        self._loaded_customer_id: str | None = None

        self._refresh_customer_sprite()

        drink = self._session.current_drink
        self._preparation = (
            DrinkPreparation(drink)
            if drink is not None
            else None
        )

        self._selection_panel: SelectionPanel | None = None
        self._refresh_selection_panel(play_stage_sound=True)

    @property
    def session(self) -> GameSession:
        """Expose the active session for read access."""
        return self._session

    @property
    def preparation(self) -> DrinkPreparation | None:
        """Expose the current customer's drink preparation."""
        return self._preparation

    @property
    def order_scores(self) -> tuple[int, ...]:
        """Return scores for completed drink orders."""
        return tuple(self._order_scores)

    @property
    def total_score(self) -> int:
        """Return the accumulated session score."""
        return sum(self._order_scores)

    def _handle_panel_selection(self, selected_id: str) -> None:
        """Handle a graphical selection without returning its result."""
        self.select_option(selected_id)

    def _play_stage_sound(self) -> None:
        """Play the sound associated with the active preparation stage."""
        if self._preparation is None:
            return

        sound_name = self.STAGE_SOUNDS.get(
            self._preparation.stage
        )

        if sound_name is not None:
            self._play_game_sound(sound_name)

    def _refresh_selection_panel(
        self,
        play_stage_sound: bool = False,
    ) -> None:
        """Rebuild the panel for the active preparation stage."""
        self._selection_panel = None

        if self._session.status is not SessionStatus.ACTIVE:
            return

        if self._preparation is None:
            return

        minigame = self._preparation.current_minigame

        if minigame is None:
            return

        self._selection_panel = SelectionPanel(
            assets=self._assets,
            stage=self._preparation.stage,
            minigame=minigame,
            on_select=self._handle_panel_selection,
        )

        if play_stage_sound:
            self._play_stage_sound()

    def _play_game_sound(self, sound_name: str) -> None:
        """Play a gameplay sound when audio is available."""
        if self._on_game_sound is not None:
            self._on_game_sound(sound_name)

    def _refresh_customer_sprite(self) -> None:
        """Load the sprite for the current customer."""
        customer = self._session.current_customer

        if customer is None:
            self._customer_sprite = None
            self._loaded_customer_id = None
            return

        if customer.customer_id == self._loaded_customer_id:
            return

        self._customer_sprite = self._assets.get_scaled_image(
            customer.full_body_sprite,
            self.CUSTOMER_SIZE,
        )
        self._loaded_customer_id = customer.customer_id

    def select_option(self, selected_id: str) -> SelectionResult:
        """Process a selection for the current drink."""
        if self._session.status is not SessionStatus.ACTIVE:
            raise RuntimeError(
                "Cannot select options when the session is inactive."
            )

        if self._preparation is None:
            raise RuntimeError(
                "No active drink preparation."
            )

        result = self._preparation.make_selection(selected_id)

        if result.correct:
            self._play_game_sound("drink_correct")
        else:
            self._play_game_sound("drink_incorrect")

        if self._preparation.is_complete:
            self._complete_order()
        elif result.correct:
            self._refresh_selection_panel(play_stage_sound=True)

        return result

    def _complete_order(self) -> None:
        """Score the completed order and prepare the next drink."""
        if self._session.status is not SessionStatus.ACTIVE:
            return

        if self._preparation is None:
            return

        elapsed_seconds = (
            self._order_start_time - self._session.remaining_time
        )

        order_score = self._scoring_strategy.calculate_score(
            mistakes=self._preparation.mistakes,
            elapsed_seconds=elapsed_seconds,
        )

        self._session.complete_order()
        self._order_scores.append(order_score)

        if (
            self._session.completed_orders == len(self._session.level.orders)
            and self._on_level_complete is not None
        ):
            self._on_level_complete(self.total_score)

        self._refresh_customer_sprite()

        next_drink = self._session.current_drink

        self._preparation = (
            DrinkPreparation(next_drink)
            if next_drink is not None
            else None
        )

        self._order_start_time = self._session.remaining_time

        self._refresh_selection_panel(play_stage_sound=True)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle navigation and temporary gameplay input."""
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            if self._on_ui_click is not None:
                self._on_ui_click()

            self._on_back()
            return

        if self._back_button.handle_event(event):
            if self._on_ui_click is not None:
                self._on_ui_click()
            return

        if self._session.status is SessionStatus.ACTIVE:
            if self._selection_panel is not None:
                self._selection_panel.handle_event(event)

    def update(self, dt: float) -> None:
        """Advance the session's continuous countdown timer."""
        self._session.update(dt)

        if self._session.status is not SessionStatus.ACTIVE:
            self._refresh_customer_sprite()
            self._selection_panel = None

    def _draw_text(
        self,
        surface: pygame.Surface,
        message: str,
        position: tuple[int, int],
        size: int = 36,
        color: tuple[int, int, int] = TEXT_COLOR,
    ) -> None:
        """Draw one line of text at the supplied position."""
        font = pygame.font.Font(None, size)
        image = font.render(message, True, color)
        surface.blit(image, position)

    def _draw_active_session(self, surface: pygame.Surface) -> None:
        """Render the customer, recipe, and selection interface."""
        customer = self._session.current_customer
        drink = self._session.current_drink

        if customer is None or drink is None:
            return

        if self._customer_sprite is not None:
            surface.blit(self._customer_sprite, (80, 155))

        # Draw a translucent background behind order information.
        panel = pygame.Surface(
            self.ORDER_PANEL_RECT.size,
            pygame.SRCALPHA,
        )
        panel.fill((*self.PANEL_COLOR, 210))
        surface.blit(panel, self.ORDER_PANEL_RECT.topleft)

        order_number = self._session.completed_orders + 1
        total_orders = len(self._session.level.orders)

        self._draw_text(
            surface,
            f"Customer {order_number} of {total_orders}",
            (535, 180),
            36,
            self.SUBTEXT_COLOR,
        )

        self._draw_text(
            surface,
            customer.name,
            (535, 225),
            48,
        )

        self._draw_text(
            surface,
            f"Order: {drink.name}",
            (535, 290),
            40,
        )

        self._draw_text(
            surface,
            f"Glass: {drink.glass_id}",
            (535, 345),
            30,
            self.SUBTEXT_COLOR,
        )

        self._draw_text(
            surface,
            f"Ingredient: {drink.ingredient_id}",
            (535, 380),
            30,
            self.SUBTEXT_COLOR,
        )

        self._draw_text(
            surface,
            f"Garnish: {drink.garnish_id}",
            (535, 415),
            30,
            self.SUBTEXT_COLOR,
        )

        if self._preparation is not None:
            stage_labels = {
                PreparationStage.GLASS: "Select a Glass",
                PreparationStage.LIQUID: "Select a Liquid",
                PreparationStage.GARNISH: "Select a Garnish",
            }

            stage_label = stage_labels.get(
                self._preparation.stage,
                "",
            )

            self._draw_text(
                surface,
                stage_label,
                (535, 455),
                36,
            )

        if self._selection_panel is not None:
            self._selection_panel.draw(surface)

    def _draw_finished_session(self, surface: pygame.Surface) -> None:
        """Display the outcome after gameplay ends."""
        if self._session.status is SessionStatus.COMPLETED:
            message = "Level Complete!"
        else:
            message = "Time's Up!"

        self._draw_text(
            surface,
            message,
            (450, 260),
            72,
        )

        self._draw_text(
            surface,
            (
                "Orders completed: "
                f"{self._session.completed_orders}"
            ),
            (450, 350),
            42,
        )

    def render(self, surface: pygame.Surface) -> None:
        """Draw the gameplay interface."""
        surface.blit(self._background, (0, 0))

        self._draw_text(
            surface,
            self._session.level.name,
            (50, 40),
            64,
        )

        minutes, seconds = divmod(
            int(self._session.remaining_time + 0.999999),
            60,
        )

        self._draw_text(
            surface,
            f"Time: {minutes:02d}:{seconds:02d}",
            (950, 50),
            44,
        )

        self._draw_text(
            surface,
            f"Score: {self.total_score}",
            (950, 105),
            36,
        )

        if self._session.status is SessionStatus.ACTIVE:
            self._draw_active_session(surface)
        else:
            self._draw_finished_session(surface)

        self._back_button.draw(surface)
