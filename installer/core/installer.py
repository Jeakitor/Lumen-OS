from installer.core.logger import setup_logger, log
from installer.core.hardware import detect_hardware
from installer.core.packages import PACKAGE_MAP, DE_PACKAGES
from installer.models.install_config import InstallConfig, UserConfig

import subprocess
import getpass
import os

def choose_profile():
    print("\nChoose installation profile:")
    print("1. Minimal (advanced users only, choose only if you know what you're doing)")
    print("2. Standard (recommended)")

    while True:
        choice = input("Enter choice (1-2): ").strip()

        if choice == "1":
            print("\nMinimal install selected.")
            print("This will install a barebones system.")
            confirm = input("Are you sure? (y/n): ").strip().lower()
            if confirm == "y":
                return "minimal"
            else:
                return "standard"

        elif choice == "2":
            return "standard"

        else:
            print("Invalid input. Please enter 1 or 2.")


def detect_package_manager():
    if os.path.exists("/etc/arch-release"):
        return "pacman"
    elif os.path.exists("/etc/debian_version"):
        return "apt"
    else:
        return "unknown"

def choose_de():
    print("\nChoose Desktop Environment:")
    print("1. XFCE  - Lightweight and simple")
    print("2. KDE   - Modern and customizable")
    print("3. GNOME - Clean and minimal")

    choice = input("Enter choice (1-3): ").strip()

    if choice == "1":
        return "xfce"
    elif choice == "2":
        return "kde"
    elif choice == "3":
        return "gnome"
    else:
        print("Invalid choice. Defaulting to XFCE.")
        return "xfce"


def choose_apps():
    print("\nSelect applications to install:")
    
    apps = {
        "1": "browser",
        "2": "code_editor",
        "3": "media_player",
        "4": "office_tools",
        "5": "git"
    }

    print("1. Web Browser")
    print("2. Code Editor")
    print("3. Media Player")
    print("4. Office Tools")
    print("5. Git / Dev Tools")

    choices = input("Enter choices (e.g. 1 3 5): ").split()

    selected = [apps[c] for c in choices if c in apps]

    if not selected:
        print("No apps selected.")
        return []
    else:
        return selected

###
def choose_timezone():
    print("\n=== Timezone Setup ===")

    zones = subprocess.check_output(
        "timedatectl list-timezones",
        shell=True
    ).decode().split("\n")

    while True:
        print("Common options:")
        print("1. Asia/Kolkata")
        print("2. Europe/London")
        print("3. America/New_York")
        print("4. Custom")

        choice = input("Choose option (1-4): ").strip()

        if choice == "1":
            return "Asia/Kolkata"
        elif choice == "2":
            return "Europe/London"
        elif choice == "3":
            return "America/New_York"
        elif choice == "4":
            while True:
                tz = input("Enter custom timezone: ").strip()
                if tz in zones:
                    return tz
                else:
                    print("Invalid timezone. Try again.")
        else:
            print("Invalid choice. Please enter 1-4.\n")

def choose_keyboard():
    print("\n=== Keyboard Layout Setup ===")

    print("Common options:")
    print("1. us")
    print("2. uk")
    print("3. in")
    print("4. Custom")

    choice = input("Choose option (1-4): ").strip()

    if choice == "1":
        return "us"
    elif choice == "2":
        return "uk"
    elif choice == "3":
        return "in"
    elif choice == "4":
        return input("Enter custom layout (e.g. de, fr): ").strip()
    else:
        print("Invalid choice. Defaulting to 'us'")
        return "us"

def create_user():
    print("\n=== User Setup ===")

    username = input("Enter username: ").strip()

    while True:
        password = getpass.getpass("Enter password: ").strip()
        confirm = getpass.getpass("Confirm password: ").strip()

        if password == confirm:
            break
        else:
            print("Passwords do not match. Try again.")

    print("\nUser type:")
    print("1. Student (restricted)")
    print("2. Admin (full access)")

    choice = input("Choose user type (1-2): ").strip()
    user_type = "admin" if choice == "2" else "student"

    return {
        "username": username,
        "password": password,
        "type": user_type
    }

def build_install_config():
    """Collect user selections and return an InstallConfig object."""

    profile = choose_profile()

    if profile == "minimal":
        de = None
        apps = []
    else:
        de = choose_de()
        apps = choose_apps()

    timezone = choose_timezone()
    keyboard = choose_keyboard()
    user_data = create_user()
    disk_mode = choose_disk()

    user = UserConfig(
        username=user_data["username"],
        password=user_data["password"],
        user_type=user_data["type"]
    )

    return InstallConfig(
        desktop=de,
        applications=apps,
        timezone=timezone,
        keyboard=keyboard,
        user=user,
        disk_mode=disk_mode
    )

###
def get_install_command(pkg, source):
    if source == "pacman":
        return f"sudo pacman -S --needed --noconfirm {pkg}"
    elif source == "apt":
        return f"sudo apt install -y {pkg}"
    elif source == "aur":
        return f"yay -S --noconfirm {pkg}"
    elif source == "flatpak":
        return f"flatpak install -y flathub {pkg}"
    else:
        return f"# Unknown source for {pkg}"


def choose_disk():
    print("\n=== Disk Setup ===")

    print("1. Use entire disk (automatic)")
    print("2. Manual partitioning (not implemented)")

    choice = input("Choose option (1-2): ").strip()

    if choice == "1":
        return "auto"
    elif choice == "2":
        return "manual"
    else:
        print("Invalid choice. Defaulting to automatic.")
        return "auto"


#
def simulate_install(config, execute=False):
    pm = detect_package_manager()

    print("\n=== Installation Plan ===")
    print("Installing base system...")

    # Desktop Environment
    if config.desktop:
        package_info = DE_PACKAGES.get(config.desktop)

        if package_info:
            pkg = package_info.get("package")
            source = package_info.get("source")

            if pkg and source:
                cmd = get_install_command(pkg, source)

                if execute:
                    subprocess.run(cmd, shell=True)
                else:
                    print(f" - {cmd}")
            else:
                print(
                    f" - Incomplete package definition "
                    f"for DE: {config.desktop}"
                )
        else:
            print(f" - No package found for DE: {config.desktop}")

    # Applications
    if config.applications:
        print("Installing selected applications:")

        for app in config.applications:
            package_info = PACKAGE_MAP.get(app)

            if package_info:
                pkg = package_info.get("package")
                source = package_info.get("source")

                if pkg and source:
                    cmd = get_install_command(pkg, source)

                    if execute:
                        subprocess.run(cmd, shell=True)
                    else:
                        print(f" - {cmd}")
                else:
                    print(f" - Incomplete package definition for app: {app}")
            else:
                print(f" - No package found for app: {app}")
    else:
        print("No additional applications selected")

    # User
    if config.user:
        print(f"Creating user: {config.user.username}")
        print(f"User type: {config.user.user_type}")

    # System configuration
    print(f"Setting timezone: {config.timezone}")
    print(f"Setting keyboard layout: {config.keyboard}")

    # Disk
    print(f"Disk setup mode: {config.disk_mode}")

    if config.disk_mode == "auto":
        print("Partitioning disk automatically...")
    else:
        print("Manual partitioning selected (not implemented)")

def main():
    ##
    print("\n==============================")
    print("     LUMEN OS INSTALLER")
    print("==============================")
    setup_logger()
    log("Installer started")
    print("Lumen OS Installer starting...")

    hardware = detect_hardware()

    print("\n=== Detected Hardware ===")
    for key, value in hardware.items():
        print(f"{key.upper()}: {value}")

    pm = detect_package_manager()
    config = build_install_config()   

    print("\n==============================")
    print("\n=== Installation Summary ===")
    print(f"Desktop Environment: {config.desktop}")
    print(f"Apps: {config.applications}")
    print(f"Keyboard: {config.keyboard}")
    print(f"Timezone: {config.timezone}")
    print(f"Disk Mode: {config.disk_mode}")

    if config.user:
        print(
            f"User: {config.user.username} "
            f"({config.user.user_type})"
        )
        ###
    print("\nThis installer will now apply your configuration:")
    print("\n=== Commands to be executed ===")

    print(f"timedatectl set-timezone {config.timezone}")
    print(f"loadkeys {config.keyboard}")

    if config.desktop:
        package_info = DE_PACKAGES.get(config.desktop)

        if package_info:
            print(get_install_command(package_info["package"], package_info["source"]))
        else:
            print(f"No package found for desktop: {config.desktop}")

    for app in config.applications:
        package_info = PACKAGE_MAP.get(app)

        if package_info:
            pkg = package_info.get("package")
            source = package_info.get("source")

            if pkg and source:
                print(get_install_command(pkg, source))
            else:
                print(f"Incomplete package definition for app: {app}")
        else:
            print(f"No package found for app: {app}")

    log(
        f"Final selection → "
        f"DE: {config.desktop}, "
        f"Apps: {config.applications}"
    )
    #
    print("\nChoose installation mode:")
    print("1. Simulate (safe)")
    print("2. Execute (experimental)")
    
    mode = input("Enter choice (1-2): ").strip()
        
    if mode == "2":
        confirm = input("\n This will run real install commands. Continue? (y/n): ").lower()
        if confirm == "y":
            simulate_install(config, execute=True)
        else:
            print("Execution cancelled.")
    else:    
        simulate_install(config, execute=False)
if __name__ == "__main__":
    main()

