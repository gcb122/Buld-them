# GCB Theme Builder

Build your own custom Termux home-screen banner — title, font, colors,
border, a Kali-style prompt tail, and decorations — then save it and make
it show automatically every time you open Termux.

---

## Requirements

- Termux (Android) or any Linux terminal with Python 3
- Python 3.6+
- (Optional) `pyfiglet` for extra fonts: `pip install pyfiglet`

---

## Installation

1. Copy `gcb_theme_builder.py` into your Termux home folder.
2. Give it permission to run:

   ```bash
   chmod +x gcb_theme_builder.py
   ```

3. Run it:

   ```bash
   python3 gcb_theme_builder.py
   ```

---

## Step-by-Step Usage

### Step 1 — Open the Main Menu

When you run the script, you'll see the main menu:

```
=== GCB THEME BUILDER ===
Build your own custom Termux home-screen banners.

  1. Create new theme
  2. List saved themes
  3. Preview a saved theme
  4. Delete a theme
  5. Set auto-start banner
  6. Remove auto-start banner
  0. Exit

Select:
```

Type `1` and press **ENTER** to start building a new banner.

---

### Step 2 — Name Your Banner

```
=== CREATE NEW THEME ===

Banner title text (e.g. GCB): GCB
Name for this theme (e.g. Neon Night): Neon Kali
```

- **Banner title text** is the big ASCII word shown on the banner.
- **Theme name** is just a label to find this theme later in your saved list.

---

### Step 3 — Choose a Font

```
Choose a font style:
  1. Built-in Block Font (always available)
  2. Pyfiglet fonts (slant, big, banner3-D, digital, doom, standard)
Select: 1
```

The **Built-in Block Font** always works, even with no internet.
If you installed `pyfiglet`, option 2 unlocks extra fancy fonts.

---

### Step 4 — Choose Colors

```
Choose a color theme:
  1. Neon Cyan
  2. Neon Pink
  3. Matrix Green
  4. Fire Orange
  5. Deep Purple
  6. Ocean Blue
  7. Rainbow Cycle
Select: 1
```

Each option gives the banner a different neon color scheme.

---

### Step 5 — Choose a Border

```
Choose a border style:
  1. Double line
  2. Single line
  3. Dotted
  4. None
Select: 1
```

---

### Step 6 — Add a Tagline (optional)

```
Add a decorative tagline under the title (optional).
Example: 'Welcome to GCB Terminal' or 'Stay Sharp. Stay Secure.'
Tagline (leave blank for none): Welcome to GCB Terminal
```

Leave it blank if you don't want extra text under the title.

---

### Step 7 — Choose a Separator Decoration

```
Choose a separator/decoration line (shown above the prompt):
  1. ▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰
  2. ════════════════════
  3. ★ ─ ─ ─ ─ ─ ─ ─ ─ ─ ★
  4. • • • • • • • • • • •
  5. ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~
  6. (none)
Select: 1
```

---

### Step 8 — Choose a Kali-Style Prompt Tail

```
Choose a Kali-style prompt tail (shown at the end of the banner):
  1. Kali-style (boxed)
  2. Classic shell
  3. Root minimal
  4. Arrow style
  5. Custom template
Select: 1

Username to show [gcb]: gcb
Hostname to show [GCB]: GCB
Path to show [~]: ~
Use root symbol '#' instead of '$'? (y/n): y
```

If you pick **Custom template**, you can design your own prompt using
`{user}`, `{host}`, `{path}`, and `{sym}` as placeholders, e.g.:

```
{user}@{host} in {path} >{sym}
```

---

### Step 9 — Preview Your Banner

The script now shows exactly what your banner will look like:

```
=== PREVIEW ===

╔═══════════════════════════╗
║   ████   ████  ████        ║
║   █       █    █   █       ║
║   █  ██   █    ████        ║
║   █   █   █    █   █       ║
║   ████   ████  ████        ║
║                             ║
║  Welcome to GCB Terminal    ║
╚═══════════════════════════╝
▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰
┌──(gcb㉿GCB)-[~]
└─#
```

*(Colors won't show in plain text here, but in your terminal each part
is displayed in neon color.)*

---

### Step 10 — Save It

```
Save this theme? (y/n): y

[+] Saved: /home/you/themes/theme_neon_kali.py
```

Your banner is now saved as its own file inside the `themes/` folder.

---

### Step 11 — Make It Show Automatically

```
Make this show automatically every time you open Termux? (y/n): y

[+] Installed into ~/.bashrc — it will now appear on every new Termux session.
[i] To remove it later, use 'Remove auto-start banner' in the menu.
```

Answer `y` and the banner will appear **every time you open Termux** —
no need to run the script again.

---

## Managing Your Themes

From the main menu:

| Option | What it does |
|--------|--------------|
| `2` List saved themes   | Shows every theme you've created, with its settings |
| `3` Preview a theme     | Runs and displays a saved theme without changing anything |
| `4` Delete a theme      | Removes a saved theme file and its entry |
| `5` Set auto-start      | Choose any saved theme to auto-show on Termux startup |
| `6` Remove auto-start   | Stops any theme from auto-showing |

---

## Running a Saved Banner Manually

```bash
python3 themes/theme_neon_kali.py
```

---

## Troubleshooting

- **No colors shown / strange symbols** → Make sure your terminal supports 256 colors (Termux does by default).
- **Pyfiglet fonts option missing** → Install it with `pip install pyfiglet`.
- **Banner not showing on startup** → Check that `~/.bashrc` exists and is being loaded by your shell; re-run option `5` from the menu.
- **Want a totally fresh look** → Just run option `1` again to create another theme — your old ones stay saved.
