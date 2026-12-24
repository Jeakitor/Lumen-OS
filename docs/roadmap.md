# Lumen OS 1.0 roadmap

**1.0 means:** a version the developer and a group of friends can install and use every day.

## Decisions (December 2026)

| Topic | Decision |
|---|---|
| Base | Debian 13 (trixie), x86-64 |
| Desktop | XFCE only for 1.0. KDE and GNOME come later. |
| Installer | Our own Textual interface and our own install engine |
| Network | Installation must work fully offline |
| Test hardware | VirtualBox first, then a Dell Latitude (i3-7020U, 8 GB). Weaker machines later. |
| Student account | No admin rights. Suitable for a school PC. |
| What sets it apart | Easy, deep desktop customisation, plus student tools that teach you how to use them |

## Milestones

Each one ends with something that can be shown working.

1. **Recover the installer.** Textual app, CSV catalogue, validation and tests in Git.
2. **Repeatable ISO.** One command builds a Lumen-branded live ISO with XFCE from this repo.
3. **Install engine.** The ISO installs to an empty virtual disk, offline, and that disk boots.
4. **Real hardware.** The same on the Latitude, including Wi-Fi, sound, sleep and brightness.
5. **Customisation.** Switch the whole look in one step, then save, share and undo it.
6. **Student tools and guides.** A chosen set of tools, each with a short built-in guide.
7. **Friends beta, then 1.0.** Friends install it themselves; we fix what they hit.

## How the install engine will work

```
choices in the UI -> InstallConfig -> plan (a list of steps) -> executor
```

- The **plan** is plain data. It can be shown to the user and tested without touching a disk.
- The **executor** is the only part allowed to change a disk. It stops at the first failure.
- Files are copied from the ISO's own system image, so no internet is needed.
- The first version only supports erasing one whole disk, after showing its name and size and asking for confirmation. No dual boot yet.

## Open problems

- **Student-only machines lock out their owner.** If the only account is a Student, nobody can
  install updates. Choosing Student must also create an administrator account.
- **VSCodium is not in Debian's repositories** and is currently mapped to Flatpak, which needs
  internet. For offline installs it has to be bundled in the ISO.
- **ISO size.** Offline means every selectable app ships in the image.
- **Desktop choice.** The installer still offers KDE and GNOME, which 1.0 will not include.
- **The live-build configuration is lost.** Only the files it placed in the image were recovered,
  under `iso/config/includes.chroot`.
