from dataclasses import dataclass, field


@dataclass
class UserConfig:
    username: str
    password: str
    user_type: str = "student"


@dataclass
class InstallConfig:
    desktop: str | None = None
    applications: list[str] = field(default_factory=list)

    timezone: str = "UTC"
    keyboard: str = "us"

    user: UserConfig | None = None

    disk_mode: str = "auto"
