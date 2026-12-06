#!/usr/bin/env python3
"""
GCB Theme Builder ("Theme") - v2
Build your own custom Termux home-screen banner: title, font, colors,
border, a Kali-style prompt tail, a decorative tagline, and extra
decorations — then auto-save it AND auto-install it so it shows every
time you open Termux (no need to re-run it manually).
"""

import os
import re
import sys
import json
import getpass
import datetime
import subprocess

THEMES_DIR = os.path.join(os.getcwd(), "themes")
REGISTRY_FILE = os.path.join(THEMES_DIR, "registry.json")
BASHRC_PATH = os.path.expanduser("~/.bashrc")
MARK_START = "# >>> GCB THEME BUILDER >>>"
MARK_END = "# <<< GCB THEME BUILDER <<<"

os.makedirs(THEMES_DIR, exist_ok=True)

try:
    import pyfiglet
    HAS_PYFIGLET = True
except ImportError:
    HAS_PYFIGLET = False


# ============================================================
# ANSI 256-color codes
# ============================================================
RESET = "\033[0m"
BOLD = "\033[1m"


def fg(code):
    return f"\033[38;5;{code}m"


COLOR_PRESETS = {
    "1": ("Neon Cyan", [51, 45, 39]),
    "2": ("Neon Pink", [198, 199, 200]),
    "3": ("Matrix Green", [46, 40, 34]),
    "4": ("Fire Orange", [196, 202, 208]),
    "5": ("Deep Purple", [93, 99, 135]),
    "6": ("Ocean Blue", [27, 33, 39]),
    "7": ("Rainbow Cycle", [196, 208, 226, 46, 51, 93, 201]),
}

BORDER_STYLES = {
    "1": ("Double line", "╔", "╗", "╚", "╝", "═", "║"),
    "2": ("Single line", "┌", "┐", "└", "┘", "─", "│"),
    "3": ("Dotted", "·", "·", "·", "·", "·", "·"),
    "4": ("None", "", "", "", "", "", ""),
}

SEPARATOR_STYLES = {
    "1": "▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰",
    "2": "════════════════════",
    "3": "★ ─ ─ ─ ─ ─ ─ ─ ─ ─ ★",
    "4": "• • • • • • • • • • •",
    "5": "~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~",
    "6": "(none)",
}

# Kali-style and other prompt "tails" the banner ends with.
# {user} {host} {path} get substituted; {sym} is # for root, $ otherwise.
PROMPT_STYLES = {
    "1": ("Kali-style (boxed)", "┌──({user}㉿{host})-[{path}]\n└─{sym} "),
    "2": ("Classic shell", "{user}@{host}:{path}{sym} "),
    "3": ("Root minimal", "root@{host}:~{sym} "),
    "4": ("Arrow style", "{user} ➜ {path} {sym} "),
    "5": ("Custom template", None),  # user supplies own template
}


# ============================================================
# Built-in 5x5 block font (works offline, no extra libs needed)
# ============================================================
FONT_5x5 = {
    "A": ["01110", "10001", "11111", "10001", "10001"],
    "B": ["11110", "10001", "11110", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "11110", "10000", "11111"],
    "F": ["11111", "10000", "11110", "10000", "10000"],
    "G": ["01111", "10000", "10011", "10001", "01111"],
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "11111"],
    "J": ["00001", "00001", "00001", "10001", "01110"],
    "K": ["10001", "10010", "11100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001"],
    "O": ["01110", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "11110", "10000", "10000"],
    "Q": ["01110", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "11110", "10010", "10001"],
    "S": ["01111", "10000", "01110", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100"],
    "Z": ["11111", "00010", "00100", "01000", "11111"],
    "0": ["01110", "10011", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00010", "00100", "11111"],
    "3": ["11110", "00001", "00110", "00001", "11110"],
    "4": ["10010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "11110"],
    "6": ["01110", "10000", "11110", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "00100"],
    "8": ["01110", "10001", "01110", "10001", "01110"],
    "9": ["01110", "10001", "01111", "00001", "01110"],
    " ": ["000", "000", "000", "000", "000"],
    "!": ["1", "1", "1", "0", "1"],
    "?": ["110", "001", "010", "000", "010"],
    "-": ["000", "000", "111", "000", "000"],
    "_": ["000", "000", "000", "000", "111"],
}


def render_block_font(text, color_codes):
    text = text.upper()
    rows = ["", "", "", "", ""]
    color_i = 0
    for ch in text:
        glyph = FONT_5x5.get(ch, FONT_5x5[" "])
        color = fg(color_codes[color_i % len(color_codes)])
        color_i += 1
        for r in range(5):
            line = glyph[r].replace("1", "█").replace("0", " ")
            rows[r] += color + line + RESET + " "
    return "\n".join(rows)


def render_pyfiglet_font(text, font_name, color_codes):
    art = pyfiglet.figlet_format(text, font=font_name)
    lines = art.split("\n")
    out = []
    color_i = 0
    for line in lines:
        if line.strip():
            color = fg(color_codes[color_i % len(color_codes)])
            out.append(color + line + RESET)
            color_i += 1
        else:
            out.append(line)
    return "\n".join(out)


def strip_ansi(s):
    return re.sub(r"\033\[[0-9;]*m", "", s)


def clear():
    os.system("clear" if os.name == "posix" else "cls")


def pause():
    input("\nPress ENTER to continue...")


def load_registry():
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE) as f:
            return json.load(f)
    return {}


def save_registry(reg):
    with open(REGISTRY_FILE, "w") as f:
        json.dump(reg, f, indent=2)


def slugify(name):
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_") or "theme"


# ============================================================
# Build flow - selection steps
# ============================================================
def pick_font():
    print("\nChoose a font style:")
    print("  1. Built-in Block Font (always available)")
    if HAS_PYFIGLET:
        print("  2. Pyfiglet fonts (slant, big, banner3-D, digital, doom, standard)")
    choice = input("Select: ").strip()
    if choice == "2" and HAS_PYFIGLET:
        fonts = ["slant", "big", "banner3-D", "digital", "doom", "standard"]
        for i, f in enumerate(fonts, 1):
            print(f"  {i}. {f}")
        fsel = input("Pick font number: ").strip()
        try:
            return "pyfiglet", fonts[int(fsel) - 1]
        except Exception:
            return "pyfiglet", "slant"
    return "block", None


def pick_colors():
    print("\nChoose a color theme:")
    for k, (name, _) in COLOR_PRESETS.items():
        print(f"  {k}. {name}")
    choice = input("Select: ").strip()
    return COLOR_PRESETS.get(choice, COLOR_PRESETS["1"])


def pick_border():
    print("\nChoose a border style:")
    for k, v in BORDER_STYLES.items():
        print(f"  {k}. {v[0]}")
    choice = input("Select: ").strip()
    return BORDER_STYLES.get(choice, BORDER_STYLES["1"])


def pick_tagline():
    print("\nAdd a decorative tagline under the title (optional).")
    print("Example: 'Welcome to GCB Terminal' or 'Stay Sharp. Stay Secure.'")
    tagline = input("Tagline (leave blank for none): ").strip()
    return tagline


def pick_separator():
    print("\nChoose a separator/decoration line (shown above the prompt):")
    for k, v in SEPARATOR_STYLES.items():
        print(f"  {k}. {v}")
    choice = input("Select: ").strip()
    sep = SEPARATOR_STYLES.get(choice, SEPARATOR_STYLES["1"])
    return "" if sep == "(none)" else sep


def pick_prompt():
    print("\nChoose a Kali-style prompt tail (shown at the end of the banner):")
    for k, (name, _) in PROMPT_STYLES.items():
        print(f"  {k}. {name}")
    choice = input("Select: ").strip()
    name, template = PROMPT_STYLES.get(choice, PROMPT_STYLES["1"])

    if template is None:  # custom template
        print("\nWrite your own template using {user} {host} {path} {sym} as placeholders.")
        print("Example: {user}@{host} in {path} >{sym} ")
        template = input("Template: ").strip() or "{user}@{host}:{path}{sym} "

    default_user = getpass.getuser() if hasattr(getpass, "getuser") else "gcb"
    user = input(f"Username to show [{default_user}]: ").strip() or default_user
    host = input("Hostname to show [GCB]: ").strip() or "GCB"
    path = input("Path to show [~]: ").strip() or "~"
    is_root = input("Use root symbol '#' instead of '$'? (y/n): ").strip().lower() == "y"
    sym = "#" if is_root else "$"

    return {"name": name, "template": template, "user": user, "host": host,
            "path": path, "sym": sym}


def render_prompt(prompt_cfg, color_codes):
    text = prompt_cfg["template"].format(
        user=prompt_cfg["user"], host=prompt_cfg["host"],
        path=prompt_cfg["path"], sym=prompt_cfg["sym"]
    )
    return fg(color_codes[0]) + BOLD + text + RESET


# ============================================================
# Full banner renderer
# ============================================================
def render_banner(title, font_mode, font_name, color_codes, border,
                   tagline, separator, prompt_cfg):
    if font_mode == "pyfiglet" and HAS_PYFIGLET:
        art = render_pyfiglet_font(title, font_name, color_codes)
    else:
        art = render_block_font(title, color_codes)

    bname, tl, tr, bl, br, h_line, v_line = border
    art_lines = art.split("\n")
    content_lines = list(art_lines)

    if tagline:
        content_lines.append("")
        content_lines.append(fg(color_codes[-1]) + tagline + RESET)

    width = max(len(strip_ansi(l)) for l in content_lines) + 4

    out = []
    if bname != "None":
        out.append(fg(color_codes[0]) + tl + h_line * width + tr + RESET)
    for line in content_lines:
        pad = width - len(strip_ansi(line))
        if bname != "None":
            out.append(fg(color_codes[0]) + v_line + RESET + "  " + line + " " * pad + "  " + fg(color_codes[0]) + v_line + RESET)
        else:
            out.append(line)
    if bname != "None":
        out.append(fg(color_codes[0]) + bl + h_line * width + br + RESET)

    if separator:
        out.append(fg(color_codes[0]) + separator + RESET)

    out.append(render_prompt(prompt_cfg, color_codes))

    return "\n".join(out)


# ============================================================
# Save theme as a standalone runnable file
# ============================================================
def save_theme(theme_name, title, font_mode, font_name, color_name, color_codes,
               border, tagline, separator, prompt_cfg):
    slug = slugify(theme_name)
    filepath = os.path.join(THEMES_DIR, f"theme_{slug}.py")

    script = f'''#!/usr/bin/env python3
"""
GCB Theme: {theme_name}
Auto-generated by GCB Theme Builder on {datetime.date.today()}.
"""
import re

RESET = "\\033[0m"
BOLD = "\\033[1m"

def fg(code):
    return f"\\033[38;5;{{code}}m"

TITLE = {title!r}
COLOR_CODES = {color_codes!r}
BORDER = {border!r}
TAGLINE = {tagline!r}
SEPARATOR = {separator!r}
PROMPT_CFG = {prompt_cfg!r}

FONT_5x5 = {FONT_5x5!r}

def strip_ansi(s):
    return re.sub(r"\\033\\[[0-9;]*m", "", s)

def render_block_font(text, color_codes):
    text = text.upper()
    rows = ["", "", "", "", ""]
    color_i = 0
    for ch in text:
        glyph = FONT_5x5.get(ch, FONT_5x5[" "])
        color = fg(color_codes[color_i % len(color_codes)])
        color_i += 1
        for r in range(5):
            line = glyph[r].replace("1", "\\u2588").replace("0", " ")
            rows[r] += color + line + RESET + " "
    return "\\n".join(rows)

def render_prompt(prompt_cfg, color_codes):
    text = prompt_cfg["template"].format(
        user=prompt_cfg["user"], host=prompt_cfg["host"],
        path=prompt_cfg["path"], sym=prompt_cfg["sym"]
    )
    return fg(color_codes[0]) + BOLD + text + RESET

def main():
    art = render_block_font(TITLE, COLOR_CODES)
    bname, tl, tr, bl, br, h_line, v_line = BORDER
    content_lines = art.split("\\n")
    if TAGLINE:
        content_lines.append("")
        content_lines.append(fg(COLOR_CODES[-1]) + TAGLINE + RESET)
    width = max(len(strip_ansi(l)) for l in content_lines) + 4
    out = []
    if bname != "None":
        out.append(fg(COLOR_CODES[0]) + tl + h_line * width + tr + RESET)
    for line in content_lines:
        pad = width - len(strip_ansi(line))
        if bname != "None":
            out.append(fg(COLOR_CODES[0]) + v_line + RESET + "  " + line + " " * pad + "  " + fg(COLOR_CODES[0]) + v_line + RESET)
        else:
            out.append(line)
    if bname != "None":
        out.append(fg(COLOR_CODES[0]) + bl + h_line * width + br + RESET)
    if SEPARATOR:
        out.append(fg(COLOR_CODES[0]) + SEPARATOR + RESET)
    out.append(render_prompt(PROMPT_CFG, COLOR_CODES))
    print("\\n".join(out))

if __name__ == "__main__":
    main()
'''
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(script)
    os.chmod(filepath, 0o755)

    reg = load_registry()
    reg[slug] = {
        "name": theme_name,
        "title": title,
        "font_mode": font_mode,
        "font_name": font_name,
        "color_name": color_name,
        "border_name": border[0],
        "tagline": tagline,
        "separator": separator,
        "prompt_name": prompt_cfg["name"],
        "file": filepath,
        "created": str(datetime.date.today()),
    }
    save_registry(reg)
    return filepath, slug


# ============================================================
# Auto-persist: install into ~/.bashrc so it shows every launch
# ============================================================
def install_to_bashrc(filepath):
    block = f"{MARK_START}\npython3 {filepath}\n{MARK_END}\n"

    existing = ""
    if os.path.exists(BASHRC_PATH):
        with open(BASHRC_PATH) as f:
            existing = f.read()

    if MARK_START in existing:
        # Replace the old block so there is only ever one active GCB theme.
        pattern = re.compile(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", re.DOTALL)
        existing = pattern.sub(block, existing)
    else:
        if existing and not existing.endswith("\n"):
            existing += "\n"
        existing += "\n" + block

    with open(BASHRC_PATH, "w") as f:
        f.write(existing)


def uninstall_from_bashrc():
    if not os.path.exists(BASHRC_PATH):
        return False
    with open(BASHRC_PATH) as f:
        existing = f.read()
    if MARK_START not in existing:
        return False
    pattern = re.compile(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", re.DOTALL)
    existing = pattern.sub("", existing)
    with open(BASHRC_PATH, "w") as f:
        f.write(existing)
    return True


# ============================================================
# Menu actions
# ============================================================
def create_theme():
    clear()
    print("=== CREATE NEW THEME ===\n")
    title = input("Banner title text (e.g. GCB): ").strip() or "GCB"
    theme_name = input("Name for this theme (e.g. Neon Night): ").strip() or title

    font_mode, font_name = pick_font()
    color_name, color_codes = pick_colors()
    border = pick_border()
    tagline = pick_tagline()
    separator = pick_separator()
    prompt_cfg = pick_prompt()

    clear()
    print("=== PREVIEW ===\n")
    print(render_banner(title, font_mode, font_name, color_codes, border,
                         tagline, separator, prompt_cfg))
    print()

    confirm = input("Save this theme? (y/n): ").strip().lower()
    if confirm != "y":
        print("\n[!] Discarded.")
        pause()
        return

    path, slug = save_theme(theme_name, title, font_mode, font_name, color_name,
                             color_codes, border, tagline, separator, prompt_cfg)
    print(f"\n[+] Saved: {path}")

    auto = input("Make this show automatically every time you open Termux? (y/n): ").strip().lower()
    if auto == "y":
        install_to_bashrc(path)
        print("[+] Installed into ~/.bashrc — it will now appear on every new Termux session.")
        print("[i] To remove it later, use 'Remove auto-start banner' in the menu.")
    else:
        print("[i] Not installed. Run it anytime with: python3 " + path)

    pause()


def list_themes():
    clear()
    print("=== SAVED THEMES ===\n")
    reg = load_registry()
    if not reg:
        print("No themes saved yet.")
    else:
        for slug, info in reg.items():
            print(f"  - {info['name']}  (title: '{info['title']}', font: {info['font_mode']}, "
                  f"color: {info['color_name']}, border: {info['border_name']}, "
                  f"prompt: {info.get('prompt_name', '-')}, created: {info['created']})")
            print(f"    file: {info['file']}")
    pause()


def preview_theme():
    clear()
    print("=== PREVIEW A SAVED THEME ===\n")
    reg = load_registry()
    if not reg:
        print("No themes saved yet.")
        pause()
        return
    for slug, info in reg.items():
        print(f"  {slug}: {info['name']}")
    slug = input("\nEnter theme id to preview: ").strip()
    if slug in reg:
        subprocess.run([sys.executable, reg[slug]["file"]])
    else:
        print("[!] Not found.")
    pause()


def delete_theme():
    clear()
    print("=== DELETE A THEME ===\n")
    reg = load_registry()
    if not reg:
        print("No themes saved yet.")
        pause()
        return
    for slug, info in reg.items():
        print(f"  {slug}: {info['name']}")
    slug = input("\nEnter theme id to delete: ").strip()
    if slug in reg:
        try:
            os.remove(reg[slug]["file"])
        except FileNotFoundError:
            pass
        del reg[slug]
        save_registry(reg)
        print("[+] Deleted.")
    else:
        print("[!] Not found.")
    pause()


def set_autostart():
    clear()
    print("=== SET AUTO-START BANNER ===\n")
    reg = load_registry()
    if not reg:
        print("No themes saved yet.")
        pause()
        return
    for slug, info in reg.items():
        print(f"  {slug}: {info['name']}")
    slug = input("\nEnter theme id to auto-start: ").strip()
    if slug in reg:
        install_to_bashrc(reg[slug]["file"])
        print(f"[+] '{reg[slug]['name']}' will now show every time you open Termux.")
    else:
        print("[!] Not found.")
    pause()


def remove_autostart():
    clear()
    print("=== REMOVE AUTO-START BANNER ===\n")
    if uninstall_from_bashrc():
        print("[+] Removed. No GCB banner will auto-show anymore.")
    else:
        print("[i] No auto-start banner was set.")
    pause()


def main_menu():
    while True:
        clear()
        print(fg(51) + BOLD + "=== GCB THEME BUILDER ===" + RESET)
        print("Build your own custom Termux home-screen banners.\n")
        print("  1. Create new theme")
        print("  2. List saved themes")
        print("  3. Preview a saved theme")
        print("  4. Delete a theme")
        print("  5. Set auto-start banner")
        print("  6. Remove auto-start banner")
        print("  0. Exit")
        choice = input("\nSelect: ").strip()

        if choice == "1":
            create_theme()
        elif choice == "2":
            list_themes()
        elif choice == "3":
            preview_theme()
        elif choice == "4":
            delete_theme()
        elif choice == "5":
            set_autostart()
        elif choice == "6":
            remove_autostart()
        elif choice == "0":
            print("Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice.")


if __name__ == "__mai
