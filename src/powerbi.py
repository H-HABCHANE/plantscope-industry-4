"""Generate self-contained Power BI project sources from the reviewed CSV inputs."""

import json
from uuid import NAMESPACE_URL, uuid5

from data import ROOT, TEXT, checked

BASE = ROOT / "PowerBI"
REPORT = BASE / "PlantScope.Report"
MODEL = BASE / "PlantScope.SemanticModel"
FAB = "https://developer.microsoft.com/json-schemas/fabric/"
DEF = FAB + "item/report/definition/"
SCHEMAS = {
    "visual": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
    "report": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/2.1.0/schema.json",
    "page": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
    "pages": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
    "version": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
    "pbir": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
    "pbip": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "pbism": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
}

AMT = '#,0 "€"'
PERCENT = "0.0%"
INT = "#,0"
ENERGY = '#,0 "kWh/t"'
VOLUME = '#,0 "t"'
MEASURES = {
    "Production totale": ("SUM(Production[Tonnes])", VOLUME),
    "Énergie consommée": ("SUM(Production[KWh]) / 1000", '#,0 "MWh"'),
    "Intensité énergétique": ("DIVIDE(SUM(Production[KWh]), [Production totale])", ENERGY),
    "Cible énergétique": ("DIVIDE(SUM(Production[CibleKWh]), [Production totale])", ENERGY),
    "Écart à la cible": (
        "DIVIDE(SUM(Production[KWh]) - SUM(Production[CibleKWh]), SUM(Production[CibleKWh]))",
        "+0.0%;-0.0%;0.0%",
    ),
    "Matière utilisée": ("SUM(Production[Matiere])", VOLUME),
    "Matière recyclée": ("SUM(Production[Recyclee])", VOLUME),
    "Part recyclée": ("DIVIDE([Matière recyclée], [Matière utilisée])", PERCENT),
    "Contrôles prévus": ("SUM(Production[Prevus])", INT),
    "Contrôles réalisés": ("SUM(Production[Realises])", INT),
    "Contrôles manquants": ("[Contrôles prévus] - [Contrôles réalisés]", INT),
    "Non-conformités": ("[Contrôles réalisés] - SUM(Production[Conformes])", INT),
    "Couverture": ("DIVIDE([Contrôles réalisés], [Contrôles prévus])", PERCENT),
    "Conformité": ("DIVIDE(SUM(Production[Conformes]), [Contrôles réalisés])", PERCENT),
    "Gains validés": ("SUM(Production[GainsValides])", AMT),
    "Objectif de gains": ("SUM(Production[GainsAttendus])", AMT),
    "Écart de gains": ("[Gains validés] - [Objectif de gains]", AMT),
    "Atteinte de la cible": ("DIVIDE([Gains validés], [Objectif de gains])", PERCENT),
    "Sites actifs": ("DISTINCTCOUNT(Production[Code])", INT),
    "Nombre de lignes": ("SUM(Sites[Lignes])", INT),
    "Capacité annuelle": ("SUM(Sites[Capacite])", '#,0 "t/an"'),
}
PAGES = [
    (
        "Énergie",
        "Intensité énergétique",
        "Cible énergétique",
        "Écart à la cible",
        "Production totale",
    ),
    (
        "Gains Industrie 4.0",
        "Gains validés",
        "Objectif de gains",
        "Atteinte de la cible",
        "Écart de gains",
    ),
    ("Fiches usines", "Production totale", "Sites actifs", "Nombre de lignes", "Capacité annuelle"),
    ("Checklists process", "Conformité", "Couverture", "Non-conformités", "Contrôles manquants"),
    ("Circularité", "Part recyclée", "Matière recyclée", "Matière utilisée", "Production totale"),
]


def uid(key):
    return str(uuid5(NAMESPACE_URL, "plantscope/" + key))


def write(path, content, fmt=None):
    if fmt:
        content = {"$schema": SCHEMAS[fmt], **content}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mcode(name, headers):
    # Power Query text payload stays readable, portable and independent of file paths.
    lines = (ROOT / "data" / (name + ".csv")).read_text(encoding="utf-8").splitlines()
    csv_lines = ",\n        ".join('"' + x.replace('"', '""') + '"' for x in lines)
    types = ", ".join(
        '{"' + h + '", ' + ("type text" if h in TEXT else "Int64.Type") + "}" for h in headers
    )
    return (
        "let\n    Contenu = Text.Combine({\n        " + csv_lines + '\n    }, "#(lf)"),\n'
        '    Source = Csv.Document(Text.ToBinary(Contenu, TextEncoding.Utf8), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
        "    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n"
        "    Types = Table.TransformColumnTypes(Entetes, {" + types + '}, "fr-FR")\nin\n    Types'
    )


def model(tables):
    write(MODEL / "definition.pbism", {"version": "1.0", "settings": {}}, "pbism")
    entities = []
    for name, rows in tables.items():
        fields = list(rows[0])
        columns = []
        for h in fields:
            columns.append(
                dict(
                    name=h,
                    sourceColumn=h,
                    dataType="string" if h in TEXT else "int64",
                    isHidden=name == "Production" or h == "Code",
                    summarizeBy="none",
                    lineageTag=uid(name + "/" + h),
                )
            )
        expr = mcode(name, fields)
        entity = dict(
            name=name,
            lineageTag=uid(name),
            columns=columns,
            partitions=[
                dict(name=name, mode="import", source=dict(type="m", expression=expr.splitlines()))
            ],
        )
        if name == "Production":
            entity["measures"] = [
                dict(name=n, expression=f, formatString=fmt, lineageTag=uid("kpi/" + n))
                for n, (f, fmt) in MEASURES.items()
            ]
        entities.append(entity)
    rels = [
        dict(
            name=uid("rel/" + key),
            fromTable="Production",
            fromColumn=key,
            toTable=t,
            toColumn=key,
            crossFilteringBehavior="oneDirection",
            fromCardinality="many",
            toCardinality="one",
        )
        for key, t in [("Mois", "Calendrier"), ("Code", "Sites")]
    ]
    write(
        MODEL / "model.bim",
        dict(
            name="PlantScope",
            compatibilityLevel=1600,
            model=dict(
                culture="fr-FR",
                sourceQueryCulture="fr-FR",
                defaultPowerBIDataSourceVersion="powerBI_V3",
                tables=entities,
                relationships=rels,
            ),
        ),
    )
    (BASE / "Mesures.dax").write_text(
        "\n\n".join(n + " = " + f for n, (f, fmt) in MEASURES.items()) + "\n", encoding="utf-8"
    )


def projection(field):
    if field in MEASURES:
        entity, kind = "Production", "Measure"
    else:
        entity, kind = ("Calendrier" if field in ["Mois", "Campagne"] else "Sites"), "Column"
    return {
        "field": {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": field}},
        "queryRef": entity + "." + field,
        "nativeQueryRef": field,
    }


def lit(s):
    return {"expr": {"Literal": {"Value": s}}}


def report():
    write(
        BASE / "PlantScope.pbip",
        dict(
            version="1.0",
            artifacts=[dict(report=dict(path=REPORT.name))],
            settings={"enableAutoRecovery": True},
        ),
        "pbip",
    )
    write(
        REPORT / "definition.pbir",
        dict(version="4.0", datasetReference={"byPath": {"path": "../" + MODEL.name}}),
        "pbir",
    )
    root = REPORT / "definition"
    write(root / "version.json", {"version": "2.0.0"}, "version")
    write(root / "report.json", dict(themeCollection={}), "report")
    pageids = [uid("page/" + str(i)).replace("-", "")[:20] for i in range(len(PAGES))]
    write(
        root / "pages" / "pages.json", dict(pageOrder=pageids, activePageName=pageids[0]), "pages"
    )
    for i, (p, k1, k2, k3, k4) in enumerate(PAGES):
        page = root / "pages" / pageids[i]
        write(
            page / "page.json",
            dict(
                name=pageids[i],
                displayName=f"{i + 1:02}  {p}",
                displayOption="FitToPage",
                height=800,
                width=1400,
            ),
            "page",
        )

        def visual(order, xywh, kind, label, roles, sort=None):
            name = uid(pageids[i] + "/" + str(order)).replace("-", "")[:20]
            x, y, w, h = xywh
            pos = {"x": x, "y": y, "width": w, "height": h, "z": 100 * order, "tabOrder": order}
            query = {
                "queryState": {
                    role: {"projections": [projection(f) for f in keys]}
                    for role, keys in roles.items()
                }
            }
            if sort:
                query["sortDefinition"] = {
                    "sort": [{"field": projection(sort)["field"], "direction": "Ascending"}]
                }
            title = {
                "text": lit("'" + label.replace("'", "''") + "'"),
                "show": lit("true"),
                "fontSize": lit("12D"),
                "fontColor": {"solid": {"color": lit("'#123953'")}},
                "bold": lit("true"),
            }
            config = {
                "visualType": kind,
                "query": query,
                "drillFilterOtherVisuals": True,
                "visualContainerObjects": {"title": [{"properties": title}]},
            }
            write(
                page / "visuals" / name / "visual.json",
                dict(name=name, position=pos, visual=config),
                "visual",
            )

        for n, s in enumerate(["Campagne", "Usine", "Mois"]):
            visual(n, (16, 16 + n * 257, 205, 246), "slicer", s, {"Values": [s]})
        for n, k in enumerate([k1, k2, k3, k4]):
            visual(3 + n, (237 + n * 288, 16, 278, 120), "card", k, {"Values": [k]})
        trend = [k1, k2] if i in (0, 1, 3) else [k1]
        visual(
            7,
            (237, 151, 675, 330),
            "lineChart",
            p + " · évolution mensuelle",
            {"Category": ["Mois"], "Y": trend},
            "Mois",
        )
        metric = k1 if i != 0 else k3
        visual(
            8,
            (928, 151, 454, 330),
            "clusteredBarChart",
            metric + " par usine",
            {"Category": ["Usine"], "Y": [metric]},
            metric,
        )
        extra = ["Pays", "Produit"] if i == 2 else []
        extra_kpi = {0: ["Énergie consommée"], 3: ["Contrôles prévus", "Contrôles réalisés"]}.get(
            i, []
        )
        visual(
            9,
            (237, 500, 1145, 284),
            "tableEx",
            "PlantScope  /  " + p + "  ·  Données simulées",
            {"Values": ["Usine"] + extra + [k1, k2, k3, k4] + extra_kpi},
            "Usine",
        )


if __name__ == "__main__":
    model(checked())
    report()
