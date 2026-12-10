#!/usr/bin/env python3
"""
Gera os SVGs autorais do perfil GitHub de Isac Freitas (Zackzinzz07):
- Banner "Ceu de Brasilia ao vivo" (dark e light), reagindo ao horario e clima real de Brasilia-DF
- Cards de projeto estilo estudio (dark e light)
- Painel editorial de Stack & Ferramentas (dark e light)

Zero dependencias externas (apenas biblioteca padrao do Python 3.12+).
"""

from __future__ import annotations

import argparse
import html
import json
import math
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

# Coordenadas de Brasilia, DF
BSB_LAT = -15.7939
BSB_LON = -47.8828
BRT = timezone(timedelta(hours=-3))

WMO_WEATHER_PT = {
    0: ("Céu limpo", "clear"),
    1: ("Quase limpo", "clear"),
    2: ("Parcialmente nublado", "cloudy"),
    3: ("Nublado", "cloudy"),
    45: ("Neblina", "cloudy"),
    48: ("Neblina", "cloudy"),
    51: ("Garoa leve", "rain"),
    53: ("Garoa", "rain"),
    55: ("Garoa forte", "rain"),
    61: ("Chuva leve", "rain"),
    63: ("Chuva", "rain"),
    65: ("Chuva forte", "rain"),
    80: ("Pancadas leves", "rain"),
    81: ("Pancadas de chuva", "rain"),
    82: ("Chuva forte", "rain"),
    95: ("Trovoada", "storm"),
    96: ("Trovoada com chuva", "storm"),
    99: ("Tempestade", "storm"),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def fetch_brasilia_weather() -> tuple[int | None, str, str]:
    """Busca temperatura e condicao atual em Brasilia via Open-Meteo (sem chave de API)."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={BSB_LAT}&longitude={BSB_LON}"
        f"&current=temperature_2m,weather_code&timezone=America%2FSao_Paulo"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Zackzinzz07-Profile-Action/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cur = data.get("current", {})
        temp = round(float(cur["temperature_2m"])) if "temperature_2m" in cur else None
        code = int(cur.get("weather_code", 0))
        label, kind = WMO_WEATHER_PT.get(code, ("Céu aberto", "clear"))
        return temp, label, kind
    except Exception:
        return None, "Brasília ao vivo", "clear"


def get_sky_palette(hour: int, weather_kind: str, mode: str) -> dict[str, str]:
    """Define a atmosfera do ceu de Brasilia integrada a paleta Grafite + Esmeralda."""
    is_night = hour < 6 or hour >= 19
    is_dawn = 6 <= hour < 8
    is_sunset = 17 <= hour < 19

    if mode == "dark":
        if is_night:
            sky_top, sky_mid, sky_bot = "#070b10", "#0b161b", "#102826"
        elif is_dawn:
            sky_top, sky_mid, sky_bot = "#0c1522", "#16303d", "#2b5c58"
        elif is_sunset:
            sky_top, sky_mid, sky_bot = "#10131e", "#2b2538", "#7c4230"
        else:
            sky_top, sky_mid, sky_bot = "#0a1722", "#10323f", "#175452"

        if weather_kind in ("rain", "storm"):
            sky_top, sky_mid, sky_bot = "#090d12", "#141d24", "#1b2c2d"

        return {
            "sky_top": sky_top,
            "sky_mid": sky_mid,
            "sky_bot": sky_bot,
            "border": "#232c36",
            "silhouette": "#090d11",
            "silhouette_back": "#0d151b",
            "ground": "#070a0e",
            "title": "#f8fafc",
            "subtitle": "#34d399",
            "tagline": "#cbd5e1",
            "pill_bg": "#0b1116",
            "pill_stroke": "#10b981",
            "pill_text": "#e2e8f0",
            "grid": "#34d399",
            "is_night": "1" if is_night else "0",
            "is_sunset": "1" if is_sunset else "0",
        }
    else:
        if is_night:
            sky_top, sky_mid, sky_bot = "#0f172a", "#132934", "#18413e"
        elif is_dawn:
            sky_top, sky_mid, sky_bot = "#1e3a5f", "#3b7687", "#8cc7b8"
        elif is_sunset:
            sky_top, sky_mid, sky_bot = "#1f2947", "#6b4760", "#d97757"
        else:
            sky_top, sky_mid, sky_bot = "#0f4c5c", "#1d7874", "#67b7a8"

        if weather_kind in ("rain", "storm"):
            sky_top, sky_mid, sky_bot = "#334155", "#475569", "#64748b"

        return {
            "sky_top": sky_top,
            "sky_mid": sky_mid,
            "sky_bot": sky_bot,
            "border": "#cbd5e1",
            "silhouette": "#0f172a",
            "silhouette_back": "#1e293b",
            "ground": "#0b1220",
            "title": "#ffffff",
            "subtitle": "#a7f3d0",
            "tagline": "#f1f5f9",
            "pill_bg": "#0b1220",
            "pill_stroke": "#34d399",
            "pill_text": "#f8fafc",
            "grid": "#ffffff",
            "is_night": "1" if is_night else "0",
            "is_sunset": "1" if is_sunset else "0",
        }


def build_banner_svg(now: datetime, temp: int | None, weather_label: str, weather_kind: str, mode: str) -> str:
    hour = now.hour
    minute = now.minute
    pal = get_sky_palette(hour, weather_kind, mode)
    is_night = pal["is_night"] == "1"
    is_sunset = pal["is_sunset"] == "1"

    time_str = f"{hour:02d}:{minute:02d} BRT"
    temp_part = f" · {temp}°C" if temp is not None else ""
    status_text = html.escape(f"BRASÍLIA, DF · {time_str}{temp_part} · {weather_label.upper()}")

    # Estrelas, sol ou lua
    celestial = ""
    if is_night and weather_kind not in ("rain", "storm"):
        stars = [
            (460, 32, 1.3), (512, 54, 1.0), (578, 24, 1.5), (636, 44, 1.1),
            (694, 28, 1.4), (748, 52, 1.0), (804, 26, 1.5), (856, 48, 1.2),
            (542, 76, 0.9), (668, 72, 1.1), (776, 78, 1.0), (488, 92, 0.8),
        ]
        celestial += "".join(
            f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#e2e8f0" opacity="0.78"/>'
            for sx, sy, r in stars
        )
        # Lua crescente limpa
        celestial += (
            '<circle cx="818" cy="54" r="16" fill="#f8fafc" opacity="0.92"/>'
            f'<circle cx="825" cy="49" r="14" fill="{pal["sky_top"]}"/>'
        )
    elif not is_night:
        # Posicao do sol acompanhando a hora (6h a 18h)
        prog = max(0.0, min(1.0, (hour + minute / 60 - 6) / 12.5))
        sun_x = 560 + prog * 265
        sun_y = 112 - math.sin(prog * math.pi) * 68
        sun_core = "#fdba74" if is_sunset else "#fef08a"
        sun_glow = "#fb923c" if is_sunset else "#fde047"
        celestial += (
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="34" fill="{sun_glow}" opacity="0.16"/>'
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="18" fill="{sun_glow}" opacity="0.30"/>'
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="10" fill="{sun_core}" opacity="0.95"/>'
        )

    # Nuvens suaves ou chuva
    weather_fx = ""
    if weather_kind in ("cloudy", "rain", "storm"):
        weather_fx += (
            '<g opacity="0.22" fill="#e2e8f0">'
            '<ellipse cx="620" cy="56" rx="58" ry="14"/>'
            '<ellipse cx="655" cy="50" rx="40" ry="12"/>'
            '<ellipse cx="785" cy="68" rx="64" ry="15"/>'
            '</g>'
        )
    if weather_kind in ("rain", "storm"):
        drops = []
        for i in range(26):
            rx = 470 + (i * 17) % 415
            ry = 22 + (i * 31) % 135
            drops.append(
                f'<line x1="{rx}" y1="{ry}" x2="{rx - 5}" y2="{ry + 14}" '
                f'stroke="#cbd5e1" stroke-width="1.2" opacity="0.42"/>'
            )
        weather_fx += "".join(drops)

    # Janelas acesas sutis nas torres do Congresso a noite
    tower_lights = ""
    if is_night:
        for row in range(6):
            ty = 118 + row * 9
            tower_lights += (
                f'<rect x="703" y="{ty}" width="8" height="2.2" fill="#34d399" opacity="0.55"/>'
                f'<rect x="723" y="{ty}" width="8" height="2.2" fill="#34d399" opacity="0.45"/>'
            )

    # Largura adaptativa da pilula de status (com folga segura para qualquer fonte mono)
    pill_w = max(310, min(510, int(len(status_text) * 7.4 + 54)))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="224" viewBox="0 0 900 224" role="img" aria-label="Isac Freitas - Full Stack Developer e AI Builder em Brasília">
  <defs>
    <linearGradient id="bsb-sky-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{pal["sky_top"]}"/>
      <stop offset="56%" stop-color="{pal["sky_mid"]}"/>
      <stop offset="100%" stop-color="{pal["sky_bot"]}"/>
    </linearGradient>
    <linearGradient id="emerald-line-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#10b981"/>
      <stop offset="60%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="banner-clip-{mode}">
      <rect x="0.75" y="0.75" width="898.5" height="222.5" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#banner-clip-{mode})">
    <!-- Fundo atmosferico -->
    <rect width="900" height="224" fill="url(#bsb-sky-{mode})"/>

    <!-- Grade tecnica bem sutil -->
    <g stroke="{pal["grid"]}" stroke-opacity="0.06" stroke-width="1">
      <line x1="0" y1="56" x2="900" y2="56"/>
      <line x1="0" y1="112" x2="900" y2="112"/>
      <line x1="0" y1="168" x2="900" y2="168"/>
      <line x1="150" y1="0" x2="150" y2="224"/>
      <line x1="300" y1="0" x2="300" y2="224"/>
      <line x1="450" y1="0" x2="450" y2="224"/>
      <line x1="600" y1="0" x2="600" y2="224"/>
      <line x1="750" y1="0" x2="750" y2="224"/>
    </g>

    {celestial}
    {weather_fx}

    <!-- Horizonte suave ao fundo (Cerrado / Lago Paranoa) -->
    <path d="M0 188 Q230 168 470 184 T900 176 L900 224 L0 224 Z" fill="{pal["silhouette_back"]}" opacity="0.58"/>

    <!-- Silhueta arquitetonica de Brasilia (lado direito) -->
    <g fill="{pal["silhouette"]}" stroke="{pal["silhouette"]}">
      <!-- Ponte JK (3 arcos iconicos) -->
      <path d="M446 196 Q476 146 506 196" fill="none" stroke-width="3.6" stroke-linecap="round"/>
      <path d="M482 196 Q512 142 542 196" fill="none" stroke-width="3.6" stroke-linecap="round"/>
      <path d="M518 196 Q548 146 578 196" fill="none" stroke-width="3.6" stroke-linecap="round"/>
      <line x1="440" y1="194" x2="584" y2="194" stroke-width="3"/>

      <!-- Catedral Metropolitana de Brasilia (arcos hiperboloides) -->
      <g fill="none" stroke-width="2.4" stroke-linecap="round">
        <path d="M604 196 Q616 172 608 158"/>
        <path d="M610 196 Q619 172 615 156"/>
        <path d="M618 196 Q622 172 622 155"/>
        <path d="M626 196 Q625 172 629 156"/>
        <path d="M634 196 Q628 172 636 158"/>
        <path d="M640 196 Q632 172 642 160"/>
      </g>
      <path d="M602 196 L642 196" stroke-width="3"/>

      <!-- Congresso Nacional (Cupula Senado + Torres Gemeas + Prato Camara) -->
      <rect x="656" y="182" width="174" height="14" stroke="none"/>
      <path d="M660 182 A20 15 0 0 1 700 182 Z" stroke="none"/>
      <rect x="700" y="108" width="14" height="74" rx="1" stroke="none"/>
      <rect x="720" y="108" width="14" height="74" rx="1" stroke="none"/>
      <rect x="714" y="136" width="6" height="4" stroke="none"/>
      <path d="M746 168 Q774 190 802 168 L802 182 L746 182 Z" stroke="none"/>

      <!-- Torre de TV (extrema direita) -->
      <line x1="854" y1="196" x2="854" y2="112" stroke-width="2.4"/>
      <polygon points="844,196 854,154 864,196" stroke="none"/>
      <rect x="847" y="148" width="14" height="5" rx="1" stroke="none"/>
    </g>

    {tower_lights}

    <!-- Base / Chao e linha de acento esmeralda -->
    <rect x="0" y="196" width="900" height="28" fill="{pal["ground"]}" opacity="0.92"/>
    <rect x="34" y="196" width="380" height="2" fill="url(#emerald-line-{mode})"/>

    <!-- Conteudo editorial (lado esquerdo) -->
    <!-- Pilula ao vivo -->
    <rect x="34" y="28" width="{pill_w}" height="26" rx="13" fill="{pal["pill_bg"]}" fill-opacity="0.72" stroke="{pal["pill_stroke"]}" stroke-opacity="0.55" stroke-width="1"/>
    <circle cx="50" cy="41" r="4" fill="#10b981"/>
    <circle cx="50" cy="41" r="7" fill="#10b981" opacity="0.25"/>
    <text x="64" y="45" fill="{pal["pill_text"]}" font-size="11" font-weight="600" letter-spacing="0.4" font-family="{MONO}">{status_text}</text>

    <!-- Nome e posicionamento -->
    <text x="34" y="102" fill="{pal["title"]}" font-size="36" font-weight="700" letter-spacing="-0.8" font-family="{SANS}">Isac Freitas</text>
    <text x="34" y="130" fill="{pal["subtitle"]}" font-size="15.5" font-weight="600" font-family="{MONO}">Full Stack Developer · AI Builder</text>
    <text x="34" y="160" fill="{pal["tagline"]}" font-size="13.5" font-family="{SANS}">Sistemas web, atendimento com IA e automações que tiram trabalho manual do caminho.</text>

    <!-- Assinatura discreta na base -->
    <text x="34" y="214" fill="#94a3b8" font-size="10.5" font-family="{MONO}">Zackzinzz07 · ADS UniCEUB · Agentes &amp; Engenharia Full Stack</text>
    <text x="866" y="214" text-anchor="end" fill="#64748b" font-size="10.5" font-family="{MONO}">atualizado via GitHub Actions</text>
  </g>

  <!-- Borda externa limpa -->
  <rect x="0.75" y="0.75" width="898.5" height="222.5" rx="14" fill="none" stroke="{pal["border"]}" stroke-width="1.2"/>
</svg>
'''


def build_project_card_svg(
    *,
    eyebrow: str,
    metric: str,
    title: str,
    line1: str,
    line2: str,
    stack: str,
    featured: bool,
    mode: str,
) -> str:
    if mode == "dark":
        bg = "#0f141a"
        bg2 = "#111b1e" if featured else "#121820"
        border = "#10b981" if featured else "#242e38"
        border_op = "0.52" if featured else "1"
        title_c = "#f8fafc"
        body_c = "#94a3b8"
        eyebrow_c = "#34d399" if featured else "#64748b"
        pill_bg = "#064e3b" if featured else "#16202a"
        pill_stroke = "#10b981" if featured else "#2d3a47"
        pill_txt = "#a7f3d0" if featured else "#cbd5e1"
        stack_c = "#64748b"
        cta_c = "#34d399"
        divider = "#1e2730"
    else:
        bg = "#f8fafb"
        bg2 = "#effaf5" if featured else "#ffffff"
        border = "#10b981" if featured else "#d0d7de"
        border_op = "0.55" if featured else "1"
        title_c = "#0f172a"
        body_c = "#475569"
        eyebrow_c = "#059669" if featured else "#64748b"
        pill_bg = "#d1fae5" if featured else "#f1f5f9"
        pill_stroke = "#10b981" if featured else "#cbd5e1"
        pill_txt = "#065f46" if featured else "#334155"
        stack_c = "#64748b"
        cta_c = "#059669"
        divider = "#e2e8f0"

    pill_w = max(96, int(len(metric) * 7.3 + 28))
    pill_x = 440 - 22 - pill_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="186" viewBox="0 0 440 186" role="img" aria-label="{html.escape(title)}">
  <defs>
    <linearGradient id="card-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="438.5" height="184.5" rx="12" fill="url(#card-bg)" stroke="{border}" stroke-opacity="{border_op}" stroke-width="1.2"/>
  {f'<rect x="22" y="1" width="76" height="2.5" rx="1.2" fill="#10b981"/>' if featured else ''}

  <!-- Topo: categoria + metrica -->
  <text x="22" y="34" fill="{eyebrow_c}" font-size="10.5" font-weight="700" letter-spacing="0.8" font-family="{MONO}">{html.escape(eyebrow)}</text>
  <rect x="{pill_x}" y="18" width="{pill_w}" height="22" rx="11" fill="{pill_bg}" stroke="{pill_stroke}" stroke-opacity="0.55" stroke-width="1"/>
  <text x="{pill_x + pill_w / 2:.1f}" y="33" text-anchor="middle" fill="{pill_txt}" font-size="10.5" font-weight="700" font-family="{MONO}">{html.escape(metric)}</text>

  <!-- Titulo + descricao -->
  <text x="22" y="70" fill="{title_c}" font-size="20" font-weight="700" letter-spacing="-0.3" font-family="{SANS}">{html.escape(title)}</text>
  <text x="22" y="98" fill="{body_c}" font-size="12.5" font-family="{SANS}">{html.escape(line1)}</text>
  <text x="22" y="117" fill="{body_c}" font-size="12.5" font-family="{SANS}">{html.escape(line2)}</text>

  <!-- Rodape -->
  <line x1="22" y1="142" x2="418" y2="142" stroke="{divider}" stroke-width="1"/>
  <text x="22" y="165" fill="{stack_c}" font-size="11" font-family="{MONO}">{html.escape(stack)}</text>
  <text x="418" y="165" text-anchor="end" fill="{cta_c}" font-size="11.5" font-weight="600" font-family="{MONO}">Abrir repo →</text>
</svg>
'''


def build_stack_svg(mode: str) -> str:
    if mode == "dark":
        bg = "#0f141a"
        border = "#242e38"
        heading = "#34d399"
        text = "#e2e8f0"
        muted = "#8b949e"
        sep = "#1e2730"
    else:
        bg = "#f8fafb"
        border = "#d0d7de"
        heading = "#059669"
        text = "#0f172a"
        muted = "#475569"
        sep = "#e2e8f0"

    cols = [
        ("BACKEND & APIS", "Python · FastAPI · Django", "Node.js · TypeScript"),
        ("FRONTEND", "React · Next.js · Vue", "Tailwind · Canvas 3D"),
        ("DADOS & INFRA", "PostgreSQL · Redis · Supabase", "Docker · GCP · Linux · Actions"),
        ("IA & AUTOMAÇÃO", "Gemini · Claude Code · WhatsApp", "n8n · Playwright · Salesforce"),
    ]

    blocks = []
    col_w = 218
    for idx, (head, row1, row2) in enumerate(cols):
        x = 24 + idx * col_w
        if idx > 0:
            blocks.append(f'<line x1="{x - 10}" y1="22" x2="{x - 10}" y2="92" stroke="{sep}" stroke-width="1"/>')
        blocks.append(
            f'<text x="{x}" y="35" fill="{heading}" font-size="10.5" font-weight="700" letter-spacing="0.8" font-family="{MONO}">{html.escape(head)}</text>'
            f'<text x="{x}" y="60" fill="{text}" font-size="12" font-weight="600" font-family="{SANS}">{html.escape(row1)}</text>'
            f'<text x="{x}" y="80" fill="{muted}" font-size="11.5" font-family="{SANS}">{html.escape(row2)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="110" viewBox="0 0 900 110" role="img" aria-label="Stack e ferramentas de Isac Freitas">
  <rect x="0.75" y="0.75" width="898.5" height="108.5" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
  {"".join(blocks)}
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--banner-only", action="store_true", help="Atualiza apenas os banners de Brasilia.")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now(BRT)
    temp, weather_label, weather_kind = fetch_brasilia_weather()

    for mode in ("dark", "light"):
        (ASSETS_DIR / f"banner-{mode}.svg").write_text(
            build_banner_svg(now, temp, weather_label, weather_kind, mode),
            encoding="utf-8",
        )

    if args.banner_only:
        print(f"Banners atualizados ({now.strftime('%H:%M')} BRT, {temp}C, {weather_label}).")
        return

    projects = [
        dict(
            slug="simulai",
            eyebrow="OPEN SOURCE · IA",
            metric="98% vs 29%",
            title="simulAI",
            line1="Gera questões e simulados de concurso por banca e nível.",
            line2="98% aproveitáveis com o método contra 29% sem ele.",
            stack="Python · LLMs · Avaliação",
            featured=True,
        ),
        dict(
            slug="questoes",
            eyebrow="PRODUTO · CONCURSOS",
            metric="118k+ · CBMDF",
            title="Banco de Questões",
            line1="Mais de 118 mil questões com geração de simulados em PDF.",
            line2="Usado na preparação até a aprovação no concurso do CBMDF.",
            stack="Python · PDF · Dados",
            featured=True,
        ),
        dict(
            slug="toolkit",
            eyebrow="DEV TOOLS · AGENTES",
            metric="WORKFLOW DIÁRIO",
            title="dev-toolkit",
            line1="Skills para agentes, scripts para múltiplas contas",
            line2="e transcrição de áudio local para levar a qualquer PC.",
            stack="JavaScript · Agentes · CLI",
            featured=False,
        ),
        dict(
            slug="carreiro",
            eyebrow="WEB · 3D INTERATIVO",
            metric="CANVAS 3D · 5 FILIAIS",
            title="Carreiro Auto Peças",
            line1="Landing page e link-in-bio comercial com WhatsApp das",
            line2="5 filiais e visualização de motor 3D interativo em Canvas.",
            stack="Web · Canvas 3D · UX",
            featured=False,
        ),
    ]

    for proj in projects:
        slug = proj.pop("slug")
        for mode in ("dark", "light"):
            (ASSETS_DIR / f"card-{slug}-{mode}.svg").write_text(
                build_project_card_svg(**proj, mode=mode),
                encoding="utf-8",
            )

    for mode in ("dark", "light"):
        (ASSETS_DIR / f"stack-{mode}.svg").write_text(
            build_stack_svg(mode),
            encoding="utf-8",
        )

    print(f"Todos os SVGs gerados com sucesso em {ASSETS_DIR} ({now.strftime('%H:%M')} BRT, {temp}C, {weather_label}).")


if __name__ == "__main__":
    main()
