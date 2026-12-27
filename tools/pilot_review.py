"""Render the Spanish pilot as an offline trilingual review with local feedback export."""
from collections import Counter
from html import escape
import json

import es419

DOC = es419.ROOT / "docs/es-419/piloto"
NAMES = dict(zip("カノンノ パニール イリア リッド チャット キール ルビア カイウス マオ すず フィリア ユージーン".split(),
                 "Kanonno Panille Illia Reid Chat Keele Rubia Caius Mao Suzu Philia Eugene".split()))
SECTIONS = {"Historia": 40, "Charla": 20, "Menús": 20, "Combate": 15, "Misiones": 15, "Guía": 10}
SCENES = {"ev0000": "Un rato al sol", "ev0001": "Caída del cielo", "ev0003": "Un gremio de niños",
          "ev0008": "Rubia y Caius", "ev0011": "Un cañonazo", "ev0101": "El rescate",
          "cv25_03": "El sushi de Suzu"}


def section(key):
    for prefix, category in zip(("ev", "cv", "boot.42a", "boot.422", ("quest.", "qsummary."), "guide."), SECTIONS):
        if key.startswith(prefix):
            return category
    raise ValueError(key)


def main():
    data = es419.catalog()
    values = es419.validate(data)
    ids = [key for name in ("pilot", "probe")
           for key in json.loads((es419.HOME / f"text/{name}.json").read_text(encoding="utf8"))]
    assert len(set(ids)) == 120 and Counter(map(section, ids)) == SECTIONS
    rows = []
    previous = None
    for i, key in enumerate(sorted(ids, key=lambda k: (list(SECTIONS).index(section(k)), k)), 1):
        e, group, row = data[key]
        part = section(key)
        title = SCENES.get(key.partition(".")[0], part)
        if title != previous:
            rows.append(f'<h2>{title}</h2>')
            previous = title
        who = NAMES.get(e.get("speaker"), "")
        detail = {"ev0001.002": "Variante masculina", "ev0001.003": "Variante femenina",
                  "ev0008.005": "Variante de la escena", "ev0008.006": "Variante de la escena",
                  "boot.42ac34": "Tablilla de los espíritus", "boot.422a08": "El juego sustituye %s por el nombre del arte."}.get(key, "")
        rows.append(f'''<article data-part="{part}" id="{key}">
<header>{i:03} &nbsp; {part} &nbsp; · &nbsp; {key} <b>{who}</b> {detail}</header>
<div class="trio"><p lang="ja">{escape(e["jp"])}</p><p lang="en">{escape(e["en"])}</p>
<p lang="es">{escape(values[key])}</p></div>
<input placeholder="Comentario o alternativa..." aria-label="Comentario para {key}"></article>''')
    options = "".join(f'<option value="{k}">{k} · {n}</option>' for k, n in SECTIONS.items())
    page = (DOC / "plantilla.html").read_text(encoding="utf8")
    page = page.replace("<!--options-->", options).replace("<!--entries-->", "\n".join(rows))
    (DOC / "revision.html").write_text(page, encoding="utf8")


if __name__ == "__main__":
    main()
