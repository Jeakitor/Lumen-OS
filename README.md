# Lumen OS

Lumen OS is a lightweight, student-focused Linux system designed to simplify installation and improve usability on low-spec hardware.

---

## Overview

This repository contains the development of a modular Linux installation system that allows users to configure their environment before installation. The system focuses on accessibility, safety, and flexibility.

---

## Project Goal

Lumen OS aims to make Linux more accessible to students by reducing complexity, improving performance on older systems, and allowing users to tailor their environment based on their needs.

---

## Key Features

- Lightweight and optimized for low-spec hardware
- Profile-based installation (Minimal / Standard)
- Desktop environment selection (XFCE, KDE, GNOME)
- Application selection during setup
- Timezone and keyboard configuration
- Secure user creation
- Disk setup (simulated)
- Simulation and execution modes
- Package management abstraction

---

## Installer System

The system includes a modular CLI-based installer that:

- guides users through configuration
- validates input
- maps selections to system commands
- supports simulation before execution

---

## IB Computer Science Internal Assessment

This project was developed as part of an IB Computer Science Internal Assessment.

The IA submission corresponds to the CLI-based installer contained in the `final-ia` branch of this repository.

Within that branch, the relevant components are:

- `installer/core/` — Core installer logic
- `docs/` — Design, testing, and evaluation documentation

The IA version reflects a stable implementation of the system at the time of submission.

---

## System Design

The installer follows a structured architecture:

User Input → Processing → Command Mapping → Execution

This design separates configuration logic from system execution, allowing flexibility and future expansion.

---

## Running the Installer

The installer currently runs in demo mode: it never touches disks, packages or accounts.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m installer.ui.textual.app
```

Run the tests:

```bash
python -m unittest discover -s tests
```

See [docs/roadmap.md](docs/roadmap.md) for where the project is heading.
