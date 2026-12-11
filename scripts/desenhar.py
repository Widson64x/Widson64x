"""Desenha os SVGs fixos do perfil (hero, secoes, cards, stack e contato).

Rodar de novo sempre que mudar o conteudo:  python scripts/desenhar.py
Os numeros do GitHub sao gerados a parte, todo dia, por scripts/estatisticas.py.
"""

from pathlib import Path

from tema import (
    AMBAR, APAGADO, BORDA, CEU, FUNDO, MONO, PAINEL, PAINEL_2, ROSA, SUAVE, TEAL, TEXTO, VIOLETA,
    chip, defs_base, documento, esc, linha_de_chips, moldura, quebrar,
)

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"

CSS_FLUXO = """
  .fluxo { stroke-dasharray: 5 9; animation: fluir 1.4s linear infinite; }
  @keyframes fluir { to { stroke-dashoffset: -28; } }
  .pulso { animation: pulso 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes pulso { 0%,100% { opacity: .35; } 50% { opacity: 1; } }
  .cursor { animation: piscar 1s steps(1) infinite; }
  @keyframes piscar { 50% { opacity: 0; } }
"""


def salvar(caminho: str, conteudo: str) -> None:
    destino = ASSETS / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")
    print("ok", destino.relative_to(RAIZ))


# --------------------------------------------------------------------------- hero

def hero() -> str:
    L, A = 1200, 440
    defs = defs_base("h") + f"""
  <radialGradient id="h-brilho" cx="0.82" cy="0.1" r="0.7">
    <stop offset="0" stop-color="{CEU}" stop-opacity="0.16"/>
    <stop offset="1" stop-color="{CEU}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="h-brilho2" cx="0.05" cy="1" r="0.6">
    <stop offset="0" stop-color="{VIOLETA}" stop-opacity="0.12"/>
    <stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/>
  </radialGradient>"""

    chips, _ = linha_de_chips(64, 330, ["Python", "Flask", "FastAPI", "PostgreSQL", "Docker"], TEAL, 16, 10, 34)

    # Terminal com digitacao
    tx, ty, tl, ta = 628, 52, 516, 336
    linhas = [
        ("cmd", "whoami"),
        ("out", "widson · backend, dados e automação", SUAVE),
        ("cmd", "luftbase projeto criar Luft-Sentinela"),
        ("out", "✓ projeto no padrão da plataforma", TEAL),
        ("cmd", "luftbase sistema criar"),
        ("out", "✓ schema, role e segredo no Vault", TEAL),
        ("out", "✓ pronto: python App.py", TEAL),
    ]
    clips, textos, tempo = [], [], 0.6
    y = ty + 74
    for i, item in enumerate(linhas):
        tipo, conteudo = item[0], item[1]
        if tipo == "cmd":
            dur = max(0.5, len(conteudo) * 0.045)
            texto = f'<tspan fill="{TEAL}">$</tspan> <tspan fill="{TEXTO}">{esc(conteudo)}</tspan>'
            largura_final = 470
        else:
            dur = 0.05
            texto = f'<tspan fill="{item[2]}">{esc(conteudo)}</tspan>'
            largura_final = 470
        clips.append((i, y, tempo, dur, largura_final))
        textos.append(f'<text x="{tx + 26}" y="{y}" font-family="{MONO}" font-size="16" clip-path="url(#h-l{i})">{texto}</text>')
        tempo += dur + (0.35 if tipo == "cmd" else 0.12)
        y += 32
    cursor = (
        f'<g class="surgir" style="animation-delay:{tempo:.2f}s">'
        f'<text x="{tx + 26}" y="{y}" font-family="{MONO}" font-size="16" fill="{TEAL}">$</text>'
        f'<rect class="cursor" x="{tx + 44}" y="{y - 15}" width="10" height="19" fill="{TEAL}"/></g>'
    )
    # O texto existe por padrao (largura cheia): quem nao anima ve o terminal pronto;
    # quem anima comeca do zero e digita linha a linha.
    total = tempo
    def clip(i, y, inicio, dur, larg):
        k1, k2 = inicio / total, min(1.0, (inicio + dur) / total)
        return (
            f'<clipPath id="h-l{i}"><rect x="{tx + 22}" y="{y - 20}" width="{larg}" height="28">'
            f'<animate attributeName="width" values="0;0;{larg};{larg}" keyTimes="0;{k1:.4f};{k2:.4f};1" '
            f'dur="{total:.2f}s" begin="0s" fill="freeze"/></rect></clipPath>'
        )
    defs += "\n  " + "\n  ".join(clip(*c) for c in clips)

    terminal = f"""
  <g>
    <rect x="{tx}" y="{ty}" width="{tl}" height="{ta}" rx="14" fill="{FUNDO}" fill-opacity="0.88" stroke="{BORDA}" stroke-width="1.5"/>
    <path d="M{tx} {ty + 14} a14 14 0 0 1 14 -14 h{tl - 28} a14 14 0 0 1 14 14 v26 h-{tl} z" fill="{PAINEL_2}"/>
    <line x1="{tx}" y1="{ty + 40}" x2="{tx + tl}" y2="{ty + 40}" stroke="{BORDA}"/>
    <circle cx="{tx + 22}" cy="{ty + 20}" r="6" fill="#FF5F57"/>
    <circle cx="{tx + 42}" cy="{ty + 20}" r="6" fill="#FEBC2E"/>
    <circle cx="{tx + 62}" cy="{ty + 20}" r="6" fill="#28C840"/>
    <text x="{tx + tl / 2}" y="{ty + 25}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{SUAVE}">~/projetos/luft — bash</text>
    {''.join(textos)}
    {cursor}
  </g>"""

    corpo = f"""
  {moldura(L, A, "h", grade=True)}
  <rect x="1" y="1" width="{L - 2}" height="{A - 2}" rx="18" fill="url(#h-brilho)"/>
  <rect x="1" y="1" width="{L - 2}" height="{A - 2}" rx="18" fill="url(#h-brilho2)"/>
  <rect x="1" y="1" width="{L - 2}" height="4" rx="2" fill="url(#h-acento)" opacity="0.9"/>

  <g class="surgir">
    <circle class="pulso" cx="72" cy="86" r="6" fill="{TEAL}"/>
    <text x="88" y="92" font-family="{MONO}" font-size="16" fill="{SUAVE}">widson64x / README.md</text>
  </g>
  <g class="surgir" style="animation-delay:.15s">
    <text x="62" y="170" font-size="58" font-weight="700" fill="{TEXTO}" letter-spacing="-1">Widson Rodrigues</text>
  </g>
  <g class="surgir" style="animation-delay:.3s">
    <text x="64" y="216" font-size="25" font-weight="600" fill="url(#h-acento)">Desenvolvedor backend · Luft Logistics</text>
  </g>
  <g class="surgir" style="animation-delay:.45s">
    <text x="64" y="264" font-size="20" fill="{SUAVE}">Construo a plataforma e os sistemas internos</text>
    <text x="64" y="292" font-size="20" fill="{SUAVE}">que a operação logística usa todos os dias.</text>
  </g>
  <g class="surgir" style="animation-delay:.6s">{chips}</g>
  <g class="surgir" style="animation-delay:.75s">
    <text x="64" y="404" font-family="{MONO}" font-size="15" fill="{APAGADO}">Brasil  ·  Ciência da Computação @ UNIP</text>
  </g>
  {terminal}"""
    return documento(L, A, corpo, "Widson Rodrigues — Desenvolvedor backend", CSS_FLUXO, defs)


# --------------------------------------------------------------------------- secoes

def secao(numero: str, titulo: str, subtitulo: str, cor: str = TEAL) -> str:
    L, A = 1200, 104
    corpo = f"""
  {moldura(L, A, "s")}
  <rect x="1" y="{A - 5}" width="{L - 2}" height="4" rx="2" fill="url(#s-acento)" opacity="0.55"/>
  <rect x="32" y="28" width="62" height="44" rx="12" fill="{cor}" fill-opacity="0.12" stroke="{cor}" stroke-opacity="0.5"/>
  <text x="63" y="57" text-anchor="middle" font-family="{MONO}" font-size="19" font-weight="700" fill="{cor}">{esc(numero)}</text>
  <text x="118" y="50" font-size="30" font-weight="700" fill="{TEXTO}">{esc(titulo)}</text>
  <text x="119" y="78" font-size="17" fill="{SUAVE}">{esc(subtitulo)}</text>"""
    return documento(L, A, corpo, titulo, "", defs_base("s"))


# --------------------------------------------------------------------------- plataforma

def plataforma() -> str:
    L, A = 1200, 580
    defs = defs_base("p") + f"""
  <radialGradient id="p-brilho" cx="0.75" cy="0.5" r="0.6">
    <stop offset="0" stop-color="{VIOLETA}" stop-opacity="0.13"/>
    <stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/>
  </radialGradient>"""

    tag, _ = chip(56, 48, "PLATAFORMA INTERNA", VIOLETA, 14, 30)
    descricao = quebrar(
        "Framework em Python que entrega, numa única inicialização, tudo o que um "
        "sistema da Luft precisa antes da primeira regra de negócio.", 44)
    desc_svg = "".join(
        f'<text x="58" y="{176 + i * 29}" font-size="19" fill="{SUAVE}">{esc(l)}</text>' for i, l in enumerate(descricao)
    )
    recursos = [
        "Login LDAP e sessão única (SSO) entre sistemas",
        "Permissões (RBAC), auditoria e notificações",
        "Segredos no HashiCorp Vault, nada no código",
        "Painel de Controle, temas e e-mail prontos",
        "CLI que cria projeto, schema, role e segredo",
        "Mais de 1.000 testes automatizados",
    ]
    y0 = 176 + len(descricao) * 29 + 34
    rec_svg = ""
    for i, r in enumerate(recursos):
        y = y0 + i * 40
        rec_svg += (
            f'<g class="surgir" style="animation-delay:{0.1 * i:.1f}s">'
            f'<circle cx="68" cy="{y - 6}" r="11" fill="{TEAL}" fill-opacity="0.14" stroke="{TEAL}" stroke-opacity="0.6"/>'
            f'<path d="M63 {y - 6} l3.5 3.5 l6.5 -7" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<text x="90" y="{y}" font-size="18" fill="{TEXTO}">{esc(r)}</text></g>'
        )

    # Diagrama em camadas (direita)
    dx, dl = 610, 556
    apps = [
        ["Workspace", "ConnectAir", "Integrador", "Control"],
        ["Docs + LIA", "Sentinela", "API IA"],
    ]
    cores_app = [CEU, TEAL, AMBAR, ROSA, VIOLETA, TEAL, CEU]
    pill_l, gap = (dl - 3 * 12) / 4, 12
    diagrama = f'<text x="{dx}" y="62" font-family="{MONO}" font-size="14" fill="{APAGADO}">sistemas</text>'
    k = 0
    centros = []
    for linha, nomes in enumerate(apps):
        total = len(nomes) * pill_l + (len(nomes) - 1) * gap
        x = dx + (dl - total) / 2
        y = 76 + linha * 54
        for nome in nomes:
            cor = cores_app[k]
            diagrama += (
                f'<g class="surgir" style="animation-delay:{0.08 * k:.2f}s">'
                f'<rect x="{x:.1f}" y="{y}" width="{pill_l:.1f}" height="40" rx="10" fill="{PAINEL}" stroke="{cor}" stroke-opacity="0.55"/>'
                f'<circle cx="{x + 18:.1f}" cy="{y + 20}" r="4" fill="{cor}"/>'
                f'<text x="{x + pill_l / 2 + 7:.1f}" y="{y + 26}" text-anchor="middle" font-size="16" font-weight="600" fill="{TEXTO}">{esc(nome)}</text></g>'
            )
            centros.append(x + pill_l / 2)
            x += pill_l + gap
            k += 1

    by, ba = 222, 138  # barra LuftBase
    for cx in (dx + 70, dx + 210, dx + dl - 210, dx + dl - 70):
        diagrama += f'<line class="fluxo" x1="{cx:.0f}" y1="170" x2="{cx:.0f}" y2="{by}" stroke="{VIOLETA}" stroke-width="2" stroke-linecap="round"/>'
    modulos = [["LDAP + SSO", "RBAC", "auditoria", "notificações"], ["temas", "painel TI", "e-mail", "CLI", "API"]]
    mod_svg = ""
    for i, linha in enumerate(modulos):
        largura = sum(len(t) * 13 * 0.62 + 26 for t in linha) + 8 * (len(linha) - 1)
        svg, _ = linha_de_chips(dx + (dl - largura) / 2, by + 56 + i * 38, linha, VIOLETA, 13, 8, 28)
        mod_svg += svg
    diagrama += f"""
    <rect x="{dx}" y="{by}" width="{dl}" height="{ba}" rx="16" fill="{VIOLETA}" fill-opacity="0.07" stroke="url(#p-acento)" stroke-width="2"/>
    <text x="{dx + dl / 2}" y="{by + 38}" text-anchor="middle" font-family="{MONO}" font-size="24" font-weight="700" fill="{TEXTO}">luftbase</text>
    {mod_svg}"""

    iy = by + ba + 52
    for cx in (dx + 92, dx + dl / 2, dx + dl - 92):
        diagrama += f'<line class="fluxo" x1="{cx:.0f}" y1="{iy}" x2="{cx:.0f}" y2="{by + ba}" stroke="{CEU}" stroke-width="2" stroke-linecap="round"/>'
    infra = [["PostgreSQL", "SQL Server", "Oracle"], ["Redis", "Vault", "LDAP"]]
    il = (dl - 2 * 12) / 3
    for i, linha in enumerate(infra):
        for j, nome in enumerate(linha):
            x = dx + j * (il + 12)
            y = iy + i * 48
            diagrama += (
                f'<rect x="{x:.1f}" y="{y}" width="{il:.1f}" height="38" rx="10" fill="{FUNDO}" stroke="{BORDA}"/>'
                f'<text x="{x + il / 2:.1f}" y="{y + 25}" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{SUAVE}">{esc(nome)}</text>'
            )
    diagrama += f'<text x="{dx + 186}" y="{iy - 18}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{APAGADO}">dados e segredos</text>'
    diagrama += (
        f'<text x="{dx + dl / 2}" y="{A - 28}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{APAGADO}">'
        f"deploy: Docker · nginx · Waitress · Linux/systemd · GitHub Actions</text>"
    )

    corpo = f"""
  {moldura(L, A, "p", grade=True)}
  <rect x="1" y="1" width="{L - 2}" height="{A - 2}" rx="18" fill="url(#p-brilho)"/>
  {tag}
  <text x="54" y="132" font-size="50" font-weight="700" fill="{TEXTO}" letter-spacing="-1">LuftBase</text>
  {desc_svg}
  {rec_svg}
  {diagrama}"""
    return documento(L, A, corpo, "LuftBase — plataforma interna", CSS_FLUXO, defs)


# --------------------------------------------------------------------------- cards

def card(sigla: str, titulo: str, tag: str, descricao: str, stack: list[str], cor: str,
         rodape: str, largura: int = 600, altura: int = 316, compacto: bool = False) -> str:
    L, A = largura, altura
    gid = "c"
    defs = defs_base(gid) + f"""
  <linearGradient id="c-tile" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{cor}"/>
    <stop offset="1" stop-color="{cor}" stop-opacity="0.55"/>
  </linearGradient>
  <radialGradient id="c-brilho" cx="0" cy="0" r="0.9">
    <stop offset="0" stop-color="{cor}" stop-opacity="0.13"/>
    <stop offset="1" stop-color="{cor}" stop-opacity="0"/>
  </radialGradient>"""
    t = 58 if compacto else 64
    tam_titulo = 25 if compacto else 28
    tam_desc = 17 if compacto else 18
    limite = 36 if compacto else 52
    passo = 26 if compacto else 28
    linhas = quebrar(descricao, limite)
    y_desc = 32 + t + 46
    desc = "".join(
        f'<text x="32" y="{y_desc + i * passo}" font-size="{tam_desc}" fill="#C3CDD9">{esc(l)}</text>' for i, l in enumerate(linhas)
    )
    y_chips = A - 74 if compacto else A - 60
    chips, _ = linha_de_chips(32, y_chips, stack, cor, 13 if compacto else 14, 8, 30)
    if compacto:
        rodape_svg = f'<text x="32" y="{A - 22}" font-family="{MONO}" font-size="12.5" fill="{APAGADO}">{esc(rodape)}</text>'
    else:
        rodape_svg = f'<text x="{L - 30}" y="44" text-anchor="end" font-family="{MONO}" font-size="12.5" fill="{APAGADO}">{esc(rodape)}</text>'
    corpo = f"""
  {moldura(L, A, gid)}
  <rect x="1" y="1" width="{L - 2}" height="{A - 2}" rx="18" fill="url(#c-brilho)"/>
  <rect x="32" y="32" width="{t}" height="{t}" rx="16" fill="url(#c-tile)"/>
  <text x="{32 + t / 2}" y="{32 + t / 2 + 9}" text-anchor="middle" font-family="{MONO}" font-size="{24 if compacto else 26}" font-weight="800" fill="{FUNDO}">{esc(sigla)}</text>
  <text x="{32 + t + 20}" y="{32 + t / 2 - 2}" font-size="{tam_titulo}" font-weight="700" fill="{TEXTO}">{esc(titulo)}</text>
  <text x="{32 + t + 21}" y="{32 + t / 2 + 24}" font-family="{MONO}" font-size="13" letter-spacing="1.5" fill="{cor}">{esc(tag)}</text>
  {rodape_svg}
  {desc}
  {chips}"""
    return documento(L, A, corpo, f"{titulo} — {tag.lower()}", "", defs)


SISTEMAS = [
    ("connectair", "CA", "ConnectAir", "LOGÍSTICA AÉREA",
     "Planeja o transporte aéreo de cargas: lê os CTCs sem AWB, sugere rotas cruzando malha, "
     "tarifas e serviço contratado, e aprende com as escolhas dos planejadores.",
     ["Flask", "SQLAlchemy", "PostgreSQL", "SQL Server"], CEU),
    ("integrador", "IN", "Integrador", "INTEGRAÇÕES",
     "Ponte entre WMS, TMS/ERP e clientes: reintegração por SFTP, envio de XMLs e o FASTLINE, "
     "que sugere ondas de separação por afinidade de SKU.",
     ["Flask", "Oracle", "SQL Server", "SFTP"], AMBAR),
    ("sentinela", "SE", "Sentinela", "OBSERVABILIDADE",
     "Monitora servidores Windows e Linux: sessões RDP/SSH, CPU, memória, discos, serviços e "
     "containers, com agente próprio e ações por lista fechada.",
     ["Flask", "Agente Python", "systemd", "Docker"], TEAL),
    ("api-ia", "IA", "API IA", "IA APLICADA",
     "Extrai dados de DANFE com IA de vários provedores, com JWT, API Keys, limite por minuto e "
     "um conector que executa o Claude Code no servidor.",
     ["API REST", "LLMs", "JWT", "PostgreSQL"], VIOLETA),
    ("control", "CT", "Control", "CONTROLADORIA",
     "DRE, budget, razão contábil e rateios por centro de custo, lendo o ERP e guardando as "
     "regras num schema próprio.",
     ["Flask", "PostgreSQL", "SQL Server", "Pandas"], ROSA),
    ("docs", "DC", "Docs + LIA", "CONHECIMENTO",
     "Documentação viva dos sistemas: Markdown com editor, aprovação e histórico, roteiros, "
     "avaliações e a LIA, assistente de IA que responde sobre tudo isso.",
     ["Flask", "Markdown", "PostgreSQL", "LLM"], CEU),
]

PESSOAIS = [
    ("lifepaz", "LP", "Life Paz", "EXTENSÃO UNIP",
     "App de comunidade feito no projeto de extensão da faculdade: salas por código, Android e "
     "Windows, API com testes.",
     ["Flutter", "FastAPI", "Postgres"], TEAL, "projeto acadêmico"),
    ("nexus", "NX", "Nexus", "SELF-HOSTED",
     "Um sistema operacional pessoal: arquivos, finanças, notas e nuvem de fotos num só lugar, "
     "hospedado em casa.",
     ["Python", "Flask", "Docker"], VIOLETA, "repositório público"),
    ("lastdawn", "LD", "LastDawn", "GAME DEV",
     "Jogo em Unity com URP, cutscenes e animações. Meu laboratório de C# fora do mundo "
     "corporativo.",
     ["Unity", "C#", "URP"], AMBAR, "repositório público"),
]


# --------------------------------------------------------------------------- stack

def stack() -> str:
    L = 1200
    grupos = [
        ("backend", TEAL, ["Python", "Flask", "FastAPI", "SQLAlchemy", "Waitress", "pytest"]),
        ("dados", CEU, ["PostgreSQL", "SQL Server", "Oracle", "Redis", "Pandas", "DuckDB", "Airflow"]),
        ("infra", VIOLETA, ["Docker", "nginx", "Linux · systemd", "HashiCorp Vault", "GitHub Actions"]),
        ("ia", ROSA, ["Claude Code", "MCP", "Gemini", "Groq", "extração com LLM"]),
        ("também", AMBAR, ["C# · .NET", "WinForms", "ASP.NET MVC", "Flutter", "Unity"]),
    ]
    A = 48 + len(grupos) * 62
    corpo = f"  {moldura(L, A, 'k', grade=True)}\n"
    for i, (rotulo, cor, itens) in enumerate(grupos):
        y = 36 + i * 62
        chips, _ = linha_de_chips(230, y, itens, cor, 15, 10, 36)
        corpo += (
            f'  <g class="surgir" style="animation-delay:{0.1 * i:.1f}s">'
            f'<rect x="40" y="{y + 9}" width="4" height="18" rx="2" fill="{cor}"/>'
            f'<text x="58" y="{y + 24}" font-family="{MONO}" font-size="17" font-weight="700" fill="{TEXTO}">{esc(rotulo)}</text>'
            f"{chips}</g>\n"
        )
        if i < len(grupos) - 1:
            corpo += f'  <line x1="40" y1="{y + 52}" x2="{L - 40}" y2="{y + 52}" stroke="{BORDA}" stroke-dasharray="2 6"/>\n'
    return documento(L, A, corpo, "Stack", CSS_FLUXO, defs_base("k"))


# --------------------------------------------------------------------------- contato

def botao(rotulo: str, detalhe: str, icone: str, cor: str) -> str:
    L, A = 380, 84
    corpo = f"""
  {moldura(L, A, "b")}
  <rect x="18" y="18" width="48" height="48" rx="12" fill="{cor}" fill-opacity="0.14" stroke="{cor}" stroke-opacity="0.6"/>
  {icone}
  <text x="84" y="40" font-size="19" font-weight="700" fill="{TEXTO}">{esc(rotulo)}</text>
  <text x="84" y="63" font-family="{MONO}" font-size="13.5" fill="{SUAVE}">{esc(detalhe)}</text>
  <path d="M{L - 40} 36 l8 6 l-8 6" fill="none" stroke="{cor}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>"""
    return documento(L, A, corpo, rotulo, "", defs_base("b"))


ICONE_EMAIL = (
    f'<rect x="29" y="31" width="26" height="20" rx="3" fill="none" stroke="{TEAL}" stroke-width="2.2"/>'
    f'<path d="M30 33 l12 9 l12 -9" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-linejoin="round"/>'
)
ICONE_LINKEDIN = (
    f'<text x="42" y="50" text-anchor="middle" font-family="Arial, sans-serif" font-size="22" font-weight="800" fill="{CEU}">in</text>'
)
ICONE_GITHUB = (
    f'<circle cx="42" cy="42" r="12" fill="none" stroke="{VIOLETA}" stroke-width="2.2"/>'
    f'<path d="M37 47 c-1 -2 0 -5 0 -5 M47 47 c1 -2 0 -5 0 -5 M38 39 l2 -4 l2 2 l2 -2 l2 4" fill="none" stroke="{VIOLETA}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
)


def main() -> None:
    salvar("hero.svg", hero())
    secoes = [
        ("sobre", "01", "Sobre mim", "o que faço hoje e como gosto de trabalhar", TEAL),
        ("plataforma", "02", "A plataforma", "a base que todos os sistemas compartilham", VIOLETA),
        ("sistemas", "03", "Sistemas que construí", "em produção na Luft · repositórios privados", CEU),
        ("pessoais", "04", "Projetos pessoais", "faculdade, casa e games", AMBAR),
        ("stack", "05", "Stack", "o que uso no dia a dia", ROSA),
        ("numeros", "06", "No GitHub", "atualizado todo dia por GitHub Actions", TEAL),
        ("contato", "07", "Contato", "bora conversar", CEU),
    ]
    for nome, numero, titulo, sub, cor in secoes:
        salvar(f"secoes/{nome}.svg", secao(numero, titulo, sub, cor))
    salvar("plataforma.svg", plataforma())
    for nome, sigla, titulo, tag, desc, st, cor in SISTEMAS:
        salvar(f"cards/{nome}.svg", card(sigla, titulo, tag, desc, st, cor, "privado · luft"))
    for nome, sigla, titulo, tag, desc, st, cor, rodape in PESSOAIS:
        salvar(f"cards/{nome}.svg", card(sigla, titulo, tag, desc, st, cor, rodape, 400, 330, compacto=True))
    salvar("stack.svg", stack())
    salvar("contato/email.svg", botao("E-mail", "widsonrodrigues3@gmail.com", ICONE_EMAIL, TEAL))
    salvar("contato/linkedin.svg", botao("LinkedIn", "in/widsonaraujo", ICONE_LINKEDIN, CEU))
    salvar("contato/github.svg", botao("GitHub", "@Widson64x", ICONE_GITHUB, VIOLETA))


if __name__ == "__main__":
    main()
