from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.theme import Theme
from textual.widgets import (
    Button, Checkbox, Footer, Header, Input, Label, Select, Static,
)

from installer.core import validation
from installer.core.application_catalogue import load_application_catalogue
from installer.core.hardware import detect_hardware
from installer.models.install_config import InstallConfig, UserConfig


THEMES = [
    # Lumen Light: muted ivory, sand surfaces, restrained yellow, teal actions.
    Theme(
        name="lumen-light",
        primary="#426E65",
        secondary="#D6B96D",
        accent="#426E65",
        foreground="#302F29",
        background="#F1EBDD",
        surface="#E5DCC9",
        panel="#D9CBAF",
        success="#426E65",
        warning="#9A752A",
        error="#A64B43",
        dark=False,
    ),
    # Lumen Dark: keep the forest-green identity, with softer contrast.
    Theme(
        name="lumen-dark",
        primary="#8DBBB0",
        secondary="#D6B96D",
        accent="#D6B96D",
        foreground="#E4E5D9",
        background="#202925",
        surface="#29342E",
        panel="#3B4940",
        success="#8DBBB0",
        warning="#D6B96D",
        error="#E08B80",
        dark=True,
    ),
    # Catppuccin palettes retain their own colour identity.
    Theme(
        name="catppuccin-mocha",
        primary="#CBA6F7",
        secondary="#F9E2AF",
        accent="#F5C2E7",
        foreground="#CDD6F4",
        background="#1E1E2E",
        surface="#181825",
        panel="#313244",
        success="#A6E3A1",
        warning="#F9E2AF",
        error="#F38BA8",
        dark=True,
    ),
    Theme(
        name="catppuccin-latte",
        primary="#8839EF",
        secondary="#FE640B",
        accent="#EA76CB",
        foreground="#4C4F69",
        background="#EFF1F5",
        surface="#E6E9EF",
        panel="#CCD0DA",
        success="#40A02B",
        warning="#DF8E1D",
        error="#D20F39",
        dark=False,
    ),
]


STEPS = [
    ("Welcome", "Your new learning environment"),
    ("Hardware", "Your device"),
    ("Setup", "Choose your system"),
    ("Applications", "Choose your tools"),
    ("Review", "Account and configuration"),
]


class LumenInstaller(App):
    TITLE = "Lumen OS Installer"
    SUB_TITLE = "Student Edition · Demo"
    THEMES = THEMES

    CSS = """
    Screen {
        background: $background;
        color: $foreground;
    }

    Header {
        background: $surface;
        color: $foreground;
    }

    #banner {
        height: 4;
        padding: 0 2;
        background: $surface;
        border-bottom: solid $primary;
        align: left middle;
    }

    #brand {
        width: 1fr;
        height: 3;
        content-align: left middle;
    }

    #layout { height: 1fr; }

    #sidebar {
        width: 25;
        background: $surface;
        padding: 1 2;
        border-right: solid $panel;
    }

    #sidebar-heading {
        color: $primary;
        text-style: bold;
        margin: 1 0;
    }

    .step-nav {
        width: 100%;
        height: 3;
        margin: 0 0 1 0;
        border: none;
        background: $surface;
        color: $foreground;
        content-align: left middle;
    }

    .step-nav.active {
        background: $primary;
        color: $background;
        text-style: bold;
        border-left: thick $secondary;
    }

    #demo-note {
        margin-top: 2;
        color: $foreground 70%;
    }

    #content {
        width: 1fr;
        padding: 1 3;
    }

    /* height: auto lets long pages scroll instead of being cut off. */
    .step-page { width: 100%; height: auto; }
    .page-title {
        text-style: bold;
        color: $primary;
        margin: 1 0;
    }

    .page-description {
        margin-bottom: 2;
        color: $foreground;
    }

    .section-title {
        color: $primary;
        text-style: bold;
        margin-top: 1;
        margin-bottom: 1;
    }

    .field { margin-top: 1; margin-bottom: 0; }

    Input {
        margin-bottom: 1;
        border: round $panel;
    }

    Select { margin-bottom: 1; }

    Checkbox { margin-bottom: 1; }

    #hardware-card, #welcome-card {
        padding: 1 2;
        border: round $panel;
        background: $surface;
        margin: 1 0;
    }

    #summary {
        height: auto;
        min-height: 5;
        padding: 1 2;
        margin-top: 1;
        border: round $primary;
        background: $surface;
    }

    #status {
        height: 2;
        width: 1fr;
        content-align: left middle;
        color: $primary;
    }

    #bottom-bar {
        height: 3;
        padding: 0 1;
        background: $surface;
        border-top: solid $panel;
        align: center middle;
    }

    #back, #continue, #theme-toggle {
        min-width: 12;
        margin: 0 1 0 0;
    }

    #palette {
        width: 22;
        margin: 0 1;
    }

    Button { margin-right: 1; }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+r", "review", "Validate configuration"),
        ("left", "previous_step", "Previous step"),
        ("right", "next_step", "Next step"),
    ]

    def __init__(self):
        super().__init__()
        self.current_step = 0
        self.palette = "lumen"
        self.dark_mode = False
        self.catalogue = load_application_catalogue()

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="banner"):
            yield Static(
                "[bold]LUMEN OS[/bold]  Student Edition\n"
                "A lightweight computing environment built for learning.",
                id="brand",
            )

        with Horizontal(id="layout"):
            with Vertical(id="sidebar"):
                yield Static("INSTALLATION", id="sidebar-heading")
                for i, (name, description) in enumerate(STEPS):
                    yield Button(
                        f"{i + 1:02}   {name}",
                        id=f"step-nav-{i}",
                        classes="step-nav active" if i == 0 else "step-nav",
                        variant="default",
                    )
                yield Static(
                    "[bold]DEMO MODE[/bold]\n"
                    "This prototype previews your configuration.\n\n"
                    "No disks will be modified.",
                    id="demo-note",
                )

            with VerticalScroll(id="content"):
                with Vertical(id="step-0", classes="step-page"):
                    yield Static("Welcome to Lumen OS", classes="page-title")
                    yield Static(
                        "A lightweight computing environment designed "
                        "for students, learning, and everyday work.",
                        classes="page-description",
                    )
                    yield Static(
                        "[bold]Your system. Your workflow.[/bold]\n\n"
                        "Choose a desktop, select the tools you need, and "
                        "review your configuration before installation.\n\n"
                        "This prototype runs safely in demo mode. It will "
                        "not partition disks, install packages, or create "
                        "system accounts.",
                        id="welcome-card",
                    )
                    yield Button("Let's get started", id="welcome-next", variant="primary")

                with Vertical(id="step-1", classes="step-page"):
                    yield Static("Hardware overview", classes="page-title")
                    yield Static(
                        "Lumen checks your device so you can see what "
                        "the system is running on.",
                        classes="page-description",
                    )
                    yield Static("Detecting hardware...", id="hardware-card")

                with Vertical(id="step-2", classes="step-page"):
                    yield Static("Configure your system", classes="page-title")
                    yield Static(
                        "Choose a profile and desktop environment.",
                        classes="page-description",
                    )
                    yield Label("Installation profile", classes="section-title")
                    yield Select(
                        [
                            ("Standard — desktop and student tools", "standard"),
                            ("Minimal — base environment only", "minimal"),
                        ],
                        value="standard", allow_blank=False, id="profile",
                    )
                    yield Label("Desktop environment", classes="section-title")
                    yield Select(
                        [
                            ("XFCE — lightweight and simple", "xfce"),
                            ("KDE Plasma — modern and customizable", "kde"),
                            ("GNOME — clean and streamlined", "gnome"),
                        ],
                        value="xfce", allow_blank=False, id="desktop",
                    )
                    yield Label("Regional settings", classes="section-title")
                    yield Label("Timezone", classes="field")
                    yield Input(value="Asia/Kolkata", placeholder="e.g. Asia/Kolkata", id="timezone")
                    yield Label("Keyboard layout", classes="field")
                    yield Input(value="us", id="keyboard")

                with Vertical(id="step-3", classes="step-page"):
                    yield Static("Choose your applications", classes="page-title")
                    yield Static(
                        "Select the tools you want in your student setup.",
                        classes="page-description",
                    )
                    for app in self.catalogue:
                        yield Checkbox(
                            app["label"],
                            app["default_selected"],
                            id=f'app-{app["widget_id"]}',
                        )
                    yield Static(
                        "Minimal profile disables desktop and application selections.",
                        classes="page-description",
                    )

                with Vertical(id="step-4", classes="step-page"):
                    yield Static("Account and review", classes="page-title")
                    yield Static(
                        "Set your account details, then validate the configuration.",
                        classes="page-description",
                    )
                    yield Label("Username", classes="field")
                    yield Input(placeholder="Choose a username", id="username")
                    yield Label("Password", classes="field")
                    yield Input(placeholder="Choose a password", password=True, id="password")
                    yield Label("Confirm password", classes="field")
                    yield Input(placeholder="Re-enter password", password=True, id="confirm-password")
                    yield Label("Account type", classes="field")
                    yield Select(
                        [("Student", "student"), ("Administrator", "admin")],
                        value="student", allow_blank=False, id="user-type",
                    )
                    yield Button("Validate configuration", id="review", variant="primary")
                    yield Static(
                        "Your configuration summary will appear here.",
                        id="summary",
                    )

        with Horizontal(id="bottom-bar"):
            yield Button("← Back", id="back")
            yield Button("Continue →", id="continue", variant="primary")
            yield Static("", id="status")
            yield Select(
                [("Lumen", "lumen"), ("Catppuccin", "catppuccin")],
                value="lumen", allow_blank=False, id="palette",
            )
            yield Button("☾ Dark", id="theme-toggle")

        yield Footer()

    def on_mount(self) -> None:
        for theme in THEMES:
            self.register_theme(theme)
        self.apply_theme()

        try:
            hardware = detect_hardware()
            description = (
                f"[bold]CPU[/bold]  {hardware.get('cpu', 'Unknown')}\n"
                f"[bold]Architecture[/bold]  {hardware.get('architecture', 'Unknown')}\n"
                f"[bold]RAM[/bold]  {hardware.get('ram_mb', 'Unknown')} MB"
            )
        except Exception as exc:
            description = f"Hardware detection unavailable: {exc}"

        self.query_one("#hardware-card", Static).update(description)
        self.show_step(0)

    def apply_theme(self) -> None:
        if self.palette == "catppuccin":
            self.theme = "catppuccin-mocha" if self.dark_mode else "catppuccin-latte"
        else:
            self.theme = "lumen-dark" if self.dark_mode else "lumen-light"

        if self.is_mounted:
            self.query_one("#theme-toggle", Button).label = (
                "☀ Light" if self.dark_mode else "☾ Dark"
            )

    def show_step(self, index: int) -> None:
        self.current_step = max(0, min(index, len(STEPS) - 1))

        for i in range(len(STEPS)):
            self.query_one(f"#step-{i}", Vertical).display = i == self.current_step
            button = self.query_one(f"#step-nav-{i}", Button)
            if i == self.current_step:
                button.add_class("active")
            else:
                button.remove_class("active")

        self.query_one("#back", Button).disabled = self.current_step == 0
        self.query_one("#continue", Button).disabled = self.current_step == len(STEPS) - 1

        if self.current_step == len(STEPS) - 1:
            self.query_one("#continue", Button).label = "Finish"
        else:
            self.query_one("#continue", Button).label = "Continue →"

        self.query_one("#status", Static).update(
            f"Step {self.current_step + 1} of {len(STEPS)} · {STEPS[self.current_step][0]}"
        )
        self.query_one("#content", VerticalScroll).scroll_home(animate=False)

    def action_previous_step(self) -> None:
        self.show_step(self.current_step - 1)

    def action_next_step(self) -> None:
        if self.current_step < len(STEPS) - 1:
            self.go_to_step(self.current_step + 1)

    def action_review(self) -> None:
        if self.go_to_step(4):
            self.validate_configuration()

    def go_to_step(self, target: int) -> bool:
        """Move to a step. Going back is free; going forward stops at the first problem."""
        for step in range(self.current_step, target):
            if not self.check_step(step):
                return False
        self.show_step(target)
        return True

    def check_step(self, step: int) -> bool:
        """Check one step. On a problem, open it, focus the field and explain."""
        def value(field: str) -> str:
            return self.query_one(f"#{field}", Input).value

        checks = {
            2: [
                ("timezone", validation.timezone_error(value("timezone").strip())),
                ("keyboard", validation.keyboard_error(value("keyboard").strip())),
            ],
            4: [
                ("username", validation.username_error(value("username").strip())),
                ("password", validation.password_error(value("password"), value("confirm-password"))),
            ],
        }
        for field, error in checks.get(step, []):
            if error:
                self.show_step(step)
                self.query_one(f"#{field}", Input).focus()
                self.show_status(error)
                return False
        return True

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "palette":
            self.palette = str(event.value)
            self.apply_theme()
        elif event.select.id == "profile":
            minimal = event.value == "minimal"
            self.query_one("#desktop", Select).disabled = minimal
            for checkbox in self.query("#step-3 Checkbox"):
                checkbox.disabled = minimal

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id

        if button_id and button_id.startswith("step-nav-"):
            self.go_to_step(int(button_id.rsplit("-", 1)[1]))
        elif button_id == "welcome-next":
            self.go_to_step(1)
        elif button_id == "back":
            self.action_previous_step()
        elif button_id == "continue":
            self.action_next_step()
        elif button_id == "theme-toggle":
            self.dark_mode = not self.dark_mode
            self.apply_theme()
        elif button_id == "review":
            self.validate_configuration()

    def validate_configuration(self) -> None:
        if not (self.check_step(2) and self.check_step(4)):
            return

        get = self.query_one
        profile = str(get("#profile", Select).value)
        desktop = str(get("#desktop", Select).value)
        username = get("#username", Input).value.strip()
        password = get("#password", Input).value
        timezone = get("#timezone", Input).value.strip()
        keyboard = get("#keyboard", Input).value.strip()
        user_type = str(get("#user-type", Select).value)

        applications = []
        if profile != "minimal":
            applications = [
                app["config_id"]
                for app in self.catalogue
                if get(f'#app-{app["widget_id"]}', Checkbox).value
            ]

        config = InstallConfig(
            desktop=None if profile == "minimal" else desktop,
            applications=applications,
            timezone=timezone,
            keyboard=keyboard,
            user=UserConfig(
                username=username,
                password=password,
                user_type=user_type,
            ),
            disk_mode="demo",
        )

        # Never display or log the password.
        summary = (
            "[bold]Configuration validated[/bold]\n\n"
            f"Profile: {profile}\n"
            f"Desktop: {config.desktop or 'None (minimal)'}\n"
            f"Applications: {', '.join(config.applications) or 'None'}\n"
            f"Timezone: {config.timezone}\n"
            f"Keyboard: {config.keyboard}\n"
            f"User: {config.user.username} ({config.user.user_type})\n\n"
            "[bold]Demo only:[/bold] this previews the configuration. "
            "It does not install packages, create accounts, or modify disks."
        )
        get("#summary", Static).update(summary)
        # Wait for the new text to be laid out, then bring it into view.
        self.call_after_refresh(get("#summary", Static).scroll_visible, animate=False)
        self.show_status("Review complete. No system changes were made.")

    def show_status(self, message: str) -> None:
        self.query_one("#status", Static).update(message)


if __name__ == "__main__":
    LumenInstaller().run()
