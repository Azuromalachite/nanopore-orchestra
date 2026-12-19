"""Render the read-level acoustic audit as a standalone SVG using only Python."""
import json
import sys
from pathlib import Path


def render(report):
    ink, blue, orange, gray = "#202E32", "#0072B2", "#D55E00", "#526267"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 624" role="img">',
           '<title>Pitch persistence and sensitivity in ten reads</title>',
           '<rect width="1120" height="624" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#202E32">']

    def text(x, y, label, size=17, color=ink, weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}">{label}</text>')

    def line(x, y, u, v):
        svg.append(f'<path d="M{x} {y}L{u} {v}" stroke="#C7CDC9"/>')

    text(40, 37, "NANOPORE ORCHESTRA     /     ACOUSTICS", 15, gray)
    line(40, 53, 1080, 53)
    text(40, 99, "How easily can a steady tone hide in the current?", 33, weight=700)
    text(40, 136, "Read ID", weight=700)
    text(175, 136, "Original current", weight=700)
    text(686, 136, "Added 440 Hz tone", weight=700)
    text(175, 163, "● Observed", 16, blue)
    text(312, 163, "│ 95th percentile of noise model", 16, orange)
    for i, label in enumerate(("0.25×", "0.50×", "1.00×")):
        text(690 + i*130, 163, label, 16, gray)
    for i in range(5):
        x = 175 + i*112
        line(x, 179, x, 496)
        text(x-8, 520, f"{5*i}%", 15, gray)
    for i, row in enumerate(report["reads"]):
        y = 193 + 32*i
        text(40, y+6, row["read"][:8], 16)
        obs = 175 + 2240*row["pitch"]["persistence"]
        crit = 175 + 2240*row["pitch"]["null95"]
        line(obs, y, crit, y)
        svg.append(f'<circle cx="{obs:.2f}" cy="{y}" r="5.5" fill="{blue}"/>')
        svg.append(f'<path d="M{crit:.2f} {y-8}v16" stroke="{orange}" stroke-width="3"/>')
        for k, control in enumerate(row["positive_controls"]):
            detected = control["candidate_hz"] == 440 and control["holm_p"] <= .05
            label = "Yes" if detected else "–"
            text(699 + k*130, y+6, label, 17, blue if detected else gray, 700)
    text(175, 549, "Power fraction in the weakest quarter-second", 16)
    text(686, 549, "Tone RMS relative to background", 16)
    line(40, 567, 1080, 567)
    text(40, 598, "Yes = 440 Hz recovered with Holm-adjusted p ≤ 0.05. A dash indicates this test did not detect the added tone.", 16, gray)
    return '\n'.join(svg + ['</g></svg>']) + '\n'


if __name__ == "__main__":
    print(render(json.loads(Path(sys.argv[1]).read_text())), end="")
