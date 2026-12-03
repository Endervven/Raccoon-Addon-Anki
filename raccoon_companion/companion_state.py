"""Pure-Python state machine, progression, Pomodoro timer, and localization for the Raccoon Companion."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
import math
import random
from typing import Callable, Dict, List, Optional, Tuple


class RaccoonAction(str, Enum):
    IDLE = "idle"
    WASHING = "washing"
    HAPPY = "happy"
    EXCITED = "excited"
    EATING = "eating"
    ENCOURAGE = "encourage"
    SLEEPING = "sleeping"
    WAKING = "waking"
    DRAGGING = "dragging"
    WALKING = "walking"
    STUDYING = "studying"


class TreatKind(str, Enum):
    STRAWBERRY = "strawberry"
    COOKIE = "cookie"
    ACORN = "acorn"
    APPLE = "apple"
    MATCHA_CAKE = "matcha_cake"
    RAMEN = "ramen"
    GOLDEN_BERRY = "golden_berry"


class AccessoryKind(str, Enum):
    NONE = "none"
    GLASSES = "glasses"
    FLOWER = "flower"
    SCARF = "scarf"
    HEADPHONES = "headphones"
    GRAD_CAP = "grad_cap"


ACCESSORY_CATALOG: Dict[AccessoryKind, Dict[str, object]] = {
    AccessoryKind.NONE: {"cost": 0, "de": "Ohne Accessoire", "en": "No Accessory", "icon": "🦝"},
    AccessoryKind.GLASSES: {"cost": 0, "de": "Lernbrille", "en": "Scholar Glasses", "icon": "👓"},
    AccessoryKind.FLOWER: {"cost": 0, "de": "Kirschblüte", "en": "Blossom", "icon": "🌸"},
    AccessoryKind.SCARF: {"cost": 15, "de": "Kuschelschal", "en": "Cozy Scarf", "icon": "🧣"},
    AccessoryKind.HEADPHONES: {"cost": 25, "de": "Fokus-Kopfhörer", "en": "Focus Headphones", "icon": "🎧"},
    AccessoryKind.GRAD_CAP: {"cost": 40, "de": "Doktorhut", "en": "Graduation Cap", "icon": "🎓"},
}

GOURMET_TREAT_COSTS: Dict[TreatKind, int] = {
    TreatKind.STRAWBERRY: 0,
    TreatKind.COOKIE: 0,
    TreatKind.ACORN: 0,
    TreatKind.APPLE: 0,
    TreatKind.MATCHA_CAKE: 5,
    TreatKind.RAMEN: 8,
    TreatKind.GOLDEN_BERRY: 12,
}

LEVEL_TITLES: Dict[str, List[str]] = {
    "de": [
        "Neugieriger Welpe",
        "Fleißiger Sammler",
        "Karten-Entdecker",
        "Fokus-Künstler",
        "Waschbär-Gelehrter",
        "Meister des Wissens",
        "Großer Lern-Wächter",
    ],
    "en": [
        "Curious Kit",
        "Diligent Gatherer",
        "Card Explorer",
        "Focus Artist",
        "Raccoon Scholar",
        "Master of Recall",
        "Grand Study Guardian",
    ],
}


def xp_needed_for_level(level: int) -> int:
    return max(50, int(level) * 60)


def level_title(level: int, language: str = "de") -> str:
    titles = LEVEL_TITLES.get(language, LEVEL_TITLES["de"])
    idx = min(len(titles) - 1, max(0, int(level) - 1))
    return titles[idx]


@dataclass
class Particle:
    kind: str  # "heart", "star", "sparkle", "bubble", "zzz", "crumb", "confetti"
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    size: float = 10.0
    rotation: float = 0.0
    vrot: float = 0.0
    color: str = "#ff7aa2"

    @property
    def progress(self) -> float:
        if self.max_life <= 0:
            return 1.0
        return min(1.0, max(0.0, 1.0 - (self.life / self.max_life)))

    @property
    def alpha(self) -> float:
        p = self.progress
        if p < 0.15:
            return p / 0.15
        if p > 0.7:
            return max(0.0, (1.0 - p) / 0.3)
        return 1.0


MESSAGES: Dict[str, Dict[str, List[str]]] = {
    "de": {
        "greet": [
            "Hallo! Bereit zum Lernen? 🦝",
            "Schön, dass du da bist!",
            "Lass uns dein Tagesziel knacken!",
        ],
        "pet": [
            "Hihi, das kitzelt! ♥",
            "*schnurr* Danke für die Streicheleinheit!",
            "Das tut gut! Weiter so!",
            "Dein kleiner Waschbär mag dich sehr!",
        ],
        "treat": [
            "Mjam! So lecker! 🍓",
            "Nom nom nom! Danke!",
            "Beste Lern-Belohnung überhaupt!",
            "*knabber* Mehr Energie für Karten!",
        ],
        "gourmet_treat": [
            "WOW, ein Gourmet-Snack! Ich bin im Himmel! ✨",
            "Köstlich! +100% Lernmotivation! ♥",
        ],
        "wash": [
            "Erstmal Pfötchen waschen! ✨",
            "Blitzblanke Waschbär-Pfoten!",
            "Saubere Pfoten, klarer Kopf!",
        ],
        "good": [
            "Super gemacht!",
            "Sitzt perfekt! ✨",
            "Stark! Weiter so!",
        ],
        "easy": [
            "Kinderleicht für dich! ★",
            "Genial! Wie im Schlaf!",
            "Top-Antwort! ♥",
        ],
        "hard": [
            "Geschafft! Dranbleiben lohnt sich.",
            "Knapp, aber richtig! Weiter geht's!",
        ],
        "again": [
            "Kein Problem, Übung macht den Meister!",
            "Beim nächsten Mal klappt's bestimmt!",
            "Nicht aufgeben, ich glaub an dich!",
        ],
        "streak": [
            "{n} Karten in Folge! Wahnsinn! ★",
            "{n}er-Serie! Du bist nicht zu stoppen!",
            "Wow, schon {n} richtige am Stück! ♥",
        ],
        "deck_done": [
            "Stapel geschafft! Zeit für eine Pause! 🎉",
            "Alles gelernt! Ich bin stolz auf dich!",
        ],
        "goal_done": [
            "Tagesziel erreicht! Du bist spitze! 🎉",
            "100% Tagesziel! Bonus-Eicheln verdient! 🌰",
        ],
        "level_up": [
            "Level Up! Jetzt Level {lv}: {title}! ★",
        ],
        "pomo_break": [
            "Fokus-Block geschafft! Zeit für eine Pause! ☕",
            "Super durchgezogen! Gönn dir {min} Min. Pause!",
        ],
        "pomo_focus": [
            "Pause vorbei — neuer Fokus-Sprint! 💪",
        ],
        "wake": [
            "*gähn* Oh, geht es schon weiter?",
            "Wach und bereit!",
        ],
    },
    "en": {
        "greet": [
            "Hi! Ready to study? 🦝",
            "Glad you're here!",
            "Let's crush today's goal!",
        ],
        "pet": [
            "Hehe, that tickles! ♥",
            "*purr* Thanks for the headpats!",
            "So cozy! You've got this!",
            "Your little raccoon appreciates you!",
        ],
        "treat": [
            "Yum! So tasty! 🍓",
            "Nom nom nom! Thank you!",
            "Best study snack ever!",
            "*munch* Brain fuel!",
        ],
        "gourmet_treat": [
            "WHOA, a gourmet treat! Pure bliss! ✨",
            "Delicious! Study motivation maxed out! ♥",
        ],
        "wash": [
            "Time to wash these little paws! ✨",
            "Squeaky clean raccoon paws!",
            "Clean paws, sharp mind!",
        ],
        "good": [
            "Great job!",
            "Nailed it! ✨",
            "Keep it up!",
        ],
        "easy": [
            "Too easy for you! ★",
            "Brilliant! Effortless!",
            "Awesome recall! ♥",
        ],
        "hard": [
            "Got there! Persistence pays off.",
            "Tough one, good save!",
        ],
        "again": [
            "No worries, practice makes perfect!",
            "You'll get it next time!",
            "Keep going, I believe in you!",
        ],
        "streak": [
            "{n} in a row! Amazing! ★",
            "{n} card streak! Unstoppable!",
            "Whoa, {n} right in a row! ♥",
        ],
        "deck_done": [
            "Deck finished! Treat yourself! 🎉",
            "All done! So proud of you!",
        ],
        "goal_done": [
            "Daily goal complete! You rock! 🎉",
            "100% daily goal! Bonus acorns earned! 🌰",
        ],
        "level_up": [
            "Level Up! Now Level {lv}: {title}! ★",
        ],
        "pomo_break": [
            "Focus sprint done! Time for a break! ☕",
            "Awesome focus! Enjoy a {min}-min break!",
        ],
        "pomo_focus": [
            "Break over — fresh focus sprint! 💪",
        ],
        "wake": [
            "*yawn* Ready for more?",
            "Awake and cheering for you!",
        ],
    },
}


class PomodoroTimer:
    """Pure-Python Pomodoro focus/break state machine."""

    def __init__(self, focus_minutes: int = 25, break_minutes: int = 5) -> None:
        self.focus_minutes = max(1, int(focus_minutes))
        self.break_minutes = max(1, int(break_minutes))
        self.mode: str = "focus"
        self.running: bool = False
        self.remaining_seconds: float = self.focus_minutes * 60.0
        self.completed_focus_blocks: int = 0

    def configure(self, focus_minutes: int, break_minutes: int) -> None:
        self.focus_minutes = max(1, int(focus_minutes))
        self.break_minutes = max(1, int(break_minutes))
        if not self.running:
            self.reset(self.mode)

    def toggle(self) -> bool:
        self.running = not self.running
        return self.running

    def reset(self, mode: Optional[str] = None) -> None:
        if mode in ("focus", "break"):
            self.mode = mode
        self.running = False
        mins = self.focus_minutes if self.mode == "focus" else self.break_minutes
        self.remaining_seconds = mins * 60.0

    def step(self, dt: float) -> Optional[str]:
        """Advance timer; returns 'focus_done' or 'break_done' on phase completion."""
        if not self.running:
            return None
        self.remaining_seconds = max(0.0, self.remaining_seconds - dt)
        if self.remaining_seconds > 0.0:
            return None

        if self.mode == "focus":
            self.completed_focus_blocks += 1
            self.mode = "break"
            self.remaining_seconds = self.break_minutes * 60.0
            return "focus_done"
        self.mode = "focus"
        self.remaining_seconds = self.focus_minutes * 60.0
        return "break_done"

    def formatted(self) -> str:
        secs = max(0, int(math.ceil(self.remaining_seconds)))
        return f"{secs // 60:02d}:{secs % 60:02d}"


class CompanionState:
    """Manages animation timers, progression, Pomodoro, particles, and speech bubbles."""

    def __init__(
        self,
        language: str = "de",
        sleep_after_seconds: float = 90.0,
        enable_wandering: bool = True,
        show_speech_bubbles: bool = True,
        daily_goal: int = 50,
        focus_mode: bool = False,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.rng = rng or random.Random()
        self.language = language if language in MESSAGES else "de"
        self.sleep_after_seconds = max(0.0, float(sleep_after_seconds))
        self.enable_wandering = bool(enable_wandering)
        self.show_speech_bubbles = bool(show_speech_bubbles)
        self.daily_goal = max(1, int(daily_goal))
        self.focus_mode = bool(focus_mode)

        self.action: RaccoonAction = RaccoonAction.IDLE
        self.action_timer: float = 0.0
        self.time: float = 0.0
        self.idle_elapsed: float = 0.0
        self.idle_behavior_cooldown: float = self.rng.uniform(7.0, 14.0)

        # Blink & ear twitch
        self.blink_timer: float = 0.0
        self.next_blink: float = self.rng.uniform(2.2, 5.0)
        self.ear_twitch_side: int = 0
        self.ear_twitch_timer: float = 0.0
        self.next_ear_twitch: float = self.rng.uniform(3.0, 8.0)

        # Gaze / hover
        self.look_x: float = 0.0
        self.look_y: float = 0.0
        self.target_look_x: float = 0.0
        self.target_look_y: float = 0.0
        self.is_hovered: bool = False

        # Wandering offset
        self.wander_x: float = 0.0
        self.wander_dir: int = 1
        self.wander_target_x: float = 0.0
        self.drag_tilt: float = 0.0

        # Blush, treat, accessory
        self.blush: float = 0.35
        self.current_treat: TreatKind = TreatKind.STRAWBERRY
        self.accessory: AccessoryKind = AccessoryKind.GLASSES
        self.unlocked_accessories: List[str] = ["none", "glasses", "flower"]

        # Progression & stats
        self.xp: int = 0
        self.level: int = 1
        self.acorns: int = 15
        self.streak: int = 0
        self.session_cards: int = 0
        self.cards_celebrated: int = 0
        self.pets: int = 0
        self.treats: int = 0
        self.pomodoros_completed: int = 0
        self.daily_history: Dict[str, int] = {}
        self._goal_celebrated_today: str = ""

        self.pomodoro = PomodoroTimer()

        # Particles & speech bubble
        self.particles: List[Particle] = []
        self.speech_text: str = ""
        self.speech_timer: float = 0.0
        self.speech_max_timer: float = 3.5
        self._zzz_cooldown: float = 0.0
        self._crumb_cooldown: float = 0.0
        self._bubble_cooldown: float = 0.0

        self.on_stats_changed: Optional[Callable[[], None]] = None

    @staticmethod
    def today_key() -> str:
        return date.today().isoformat()

    @property
    def today_cards(self) -> int:
        return int(self.daily_history.get(self.today_key(), 0))

    @property
    def xp_to_next_level(self) -> int:
        return xp_needed_for_level(self.level)

    @property
    def title(self) -> str:
        return level_title(self.level, self.language)

    def set_language(self, lang: str) -> None:
        self.language = lang if lang in MESSAGES else "de"

    def set_accessory(self, acc: AccessoryKind) -> None:
        if acc.value in self.unlocked_accessories:
            self.accessory = acc
            if self.on_stats_changed:
                self.on_stats_changed()

    def unlock_or_equip_accessory(self, acc: AccessoryKind) -> Tuple[bool, str]:
        if acc.value in self.unlocked_accessories:
            self.accessory = acc
            if self.on_stats_changed:
                self.on_stats_changed()
            return True, "equipped"
        cost = int(ACCESSORY_CATALOG[acc]["cost"])
        if self.acorns < cost:
            return False, "insufficient_acorns"
        self.acorns -= cost
        self.unlocked_accessories.append(acc.value)
        self.accessory = acc
        self.set_action(RaccoonAction.EXCITED, duration=2.2)
        self.spawn_burst("sparkle", count=8)
        if self.on_stats_changed:
            self.on_stats_changed()
        return True, "unlocked"

    def buy_and_feed_treat(self, treat: TreatKind) -> bool:
        cost = GOURMET_TREAT_COSTS.get(treat, 0)
        if cost > 0 and self.acorns < cost:
            return False
        if cost > 0:
            self.acorns -= cost
        self.feed(treat, gourmet=(cost > 0))
        return True

    def add_xp(self, amount: int) -> bool:
        """Add XP and return True if the raccoon leveled up."""
        self.xp += max(0, int(amount))
        leveled = False
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            self.acorns += 10
            leveled = True
        if leveled:
            self.set_action(RaccoonAction.EXCITED, duration=3.2)
            self.spawn_burst("confetti", count=16)
            self.spawn_burst("star", count=6)
            self.say("level_up", duration=4.2, lv=self.level, title=self.title)
        return leveled

    def say(self, category: str, duration: float = 3.6, **fmt: object) -> None:
        if not self.show_speech_bubbles:
            return
        pool = MESSAGES.get(self.language, MESSAGES["de"]).get(category)
        if not pool:
            return
        template = self.rng.choice(pool)
        self.speech_text = template.format(**fmt) if fmt else template
        self.speech_max_timer = max(1.0, duration)
        self.speech_timer = self.speech_max_timer

    def clear_speech(self) -> None:
        self.speech_text = ""
        self.speech_timer = 0.0

    def greet(self) -> None:
        self.set_action(RaccoonAction.HAPPY, duration=2.0)
        self.spawn_burst("sparkle", count=5)
        self.say("greet", duration=4.0)

    def set_action(self, action: RaccoonAction, duration: float = 0.0) -> None:
        self.action = action
        self.action_timer = max(0.0, duration)
        if action not in (
            RaccoonAction.IDLE,
            RaccoonAction.SLEEPING,
            RaccoonAction.WASHING,
            RaccoonAction.WALKING,
            RaccoonAction.STUDYING,
        ):
            self.idle_elapsed = 0.0

    def wake_if_sleeping(self, speak: bool = False) -> bool:
        if self.action == RaccoonAction.SLEEPING:
            self.set_action(RaccoonAction.WAKING, duration=0.8)
            if speak:
                self.say("wake", duration=2.8)
            return True
        return False

    def pet(self) -> None:
        self.idle_elapsed = 0.0
        self.pets += 1
        self.blush = 1.0
        self.set_action(RaccoonAction.HAPPY, duration=2.4)
        self.spawn_burst("heart", count=5)
        leveled = self.add_xp(2)
        if not leveled:
            self.say("pet", duration=3.2)
        if self.on_stats_changed:
            self.on_stats_changed()

    def feed(self, treat: Optional[TreatKind] = None, gourmet: bool = False) -> None:
        self.idle_elapsed = 0.0
        self.treats += 1
        if treat is None:
            free_treats = [t for t, c in GOURMET_TREAT_COSTS.items() if c == 0]
            treat = self.rng.choice(free_treats)
        self.current_treat = treat
        self.blush = 0.95
        self.set_action(RaccoonAction.EATING, duration=3.3)
        self.spawn_burst("heart", count=5 if gourmet else 3)
        if gourmet:
            self.spawn_burst("sparkle", count=6)
        leveled = self.add_xp(15 if gourmet else 4)
        if not leveled:
            self.say("gourmet_treat" if gourmet else "treat", duration=3.5)
        if self.on_stats_changed:
            self.on_stats_changed()

    def wash_paws(self) -> None:
        self.idle_elapsed = 0.0
        self.set_action(RaccoonAction.WASHING, duration=3.4)
        self.spawn_burst("bubble", count=5)
        self.say("wash", duration=3.2)

    def start_drag(self) -> None:
        self.idle_elapsed = 0.0
        self.set_action(RaccoonAction.DRAGGING, duration=0.0)

    def update_drag_velocity(self, dx: float) -> None:
        target_tilt = max(-22.0, min(22.0, dx * 1.4))
        self.drag_tilt += (target_tilt - self.drag_tilt) * 0.35

    def end_drag(self) -> None:
        self.drag_tilt = 0.0
        self.set_action(RaccoonAction.HAPPY, duration=0.8)

    def _record_daily_card(self) -> bool:
        key = self.today_key()
        prev = int(self.daily_history.get(key, 0))
        self.daily_history[key] = prev + 1
        # Keep up to 90 days for the 12-week Onigiri-style activity heatmap
        if len(self.daily_history) > 90:
            for old_key in sorted(self.daily_history.keys())[:-90]:
                self.daily_history.pop(old_key, None)
        if prev < self.daily_goal <= prev + 1 and self._goal_celebrated_today != key:
            self._goal_celebrated_today = key
            return True
        return False

    def on_card_answered(self, ease: int) -> None:
        """React to an Anki card rating (1=Again, 2=Hard, 3=Good, 4=Easy)."""
        self.idle_elapsed = 0.0
        self.session_cards += 1
        goal_just_reached = self._record_daily_card()

        if ease <= 1:
            self.streak = 0
            self.acorns += 1
            leveled = self.add_xp(4)
            if not leveled:
                self.set_action(RaccoonAction.ENCOURAGE, duration=2.4)
                self.say("again", duration=3.5)
        else:
            self.streak += 1
            self.cards_celebrated += 1
            acorn_gain = 3 if ease >= 4 else 2
            xp_gain = 12 if ease >= 4 else 10
            self.acorns += acorn_gain
            if goal_just_reached:
                self.acorns += 20
                xp_gain += 40
            leveled = self.add_xp(xp_gain)

            if goal_just_reached and not leveled:
                self.set_action(RaccoonAction.EXCITED, duration=3.6)
                self.spawn_burst("confetti", count=20)
                self.spawn_burst("star", count=6)
                self.say("goal_done", duration=4.5)
            elif not leveled:
                if self.streak in (5, 10, 20, 30, 50, 75, 100) or (
                    self.streak > 100 and self.streak % 50 == 0
                ):
                    self.set_action(RaccoonAction.EXCITED, duration=3.0)
                    self.spawn_burst("confetti", count=14)
                    self.spawn_burst("star", count=5)
                    self.say("streak", duration=4.0, n=self.streak)
                elif ease >= 4:
                    self.set_action(RaccoonAction.EXCITED, duration=2.0)
                    self.spawn_burst("star", count=5)
                    if self.rng.random() < 0.45:
                        self.say("easy", duration=2.8)
                elif ease == 3:
                    self.set_action(RaccoonAction.HAPPY, duration=1.7)
                    self.spawn_burst("sparkle", count=4)
                    if self.rng.random() < 0.25:
                        self.say("good", duration=2.5)
                else:
                    self.set_action(RaccoonAction.HAPPY, duration=1.3)
                    self.spawn_burst("sparkle", count=2)
                    if self.rng.random() < 0.25:
                        self.say("hard", duration=2.6)

        if self.on_stats_changed:
            self.on_stats_changed()

    def on_deck_finished(self) -> None:
        self.idle_elapsed = 0.0
        self.acorns += 8
        leveled = self.add_xp(25)
        if not leveled:
            self.set_action(RaccoonAction.EXCITED, duration=3.8)
            self.spawn_burst("confetti", count=18)
            self.spawn_burst("heart", count=5)
            self.say("deck_done", duration=4.5)
        if self.on_stats_changed:
            self.on_stats_changed()

    def on_pomodoro_phase_done(self, phase_event: str) -> None:
        if phase_event == "focus_done":
            self.pomodoros_completed += 1
            self.acorns += 15
            leveled = self.add_xp(50)
            if not leveled:
                self.set_action(RaccoonAction.EXCITED, duration=3.5)
                self.spawn_burst("confetti", count=16)
                self.say("pomo_break", duration=5.0, min=self.pomodoro.break_minutes)
            if self.on_stats_changed:
                self.on_stats_changed()
        elif phase_event == "break_done":
            self.set_action(RaccoonAction.HAPPY, duration=2.0)
            self.spawn_burst("sparkle", count=6)
            self.say("pomo_focus", duration=4.0)

    def spawn_burst(self, kind: str, count: int = 5) -> None:
        palette = {
            "heart": ["#ff6b9d", "#ff8fab", "#fb6f92"],
            "star": ["#ffd166", "#ffbe0b", "#ffe066"],
            "sparkle": ["#fff3b0", "#a8e6cf", "#ffd166"],
            "bubble": ["#a0e7e5", "#b4f8c8", "#d4f1f4"],
            "confetti": ["#ff6b9d", "#ffd166", "#6ec6ff", "#80ed99", "#c77dff"],
            "crumb": ["#d4a373", "#faedcd", "#bc6c25"],
            "zzz": ["#9bb1ff", "#b8c0ff"],
        }
        colors = palette.get(kind, ["#ffd166"])
        for _ in range(count):
            angle = self.rng.uniform(-math.pi * 0.9, -math.pi * 0.1)
            speed = self.rng.uniform(22.0, 62.0) if kind != "confetti" else self.rng.uniform(40.0, 95.0)
            vx = math.cos(angle) * speed + self.rng.uniform(-14.0, 14.0)
            vy = math.sin(angle) * speed
            life = self.rng.uniform(0.9, 1.6)
            size = self.rng.uniform(8.0, 14.0) if kind != "confetti" else self.rng.uniform(5.0, 9.0)
            self.particles.append(
                Particle(
                    kind=kind,
                    x=self.rng.uniform(-0.22, 0.22),
                    y=self.rng.uniform(-0.35, -0.05),
                    vx=vx,
                    vy=vy,
                    life=life,
                    max_life=life,
                    size=size,
                    rotation=self.rng.uniform(0.0, 360.0),
                    vrot=self.rng.uniform(-160.0, 160.0),
                    color=self.rng.choice(colors),
                )
            )

    def step(self, dt: float) -> Optional[str]:
        """Advance animation, particles, and Pomodoro by dt seconds."""
        dt = max(0.0, min(0.2, dt))
        self.time += dt

        pomo_event = self.pomodoro.step(dt)
        if pomo_event:
            self.on_pomodoro_phase_done(pomo_event)

        # Smooth blush recovery
        target_blush = 0.75 if self.is_hovered else 0.35
        self.blush += (target_blush - self.blush) * min(1.0, dt * 3.0)

        # Smooth gaze tracking
        self.look_x += (self.target_look_x - self.look_x) * min(1.0, dt * 7.0)
        self.look_y += (self.target_look_y - self.look_y) * min(1.0, dt * 7.0)
        if not self.is_hovered and self.action in (RaccoonAction.IDLE, RaccoonAction.STUDYING):
            if self.rng.random() < dt * 0.45:
                self.target_look_x = self.rng.uniform(-0.65, 0.65)
                self.target_look_y = self.rng.uniform(-0.3, 0.35)

        # Natural blinking
        if self.action != RaccoonAction.SLEEPING:
            if self.blink_timer > 0.0:
                self.blink_timer = max(0.0, self.blink_timer - dt)
            else:
                self.next_blink -= dt
                if self.next_blink <= 0.0:
                    self.blink_timer = 0.14
                    self.next_blink = self.rng.uniform(2.3, 5.2)

        # Ear twitch
        if self.ear_twitch_timer > 0.0:
            self.ear_twitch_timer = max(0.0, self.ear_twitch_timer - dt)
            if self.ear_twitch_timer <= 0.0:
                self.ear_twitch_side = 0
        else:
            self.next_ear_twitch -= dt
            if self.next_ear_twitch <= 0.0:
                self.ear_twitch_side = self.rng.choice((-1, 1))
                self.ear_twitch_timer = 0.24
                self.next_ear_twitch = self.rng.uniform(3.2, 7.5)

        # Speech bubble countdown
        if self.speech_timer > 0.0:
            self.speech_timer = max(0.0, self.speech_timer - dt)
            if self.speech_timer <= 0.0:
                self.speech_text = ""

        # Update particles
        alive: List[Particle] = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0.0:
                continue
            if p.kind == "confetti":
                p.vy += 90.0 * dt
            elif p.kind in ("heart", "bubble", "zzz"):
                p.vy -= 10.0 * dt
                p.vx += math.sin(self.time * 4.0 + p.rotation) * 8.0 * dt
            p.x += (p.vx * dt) / 130.0
            p.y += (p.vy * dt) / 130.0
            p.rotation += p.vrot * dt
            alive.append(p)
        self.particles = alive

        # Action timers & transitions
        if self.action_timer > 0.0:
            self.action_timer -= dt
            if self.action_timer <= 0.0:
                self.action_timer = 0.0
                if self.action == RaccoonAction.WAKING:
                    self.action = RaccoonAction.STUDYING if self.focus_mode else RaccoonAction.IDLE
                elif self.action != RaccoonAction.DRAGGING:
                    self.action = RaccoonAction.STUDYING if self.focus_mode else RaccoonAction.IDLE
                    self.idle_behavior_cooldown = self.rng.uniform(6.0, 13.0)

        # Action-specific emitters
        if self.action == RaccoonAction.SLEEPING:
            self._zzz_cooldown -= dt
            if self._zzz_cooldown <= 0.0:
                self._zzz_cooldown = 1.45
                self.particles.append(
                    Particle(
                        kind="zzz",
                        x=0.18,
                        y=-0.22,
                        vx=self.rng.uniform(8.0, 16.0),
                        vy=-26.0,
                        life=1.7,
                        max_life=1.7,
                        size=12.0,
                        color="#8fa8ff",
                    )
                )
        elif self.action == RaccoonAction.WASHING:
            self._bubble_cooldown -= dt
            if self._bubble_cooldown <= 0.0:
                self._bubble_cooldown = 0.42
                self.particles.append(
                    Particle(
                        kind="bubble",
                        x=self.rng.uniform(-0.14, 0.14),
                        y=0.05,
                        vx=self.rng.uniform(-14.0, 14.0),
                        vy=self.rng.uniform(-35.0, -18.0),
                        life=1.0,
                        max_life=1.0,
                        size=self.rng.uniform(6.0, 10.0),
                        color="#a0e7e5",
                    )
                )
        elif self.action == RaccoonAction.EATING:
            self._crumb_cooldown -= dt
            if self._crumb_cooldown <= 0.0:
                self._crumb_cooldown = 0.35
                self.particles.append(
                    Particle(
                        kind="crumb",
                        x=self.rng.uniform(-0.08, 0.08),
                        y=0.02,
                        vx=self.rng.uniform(-22.0, 22.0),
                        vy=self.rng.uniform(12.0, 32.0),
                        life=0.65,
                        max_life=0.65,
                        size=4.5,
                        color="#e6b87d",
                    )
                )

        # Wandering movement
        if self.action == RaccoonAction.WALKING:
            step_x = self.wander_dir * 26.0 * dt
            self.wander_x += step_x
            if (self.wander_dir > 0 and self.wander_x >= self.wander_target_x) or (
                self.wander_dir < 0 and self.wander_x <= self.wander_target_x
            ):
                self.wander_x = self.wander_target_x
                self.action = RaccoonAction.IDLE
                self.action_timer = 0.0
                self.idle_behavior_cooldown = self.rng.uniform(6.0, 12.0)

        # Idle behavior scheduler & sleep timer
        if self.action == RaccoonAction.IDLE:
            self.idle_elapsed += dt
            if self.sleep_after_seconds > 0.0 and self.idle_elapsed >= self.sleep_after_seconds:
                self.set_action(RaccoonAction.SLEEPING, duration=0.0)
                return pomo_event

            self.idle_behavior_cooldown -= dt
            if self.idle_behavior_cooldown <= 0.0:
                roll = self.rng.random()
                if roll < 0.42:
                    self.set_action(RaccoonAction.WASHING, duration=3.0)
                elif roll < 0.72 and self.enable_wandering:
                    self.wander_target_x = self.rng.uniform(-28.0, 28.0)
                    if abs(self.wander_target_x - self.wander_x) > 4.0:
                        self.wander_dir = 1 if self.wander_target_x > self.wander_x else -1
                        self.set_action(RaccoonAction.WALKING, duration=3.0)
                elif roll < 0.88:
                    self.set_action(RaccoonAction.STUDYING, duration=4.0)
                else:
                    self.target_look_x = self.rng.uniform(-0.8, 0.8)
                    self.idle_behavior_cooldown = self.rng.uniform(5.0, 10.0)
        elif self.action in (RaccoonAction.WASHING, RaccoonAction.WALKING, RaccoonAction.STUDYING):
            self.idle_elapsed += dt
            if self.sleep_after_seconds > 0.0 and self.idle_elapsed >= self.sleep_after_seconds:
                self.set_action(RaccoonAction.SLEEPING, duration=0.0)

        return pomo_event
