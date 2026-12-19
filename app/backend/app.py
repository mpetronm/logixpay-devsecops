"""LogixPay-API - API REST de Liquidacion y Trazabilidad de Carga (FinLogix Austral SpA).

Ninguna credencial vive en el codigo: JWT_SECRET, ADMIN_USER y ADMIN_PASSWORD se
inyectan como variables de entorno desde AWS Secrets Manager (via user-data).
"""
import hmac
import logging
import os
import time
from functools import wraps

import jwt
from flask import Flask, jsonify, request

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("logixpay")

JWT_SECRET = os.environ.get("JWT_SECRET", "")
ADMIN_USER = os.environ.get("ADMIN_USER", "")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
TOKEN_TTL = int(os.environ.get("TOKEN_TTL_SECONDS", "900"))  # AC-12: sesion de 15 min
NODE = os.environ.get("NODE_NAME", "unknown")

# Datos de ejemplo (sin informacion real)
LIQUIDACIONES = [
    {"id": "LQ-0001", "guia": "GD-884201", "transportista": "Transportes Sur Ltda", "monto_clp": 1450000, "estado": "PAGADA"},
    {"id": "LQ-0002", "guia": "GD-884202", "transportista": "Cargas del Biobio SpA", "monto_clp": 980500, "estado": "AUTORIZADA"},
    {"id": "LQ-0003", "guia": "GD-884203", "transportista": "Flota Austral EIRL", "monto_clp": 2210000, "estado": "PENDIENTE"},
]


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Node"] = NODE  # permite evidenciar el balanceo/failover entre AZ
    return resp


def require_token(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify(error="token requerido"), 401
        try:
            claims = jwt.decode(auth[7:], JWT_SECRET, algorithms=["HS256"])
        except jwt.PyJWTError:
            log.warning("token invalido desde %s", request.remote_addr)
            return jsonify(error="token invalido o expirado"), 401
        request.user = claims["sub"]
        return fn(*args, **kwargs)

    return wrapper


@app.get("/health")
def health():
    return jsonify(status="ok", node=NODE)


@app.post("/api/v1/auth/login")
def login():
    body = request.get_json(silent=True) or {}
    user, pwd = str(body.get("username", "")), str(body.get("password", ""))
    ok = bool(ADMIN_USER and ADMIN_PASSWORD and JWT_SECRET) \
        and hmac.compare_digest(user, ADMIN_USER) \
        and hmac.compare_digest(pwd, ADMIN_PASSWORD)
    if not ok:
        log.warning("login fallido usuario=%s ip=%s", user[:32], request.remote_addr)
        return jsonify(error="credenciales invalidas"), 401
    now = int(time.time())
    token = jwt.encode({"sub": user, "iat": now, "exp": now + TOKEN_TTL}, JWT_SECRET, algorithm="HS256")
    log.info("login exitoso usuario=%s", user)
    return jsonify(access_token=token, token_type="Bearer", expires_in=TOKEN_TTL)


@app.get("/api/v1/liquidaciones")
@require_token
def liquidaciones():
    log.info("consulta liquidaciones usuario=%s", request.user)
    return jsonify(items=LIQUIDACIONES, total=len(LIQUIDACIONES))
