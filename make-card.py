"""Draws the profile card in three sizes from one text, and writes the README that shows them.

    python3 make-card.py

GitHub shows normal text in each visitor's own theme. A card stays dark for everyone. It comes
in three sizes because a picture made for a laptop is too small to read on a phone.
"""
import html
from pathlib import Path

PROJECT = 'https://github.com/aayushgarg-03/servicenow-to-notion'
LINKEDIN = 'https://www.linkedin.com/in/aayushgarg03'

# **bold** and [link] are the only marks. The whole card links to the project.
TEXT = [
    ('title', "Hi, I'm Aayush."),
    ('text', "I'm a backend engineer in Hyderabad. At DP World I work on the systems that tell customers where their shipping containers are."),
    ('point', "**Tracking that repairs itself.** When a shipping line changes something and our tracking breaks, an AI engine I built finds the cause and writes the fix. It takes under 10 minutes instead of 4 to 8 hours, and a person approves every fix."),
    ('point', "**A faster database.** I led a cross-team PostgreSQL program that helped cut server CPU by 46%, and split large tables with no downtime."),
    ('point', "**Recurring tasks for 600+ Walmart stores,** more than 10,000 a day."),
    ('text', "**Latest project:** [servicenow-to-notion] moves a company's help articles from ServiceNow to Notion, checks that nothing was lost, and shows which articles are missing."),
    ('text', "Codeforces Expert, CodeChef 4-star"),
]
SIZES = {'card.svg': (846, 32), 'card-tablet.svg': (560, 28), 'card-phone.svg': (360, 20)}  # width, padding

BACKGROUND, INK, LINK = '#0d1117', '#f0f6fc', '#4493f8'
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
SIZE, LINE, INDENT = 16, 25, 22

# Letter widths of Arial for the characters from space to ~, per 1000 of the font size. Visitors
# see their own system's font, and some are wider, so lines are broken 7% early.
REGULAR = [278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584]
BOLD    = [278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584]
SPARE = 1.07


def width(word, style, size):
    table = BOLD if style == 'bold' else REGULAR
    return sum(table[ord(c) - 32] for c in word) / 1000 * size * SPARE


def words(text):
    """The words of a text, each with its style."""
    out, style = [], 'plain'
    for part in text.replace('**', '\0*\0').replace('[', '\0[\0').replace(']', '\0]\0').split('\0'):
        if part == '*':
            style = 'plain' if style == 'bold' else 'bold'
        elif part in ('[', ']'):
            style = 'link' if part == '[' else 'plain'
        else:
            out += [(w, style) for w in part.split()]
    return out


def lines(text, room, size):
    """Breaks a text into lines that fit."""
    out, line, used = [], [], 0
    for word, style in words(text):
        w = width(word, style, size)
        if line and used + width(' ', style, size) + w > room:
            out.append(line)
            line, used = [], 0
        used += (width(' ', style, size) if line else 0) + w
        line.append((word, style))
    return out + [line]


def spans(line):
    """One line as SVG, with neighbouring words of the same style together."""
    runs = []
    for word, style in line:
        if runs and runs[-1][1] == style:
            runs[-1][0] += ' ' + word
        else:
            runs.append([word, style])
    look = {'plain': '', 'bold': ' font-weight="700"', 'link': f' fill="{LINK}" text-decoration="underline"'}
    return ' '.join(f'<tspan{look[s]}>{html.escape(t, quote=False)}</tspan>' if look[s] else html.escape(t, quote=False) for t, s in runs)


def plain(text):
    return text.replace('**', '').replace('[', '').replace(']', '')


def card(total, pad):
    body, y, before = [], pad, None
    for kind, text in TEXT:
        size = 22 if kind == 'title' else SIZE
        left = pad + (INDENT if kind == 'point' else 0)
        if before:
            y += {'title': 12, 'point': 8 if kind == 'point' else 18}.get(before, 16)
        if kind == 'point':
            body.append(f'<circle cx="{pad + 6}" cy="{y + LINE / 2:g}" r="2.5" fill="{INK}"/>')
        for line in lines('**' + text + '**' if kind == 'title' else text, total - pad - left, size):
            step = 28 if kind == 'title' else LINE
            body.append(f'<text x="{left}" y="{y + step / 2 + size * .36:.1f}" font-size="{size}">{spans(line)}</text>')
            y += step
        before = kind
    height = y + pad
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="{height}" viewBox="0 0 {total} {height}" role="img">\n'
            f'<title>About Aayush Garg</title>\n<rect width="{total}" height="{height}" rx="10" fill="{BACKGROUND}"/>\n'
            f'<g font-family="{FONT}" fill="{INK}">\n' + '\n'.join(body) + '\n</g>\n</svg>\n')


def main():
    here = Path(__file__).parent
    (here / 'assets').mkdir(exist_ok=True)
    for name, (total, pad) in SIZES.items():
        (here / 'assets' / name).write_text(card(total, pad))
    alt = html.escape(' '.join(plain(t) + ('' if t[-1] in '.!?' else '.') for _, t in TEXT))
    (here / 'README.md').write_text(f'''<p>
  <a href="{PROJECT}">
    <picture>
      <source media="(max-width: 767px)" srcset="assets/card-phone.svg">
      <source media="(max-width: 1011px)" srcset="assets/card-tablet.svg">
      <img src="assets/card.svg" width="100%" alt="{alt}">
    </picture>
  </a>
</p>

[See servicenow-to-notion]({PROJECT}) · [LinkedIn]({LINKEDIN})
''')


if __name__ == '__main__':
    main()
