import sqlite3
from flask import Flask, render_template, request, redirect, g

app = Flask(__name__)

DATABASE = "copa2026.db"


# -----------------------------
# CONEXÃO SQLITE
# -----------------------------

def get_db():
    db = getattr(g, "_database", None)

    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row

    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)

    if db is not None:
        db.close()


# -----------------------------
# CRIAR TABELAS
# -----------------------------

def criar_banco():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS selecoes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        grupo TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS estadios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jogos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        grupo TEXT,
        data TEXT,
        hora TEXT,
        estadio TEXT,
        time1 TEXT,
        time2 TEXT,
        gols1 INTEGER DEFAULT 0,
        gols2 INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# INSERIR ESTÁDIOS
# -----------------------------

def inserir_estadios():

    estadios = [
        "Estádio Azteca",
        "Estádio Akron",
        "Estádio BBVA",
        "BC Place",
        "BMO Field",
        "MetLife Stadium",
        "AT&T Stadium",
        "SoFi Stadium",
        "Hard Rock Stadium",
        "Mercedes-Benz Stadium",
        "Lincoln Financial Field",
        "Lumen Field",
        "Levi's Stadium",
        "NRG Stadium",
        "Gillette Stadium",
        "Arrowhead Stadium"
    ]

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    for estadio in estadios:

        cursor.execute("""
        INSERT OR IGNORE INTO estadios(nome)
        VALUES(?)
        """, (estadio,))

    conn.commit()
    conn.close()


# -----------------------------
# ROTA PRINCIPAL
# -----------------------------

@app.route("/")
def index():

    db = get_db()

    jogos = db.execute("""
        SELECT * FROM jogos
        ORDER BY grupo, data
    """).fetchall()

    return render_template(
        "index.html",
        jogos=jogos
    )


# -----------------------------
# CADASTRAR RESULTADO
# -----------------------------

@app.route("/resultado/<int:id>", methods=["POST"])
def resultado(id):

    gols1 = request.form["gols1"]
    gols2 = request.form["gols2"]

    db = get_db()

    db.execute("""
        UPDATE jogos
        SET gols1=?, gols2=?
        WHERE id=?
    """, (gols1, gols2, id))

    db.commit()

    return redirect("/")


# -----------------------------
# CLASSIFICAÇÃO
# -----------------------------

@app.route("/classificacao")
def classificacao():

    db = get_db()

    jogos = db.execute("""
        SELECT * FROM jogos
    """).fetchall()

    tabela = {}

    for jogo in jogos:

        t1 = jogo["time1"]
        t2 = jogo["time2"]

        if t1 not in tabela:
            tabela[t1] = {
                "pts": 0,
                "gp": 0,
                "gc": 0,
                "sg": 0
            }

        if t2 not in tabela:
            tabela[t2] = {
                "pts": 0,
                "gp": 0,
                "gc": 0,
                "sg": 0
            }

        g1 = jogo["gols1"]
        g2 = jogo["gols2"]

        tabela[t1]["gp"] += g1
        tabela[t1]["gc"] += g2

        tabela[t2]["gp"] += g2
        tabela[t2]["gc"] += g1

        if g1 > g2:
            tabela[t1]["pts"] += 3

        elif g2 > g1:
            tabela[t2]["pts"] += 3

        else:
            tabela[t1]["pts"] += 1
            tabela[t2]["pts"] += 1

    for time in tabela:

        tabela[time]["sg"] = (
            tabela[time]["gp"]
            - tabela[time]["gc"]
        )

    return render_template(
        "classificacao.html",
        tabela=tabela
    )


if __name__ == "__main__":

    criar_banco()
    inserir_estadios()

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )