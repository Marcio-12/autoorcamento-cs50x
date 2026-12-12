from functools import wraps
from flask import redirect, session


def login_required(f):
    """
    Decorate routes to require login.
    Based on CS50x Finance problem set.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def brl(value):
    """Format value as Brazilian Real (R$)."""
    try:
        return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "R$ 0,00"
