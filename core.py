"""Sélection commune aux deux interfaces. Pages physiques PDF, numérotées dès 1."""

from pathlib import Path
import unicodedata, re, json

ROOT = Path(__file__).resolve().parent
OPS = {"inwi": "inwi", "iam": "Maroc Telecom", "orange": "Orange Maroc"}
QUESTIONS = [
    "Quelles sont les offres mobiles proposées par les trois opérateurs ?",
    "Quelles sont les offres data pour entreprises proposées par les trois opérateurs ?",
    "Quelle offre recommandez-vous pour une entreprise ayant besoin d’une connexion Internet professionnelle ?",
]
OFFERS = []


def add(op, p, kind, title, price, detail, go=0, speed=0, hours=0):
    OFFERS.append(
        dict(
            id=f"F{len(OFFERS)+1:02}",
            op=op,
            operator=OPS[op],
            page=p,
            source=op + ".pdf",
            service=kind,
            title=title,
            price=price,
            detail=detail,
            go=go,
            speed=speed,
            hours=hours,
            public="Particulier" if op == "inwi" else "Entreprise",
        )
    )


for g, h, c in [
    (11, 1, 49),
    (2, 4, 49),
    (25, 1, 99),
    (18, 5, 99),
    (29, 2, 119),
    (17, 17, 149),
]:
    add(
        "inwi",
        32,
        "mobile",
        f"Forfait {g} Go + {h} h",
        c,
        f"{h} h d’appels et {g} Go d’Internet mobile. Offre grand public.",
        g,
        hours=h,
    )
for g, m, c in [(30, 2400, 195), (40, 3000, 245)]:
    add(
        "iam",
        3,
        "mobile",
        f"Optimis {m} min",
        c,
        f"{g} Go et {m} min. Sans plafonnement, engagement de 24 mois, accès gratuit. Tarif TTC.",
        g,
        hours=m // 60,
    )
for g, h, c in [(11, 1, 59), (25, 2, 99), (40, 4, 149), (50, 10, 199)]:
    add(
        "orange",
        1,
        "mobile data",
        f"Pro Connect {g}",
        c,
        f"{g} Go et {h} h vers le national. Forfait mixte voix et Internet.",
        g,
        hours=h,
    )
for g, c in [(6, 49), (15, 99), (20, 149), (30, 199), (60, 399)]:
    add(
        "inwi",
        57,
        "data",
        f"Internet 4G • {g} Go",
        c,
        "Avec ou sans engagement. Partage Internet gratuit. Grand public.",
        g,
    )
for g, h, c in [(70, 1, 199), (90, 2, 350)]:
    add(
        "iam",
        23,
        "data",
        f"Box 4G+ • {g} Go",
        c,
        f"{g} Go et {h} h. Avec engagement de 3 mois ou sans engagement. Tarif TTC.",
        g,
        hours=h,
    )
for s, c in [(100, 400), (200, 500), (500, 800), (1000, 1000)]:
    add(
        "iam",
        22,
        "internet fibre",
        f"Fibre optique {s} Mb/s",
        c,
        "Ligne fixe incluse. Engagement minimal de 12 mois. Mise à disposition de l’équipement à 200 DH TTC. Tarif TTC.",
        speed=s,
    )
add(
    "iam",
    22,
    "internet dédiée",
    "Liaison louée Internet",
    None,
    "Bande passante symétrique dédiée de 1 Mb/s à 1 Gb/s. Disponibilité annoncée supérieure à 99,9 %. Tarif à confirmer.",
    speed=1000,
)
add(
    "iam",
    26,
    "vpn",
    "VPN Mobile 4G+",
    None,
    "Accès à l’intranet de l’entreprise en mobilité. Prix non vérifié.",
)
for s, c in [(100, 400), (200, 500)]:
    add(
        "iam",
        24,
        "internet 5g",
        f"Box 5G {s} Mb/s",
        c,
        "Éligibilité 5G nécessaire. Usage limité à la zone activée. Achat de la box obligatoire en supplément. Tarif TTC.",
        speed=s,
    )
add(
    "orange",
    2,
    "internet fixe",
    "Business Box Fixe",
    249,
    "Jusqu’à 12 Mb/s. Mise en service à 249 DH TTC. Vérifier la ville et les frais de matériel. Tarif TTC.",
    speed=12,
)
add(
    "orange",
    2,
    "internet fixe",
    "Business Box Fixe+",
    349,
    "Jusqu’à 30 Mb/s, IP fixe gratuite sur demande. Mise en service à 0 DH. Vérifier l’éligibilité. Tarif TTC.",
    speed=30,
)
add(
    "orange",
    2,
    "internet 4g",
    "Business Box 4G Premium",
    349,
    "Jusqu’à 30 Mb/s. Mise en service à 249 DH TTC. Vérifier la couverture et le matériel. Tarif TTC.",
    speed=30,
)
add(
    "inwi",
    51,
    "internet adsl",
    "ADSL Xtra",
    199,
    "149 DH/mois pendant 12 mois puis 199 DH. Engagement de 12 mois. Équipement à 100 DH. Jusqu’à 20 Mb/s.",
    speed=20,
)


def norm(s):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", s.lower())
        if not unicodedata.combining(c)
    )


def search(q, budget=0, op="", kind="", public=""):
    t = norm(q)

    def number(pattern):
        m = re.search(pattern, t)
        return int(m[1]) if m else 0

    limit = number(r"(\d+)\s*(?:dh|mad|dirham)|(?!)") or number(r"budget\D{0,12}(\d+)")
    if limit and re.search("moins de|inferieur a", t):
        limit -= 1
    cap = min(budget, limit) if budget and limit else budget or limit
    g = number(r"(\d+)\s*(?:go|gb\b)")
    s = number(r"(\d+)\s*m(?:b|ega)") or 1000 * number(r"(\d+)\s*gbps")
    h = number(r"(\d+)\s*h")
    pro = public == "Entreprise" or (
        not public and re.search(r"entrepris|profession|\bpro\b|pme|bureau", t)
    )
    target = public or (
        "Entreprise" if pro else "Particulier" if "particulier" in t else ""
    )
    tech = next(
        (
            a
            for a in ["vpn", "fibre", "adsl", "5g", "4g", "dediee", "fixe"]
            if re.search(r"\b" + a + r"\b", t)
        ),
        "",
    )
    mode = kind or (
        "vpn"
        if tech == "vpn"
        else (
            "internet"
            if s or tech in ["fibre", "adsl", "5g", "dediee", "fixe"]
            else (
                "data"
                if "data" in t or "internet mobile" in t
                else (
                    "mobile"
                    if re.search("mobil|forfait|appel|optimis|connect", t) or h
                    else "internet" if "internet" in t and not g else ""
                )
            )
        )
    )
    wanted = [
        k
        for k, v in OPS.items()
        if norm(v.split()[0] if k != "iam" else v) in t or (k == "iam" and "iam" in t)
    ]
    rows = []
    for a in OFFERS:
        if op and a["op"] != op or wanted and a["op"] not in wanted:
            continue
        if target and a["public"] != target or mode and mode not in a["service"]:
            continue
        if tech and tech not in norm(a["service"] + " " + a["title"]):
            continue
        if cap and (not a["price"] or a["price"] > cap):
            continue
        if g > a["go"] or s > a["speed"] or h > a["hours"]:
            continue
        if not (
            mode
            or tech
            or wanted
            or cap
            or g
            or target
            or op
            or re.search("offre|abonnement|telecom", t)
        ):
            continue
        rows.append(a)
    rows.sort(key=lambda a: (a["price"] or 99999, -a["speed"], -a["go"]))
    if mode == "internet" and pro and not tech and not s and not cap:
        rows.sort(
            key=lambda a: (
                0
                if a["title"] == "Fibre optique 100 Mb/s"
                else 1 if a["title"] == "Business Box Fixe+" else 2
            )
        )
    first = {}
    for a in rows:
        first.setdefault(a["op"], a)
    rows = list(first.values()) + [a for a in rows if a not in first.values()]
    msg = (
        "Aucune fiche vérifiée ne correspond à ces critères."
        if not rows
        else "Une offre par opérateur en premier, puis les autres résultats. Prix hors frais ponctuels."
    )
    if (
        rows
        and mode == "internet"
        and pro
        and rows[0]["title"] == "Fibre optique 100 Mb/s"
    ):
        msg = "Pour un bureau avec visioconférences, je privilégie la fibre 100 Mb/s si le site est éligible. La Box Fixe+ coûte 51 DH de moins pour un débit annoncé plus faible."
        if not any(a["title"] == "Business Box Fixe+" for a in rows):
            msg = msg.split(" La Box")[0]
    if pro and (not op or op == "inwi"):
        msg += " Inwi : la brochure fournie est grand public. Aucune offre entreprise confirmée."
    if cap:
        msg += f" Plafond appliqué : {cap} DH."
    return dict(message=msg, rows=rows)


if __name__ == "__main__":
    import sys

    q, b, op = sys.argv[1:]
    op = "" if op == "all" else op
    print(json.dumps(search(q, int(b), op)))
