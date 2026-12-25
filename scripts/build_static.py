"""Genera las tarjetas fijas del perfil en assets/ (banner, encabezados, stack, proyectos).

Uso: python scripts/build_static.py
Datos tomados del portafolio (src/data/profile.ts y src/data/projects.ts).
"""
from theme import ROOT, WIDTH, Svg, text_width, wrap, write_pair

OUT = ROOT / "assets"

STACK = [
    ("Lenguajes", ["TypeScript", "JavaScript", "Python", "PHP", "SQL", "C / C++", "Bash"]),
    ("Frontend", ["React", "Next.js", "Nuxt", "Vue", "Tailwind CSS", "Vite"]),
    ("Backend y datos", ["Node.js", "Express", "Flask", "PostgreSQL", "Supabase", "Firebase"]),
    ("DevOps y pruebas", ["Docker", "GitHub Actions", "Vitest", "Playwright", "Vercel", "Render", "Arch Linux"]),
]

PROJECTS = [
    ("filacero", "FilaCero",
     "Sistema de gestión de turnos y ventanillas en PHP 8.5 y PostgreSQL.",
     "Kiosco de folios, QR privado por ticket, pantalla pública de sala, panel de operador y métricas diarias.",
     ["PHP 8.5", "PostgreSQL", "Neon", "Tailwind CSS 4", "PHPUnit", "PHPStan", "GitHub Actions", "Vercel"]),
    ("cloudbudget", "CloudBudget",
     "Finanzas personales en la nube con presupuestos, metas, gráficas SVG y PWA.",
     "JWT obligatorio, aislamiento por usuario y PostgreSQL 17 en Supabase.",
     ["Nuxt 4", "Express 5", "PostgreSQL", "Supabase", "Docker", "Vitest", "Playwright", "GitHub Actions", "Vercel"]),
    ("aulamentor", "AulaMentor AI",
     "Plataforma educativa adaptativa con analítica docente y backend Python.",
     "Monorepo con Nuxt 4 y una API en Flask + Pydantic sobre Cloud Firestore.",
     ["Nuxt 4", "Python", "Flask", "Pydantic", "Firestore", "Firebase Auth", "Pytest", "Vercel"]),
    ("pixel-voxel", "Pixel & Voxel",
     "Plataforma web comercial para un estudio de grabado láser e impresión 3D.",
     "Catálogo tipado, galería con fotos reales del taller, SEO local y cotización directa por WhatsApp.",
     ["Next.js 16", "React 19", "TypeScript", "Tailwind CSS", "Vitest", "Vercel"]),
    ("labcontrol", "LabControl UG",
     "Control y bitácora en tiempo real para laboratorios universitarios (Servicio Social DICIS).",
     "QR por mesa, checklist de entrada y salida, actualizaciones por SSE y bitácoras exportables a PDF.",
     ["React 19", "Vite", "Express 5", "Supabase", "PostgreSQL", "PDFKit", "Vitest", "Render"]),
]

SECTIONS = [("sobre-mi", "01", "Sobre mí"), ("stack", "02", "Stack principal"),
            ("proyectos", "03", "Proyectos"), ("actividad", "04", "Actividad en GitHub")]


def banner(theme):
    s = Svg(WIDTH, 340, "Fernando Tolentino, Ingeniero de Software en formación", theme)
    t = s.t
    s.defs.append(
        f'<radialGradient id="g1" cx="0.84" cy="0.42" r="0.5"><stop offset="0" stop-color="{t["accent"]}" '
        f'stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="g2" cx="0.02" cy="1" r="0.55"><stop offset="0" stop-color="{t["accent"]}" '
        f'stop-opacity="{t["glow"] * 0.55}"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">'
        f'<circle cx="13" cy="13" r="1.1" fill="{t["text"]}" fill-opacity="0.09"/></pattern>'
        '<linearGradient id="fade" x1="0" x2="1"><stop offset="0.35" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#fff"/></linearGradient><mask id="m"><rect width="1200" height="340" fill="url(#fade)"/></mask>'
        '<clipPath id="c"><rect x="0.5" y="0.5" width="1199" height="339" rx="22"/></clipPath>'
    )
    s.css.append(".orbit{transform-box:view-box;transform-origin:1000px 170px;animation:spin 22s linear infinite}"
                 "@keyframes spin{to{transform:rotate(360deg)}}")
    s.card()
    s.add('<g clip-path="url(#c)"><rect width="1200" height="340" fill="url(#g2)"/>'
          '<rect width="1200" height="340" fill="url(#g1)"/>'
          '<rect width="1200" height="340" fill="url(#dots)" mask="url(#m)"/></g>')
    # Órbita con iniciales
    s.add(f'<circle cx="1000" cy="170" r="122" fill="none" stroke="{t["border"]}"/>'
          f'<circle cx="1000" cy="170" r="92" fill="none" stroke="{t["tint_line"]}" stroke-dasharray="2 7" stroke-linecap="round"/>'
          f'<circle cx="1000" cy="170" r="60" fill="{t["card"]}" stroke="{t["tint_line"]}"/>'
          f'<g class="orbit"><circle cx="1000" cy="48" r="5.5" fill="{t["accent"]}"/></g>')
    s.text(1000, 184, "FT", "D", 40, anchor="middle")
    # Texto
    s.text(72, 96, "@ferchoesty-max", "M", 17, t["accent"])
    s.text(70, 164, "Fernando Tolentino", "D", 66)
    s.text(72, 208, "Ingeniero de Software en formación · Full-stack, APIs seguras y nube", "T", 22, t["muted"])
    w = s.pill(72, 250, "Disponible para prácticas y roles Jr. Full-Stack / Backend", dot=True)
    s.pill(72 + w + 12, 250, "Salamanca, Guanajuato, México", color=t["muted"])
    return s


def section(title_num, title):
    def build(theme):
        s = Svg(WIDTH, 84, title, theme)
        t = s.t
        s.defs.append(f'<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}" '
                      f'stop-opacity="0.55"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient>')
        s.text(2, 56, title_num, "M", 16, t["accent"])
        s.text(36, 58, title, "D", 34)
        x = 36 + text_width(title, "D", 34) + 24
        s.add(f'<rect x="{x:.1f}" y="45" width="{WIDTH - x:.1f}" height="1.5" rx="1" fill="url(#l)"/>')
        return s
    return build


def chip_rows(labels, x0, max_x, size, h, gap):
    """Coloca chips en filas; devuelve [(x, fila, etiqueta)] y número de filas."""
    out, x, row = [], x0, 0
    for label in labels:
        w = text_width(label, "M", size) + 32
        if x + w > max_x and x > x0:
            x, row = x0, row + 1
        out.append((x, row, label))
        x += w + gap
    return out, row + 1


def stack(theme):
    pad, label_w, chip_h, row_gap, group_gap = 40, 230, 38, 12, 20
    layout, y = [], pad
    for label, items in STACK:
        chips, rows = chip_rows(items, pad + label_w, WIDTH - pad, 15, chip_h, 10)
        layout.append((y, label, chips))
        y += rows * chip_h + (rows - 1) * row_gap + group_gap
    s = Svg(WIDTH, y - group_gap + pad, "Stack principal", theme)
    s.card()
    for gy, label, chips in layout:
        s.text(pad, gy + chip_h / 2 + 6, label, "M", 16, s.t["muted"])
        for x, row, item in chips:
            s.pill(x, gy + row * (chip_h + row_gap), item, size=15, h=chip_h)
    return s


def project(num, title, subtitle, detail, tech):
    def build(theme):
        pad, text_w = 44, 1000
        sub = wrap(subtitle, "T", 21, text_w)
        det = wrap(detail, "T", 17, text_w)
        chips, rows = chip_rows(tech, pad, WIDTH - pad, 14, 30, 8)
        y_sub = pad + 34 + 46
        y_det = y_sub + (len(sub) - 1) * 30 + 34
        y_chips = y_det + (len(det) - 1) * 26 + 30
        height = y_chips + rows * 30 + (rows - 1) * 8 + pad
        s = Svg(WIDTH, height, f"{title}: {subtitle}", theme)
        t = s.t
        s.card()
        s.text(pad, pad + 34, title, "D", 36)
        tw = text_width(title, "D", 36)
        s.pill(pad + tw + 18, pad + 8, "En vivo", size=14, h=30, dot=True)
        s.text(WIDTH - pad, pad + 30, num, "D", 30, t["faint"], anchor="end")
        for i, line in enumerate(sub):
            s.text(pad, y_sub + i * 30, line, "T", 21)
        for i, line in enumerate(det):
            s.text(pad, y_det + i * 26, line, "T", 17, t["muted"])
        for x, row, item in chips:
            s.pill(x, y_chips + row * 38, item, size=14, h=30, fill="none", color=t["muted"])
        return s
    return build


def button(theme):
    s = Svg(300, 64, "Ver portafolio", theme)
    t = s.t
    fill, color = (t["accent"], "#1a1a1d") if theme == "dark" else (t["accent_strong"], "#ffffff")
    s.add(f'<rect x="0" y="0" width="300" height="64" rx="32" fill="{fill}"/>')
    s.text(150, 41, "Ver portafolio  →", "M", 21, color, anchor="middle")
    return s


if __name__ == "__main__":
    write_pair(OUT, "banner", banner)
    write_pair(OUT, "button-portafolio", button)
    write_pair(OUT, "stack", stack)
    for slug, num, title in SECTIONS:
        write_pair(OUT, f"section-{slug}", section(num, title))
    for i, (slug, *rest) in enumerate(PROJECTS, 1):
        write_pair(OUT, f"project-{slug}", project(f"{i:02d}", *rest))
    print("listo:", sorted(p.name for p in OUT.glob("*.svg")))
