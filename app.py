# Nota de transparência: Utilizei ferramenta de IA apenas como apoio para revisão de sintaxe e estruturação inicial.
# A lógica de negócio, tabelas e regras de orçamento foram baseadas na minha experiência prática e nos exemplos do CS50x.

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import login_required, brl

app = Flask(__name__)

# Filtro customizado para formatar moeda no Jinja
app.jinja_env.filters["brl"] = brl

# Configurar sessão em arquivo (padrão CS50x)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Conectar ao banco SQLite
db = SQL("sqlite:///project.db")


@app.after_request
def after_request(response):
    """Evitar cache nas respostas"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Painel principal com lista de orçamentos e totais"""
    user_id = session["user_id"]

    quotes = db.execute(
        """
        SELECT q.id, c.name AS client_name, c.vehicle, c.phone,
               q.service, q.film_type, q.price, q.status, q.created_at
        FROM quotes q
        JOIN clients c ON q.client_id = c.id
        WHERE q.user_id = ?
        ORDER BY q.created_at DESC
        """,
        user_id,
    )

    total_approved = 0
    total_pending = 0
    for q in quotes:
        if q["status"] == "Aprovado":
            total_approved += float(q["price"])
        elif q["status"] == "Pendente":
            total_pending += float(q["price"])

    return render_template(
        "index.html",
        quotes=quotes,
        total_approved=total_approved,
        total_pending=total_pending,
    )


@app.route("/clients", methods=["GET", "POST"])
@login_required
def clients():
    """Listar e cadastrar novos clientes"""
    user_id = session["user_id"]

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        vehicle = request.form.get("vehicle", "").strip()

        if not name or not phone or not vehicle:
            flash("Preencha todos os campos do cliente.")
            return redirect("/clients")

        db.execute(
            "INSERT INTO clients (user_id, name, phone, vehicle) VALUES (?, ?, ?, ?)",
            user_id,
            name,
            phone,
            vehicle,
        )
        flash("Cliente cadastrado com sucesso!")
        return redirect("/clients")

    client_list = db.execute(
        "SELECT * FROM clients WHERE user_id = ? ORDER BY name ASC", user_id
    )
    return render_template("clients.html", clients=client_list)


@app.route("/new_quote", methods=["GET", "POST"])
@login_required
def new_quote():
    """Criar um novo orçamento para um cliente existente"""
    user_id = session["user_id"]

    if request.method == "POST":
        client_id = request.form.get("client_id")
        service = request.form.get("service", "").strip()
        film_type = request.form.get("film_type", "").strip()
        price_str = request.form.get("price", "").strip().replace(",", ".")

        if not client_id or not service or not film_type or not price_str:
            flash("Preencha todos os campos do orçamento.")
            return redirect("/new_quote")

        try:
            price = float(price_str)
            if price <= 0:
                raise ValueError
        except ValueError:
            flash("Informe um valor válido maior que zero.")
            return redirect("/new_quote")

        # Garantir que o cliente pertence ao utilizador autenticado
        check = db.execute(
            "SELECT id FROM clients WHERE id = ? AND user_id = ?", client_id, user_id
        )
        if not check:
            flash("Cliente inválido.")
            return redirect("/new_quote")

        db.execute(
            """
            INSERT INTO quotes (user_id, client_id, service, film_type, price, status)
            VALUES (?, ?, ?, ?, ?, 'Pendente')
            """,
            user_id,
            client_id,
            service,
            film_type,
            price,
        )
        flash("Orçamento criado!")
        return redirect("/")

    client_list = db.execute(
        "SELECT id, name, vehicle FROM clients WHERE user_id = ? ORDER BY name ASC",
        user_id,
    )
    return render_template("new_quote.html", clients=client_list)


@app.route("/update_status", methods=["POST"])
@login_required
def update_status():
    """Atualizar o status de um orçamento (Pendente / Aprovado / Cancelado)"""
    user_id = session["user_id"]
    quote_id = request.form.get("quote_id")
    new_status = request.form.get("status")

    if new_status not in ["Pendente", "Aprovado", "Cancelado"]:
        flash("Status inválido.")
        return redirect("/")

    db.execute(
        "UPDATE quotes SET status = ? WHERE id = ? AND user_id = ?",
        new_status,
        quote_id,
        user_id,
    )
    flash("Status atualizado.")
    return redirect("/")


@app.route("/delete_quote", methods=["POST"])
@login_required
def delete_quote():
    """Excluir um orçamento"""
    user_id = session["user_id"]
    quote_id = request.form.get("quote_id")

    db.execute("DELETE FROM quotes WHERE id = ? AND user_id = ?", quote_id, user_id)
    flash("Orçamento removido.")
    return redirect("/")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Login de utilizador"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Informe usuário e senha.")
            return render_template("login.html")

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Usuário ou senha incorretos.")
            return render_template("login.html")

        session["user_id"] = rows[0]["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Logout"""
    session.clear()
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Registo de nova conta"""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username or not password or not confirmation:
            flash("Preencha todos os campos.")
            return render_template("register.html")

        if password != confirmation:
            flash("As senhas não conferem.")
            return render_template("register.html")

        try:
            new_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                generate_password_hash(password),
            )
        except ValueError:
            flash("Esse nome de usuário já existe.")
            return render_template("register.html")

        session["user_id"] = new_id
        flash("Conta criada com sucesso!")
        return redirect("/")

    return render_template("register.html")
