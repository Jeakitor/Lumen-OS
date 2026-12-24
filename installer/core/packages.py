PACKAGE_MAP = {
    "browser": {
        "package": "firefox-esr",
        "source": "apt"
    },

    "code_editor": {
        "package": "com.vscodium.codium",
        "source": "flatpak"
    },

    "media_player": {
        "package": "vlc",
        "source": "apt"
    },

    "office_tools": {
        "package": "libreoffice",
        "source": "apt"
    },

    "git": {
        "package": "git",
        "source": "apt"
    }
}


DE_PACKAGES = {
    "xfce": {
        "package": "xfce4 xfce4-goodies",
        "source": "apt"
    },

    "kde": {
        "package": "kde-plasma-desktop",
        "source": "apt"
    },

    "gnome": {
        "package": "gnome",
        "source": "apt"
    }
}


def get_install_command(pkg, source):
    if source == "apt":
        return f"sudo apt install -y {pkg}"

    elif source == "flatpak":
        return f"flatpak install -y flathub {pkg}"

    else:
        return f"# Unknown package source for {pkg}"


#ARCH PACMAN USED ONLY FOR WHEN TESTING