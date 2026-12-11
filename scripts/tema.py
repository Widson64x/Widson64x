"""Tema visual do perfil: cores, fontes e utilitarios de SVG compartilhados."""

from html import escape

# Paleta
FUNDO = "#0B1018"
PAINEL = "#0F1620"
PAINEL_2 = "#131C28"
BORDA = "#1F2B3A"
TEXTO = "#E6EDF3"
SUAVE = "#8B98A9"
APAGADO = "#566273"
TEAL = "#2DD4BF"
CEU = "#38BDF8"
VIOLETA = "#A78BFA"
AMBAR = "#FBBF24"
ROSA = "#F472B6"

SANS = "'Segoe UI', 'Inter', 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace"


def esc(texto: str) -> str:
    return escape(str(texto), quote=True)


def quebrar(texto: str, limite: int) -> list[str]:
    """Quebra o texto em linhas de no maximo `limite` caracteres."""
    linhas, atual = [], ""
    for palavra in texto.split():
        if atual and len(atual) + 1 + len(palavra) > limite:
            linhas.append(atual)
            atual = palavra
        else:
            atual = f"{atual} {palavra}".strip()
    if atual:
        linhas.append(atual)
    return linhas


def largura_texto(texto: str, tamanho: float, mono: bool = False) -> float:
    """Estimativa conservadora da largura do texto (as fontes variam por sistema)."""
    return len(texto) * tamanho * (0.62 if mono else 0.56)


def defs_base(id_: str = "g") -> str:
    """Gradientes e padroes usados em quase todo SVG."""
    return f"""
  <linearGradient id="{id_}-acento" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{TEAL}"/>
    <stop offset="0.55" stop-color="{CEU}"/>
    <stop offset="1" stop-color="{VIOLETA}"/>
  </linearGradient>
  <linearGradient id="{id_}-painel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{PAINEL_2}"/>
    <stop offset="1" stop-color="{FUNDO}"/>
  </linearGradient>
  <pattern id="{id_}-grade" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{BORDA}" stroke-width="1" opacity="0.45"/>
  </pattern>"""


def moldura(largura: int, altura: int, id_: str = "g", grade: bool = False, brilho: str | None = None) -> str:
    """Fundo arredondado com borda, grade opcional e brilho radial opcional."""
    partes = [
        f'<rect x="1" y="1" width="{largura - 2}" height="{altura - 2}" rx="18" fill="url(#{id_}-painel)" stroke="{BORDA}" stroke-width="1.5"/>'
    ]
    if grade:
        partes.append(
            f'<rect x="1" y="1" width="{largura - 2}" height="{altura - 2}" rx="18" fill="url(#{id_}-grade)" opacity="0.55"/>'
        )
    if brilho:
        partes.append(
            f'<rect x="1" y="1" width="{largura - 2}" height="{altura - 2}" rx="18" fill="url(#{brilho})"/>'
        )
    return "\n  ".join(partes)


def chip(x: float, y: float, texto: str, cor: str = TEAL, tamanho: int = 17, altura: int = 34) -> tuple[str, float]:
    """Etiqueta arredondada; devolve (svg, largura)."""
    largura = largura_texto(texto, tamanho, mono=True) + 26
    svg = (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<rect width="{largura:.1f}" height="{altura}" rx="{altura / 2:.1f}" fill="{cor}" fill-opacity="0.10" stroke="{cor}" stroke-opacity="0.45"/>'
        f'<text x="{largura / 2:.1f}" y="{altura / 2 + tamanho * 0.36:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{tamanho}" fill="{cor}">{esc(texto)}</text>'
        f"</g>"
    )
    return svg, largura


def linha_de_chips(x: float, y: float, textos: list[str], cor: str = TEAL, tamanho: int = 17, espaco: float = 10, altura: int = 34) -> tuple[str, float]:
    partes, cursor = [], x
    for texto in textos:
        svg, largura = chip(cursor, y, texto, cor, tamanho, altura)
        partes.append(svg)
        cursor += largura + espaco
    return "".join(partes), cursor - espaco


def documento(largura: int, altura: int, corpo: str, titulo: str, estilo: str = "", defs: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}" role="img" aria-label="{esc(titulo)}" font-family="{SANS}">
<title>{esc(titulo)}</title>
<defs>{defs}
</defs>
<style>

  {estilo}
</style>
  {corpo}
</svg>
"""
