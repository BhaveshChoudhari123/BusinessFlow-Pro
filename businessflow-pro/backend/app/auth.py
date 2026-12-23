import base64
import hashlib
import os
import secrets
from datetime import timedelta

import pyotp
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from cryptography.fernet import Fernet
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select

from .db import (
    Repo,
    check,
    clean,
    companies,
    insert,
    mail,
    members,
    now,
    one,
    prod,
    sessions,
    tables,
    tokens,
    transaction,
    users,
)

api = APIRouter()
roles = ["Admin", "Manager", "Accountant", "Employee"]
ph = PasswordHasher()


def local_secret():
    # Manual local installs get an untracked secret shared by the API and worker.
    from pathlib import Path

    path = Path(".flow-key")
    try:
        with path.open("x") as f:
            path.chmod(0o600)
            f.write(secrets.token_urlsafe(48))
    except FileExistsError:
        pass
    return path.read_text().strip()


secret = os.getenv("SECRET_KEY") or local_secret()
box = Fernet(base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest()))


def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def password(value):
    check(10 <= len(value) <= 128, "Password must contain 10–128 characters")
    return ph.hash(value)


def verify(u, pwd):
    try:
        return u and u["active"] and ph.verify(u["password_hash"], pwd)
    except VerificationError:
        return False


def address(value):
    from email_validator import EmailNotValidError, validate_email

    try:
        return validate_email(value, check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        raise HTTPException(422, "Invalid email address")


def string(v, maxlen=150):
    check(
        isinstance(v, str) and 0 < len(v.strip()) <= maxlen and "\0" not in v,
        "Enter a valid value",
    )
    return v.strip()


def tenant(c, user, name, demo=False):
    co = insert(
        c,
        companies,
        name=string(name),
        demo=demo,
        settings=dict(
            currency="INR",
            timezone="Asia/Kolkata",
            year_start=4,
            days=5,
            tolerance="0.00",
        ),
    )
    insert(c, members, company_id=co["id"], user_id=user, role="Admin")
    return co["id"]


def issue(c, email, kind, cid=None, role=None):
    raw = secrets.token_urlsafe(36)
    c.execute(
        tokens.delete().where(
            tokens.c.email == email, tokens.c.kind == kind, tokens.c.company_id == cid
        )
    )
    insert(
        c,
        tokens,
        email=email,
        kind=kind,
        digest=digest(raw),
        expires=now() + timedelta(minutes=30 if kind == "reset" else 1440),
        company_id=cid,
        role=role,
    )
    link = (
        os.getenv("APP_URL", "http://localhost:5173").rstrip("/")
        + "/#"
        + kind
        + "="
        + raw
    )
    insert(
        c,
        mail,
        recipient=email,
        subject="BusinessFlow Pro · " + kind,
        body="Open this personal link to continue. Ignore it if unexpected.\n" + link,
        company_id=cid,
    )


def use(c, raw, kind):
    row = one(
        c,
        select(tokens)
        .where(
            tokens.c.kind == kind,
            tokens.c.digest == digest(raw),
            tokens.c.expires > now(),
        )
        .with_for_update(),
    )
    check(row, "Invalid or expired link", 400)
    c.execute(tokens.delete().where(tokens.c.id == row["id"]))
    return row


def context(request: Request):
    write = request.method != "GET"
    with transaction(write) as c:
        key = request.headers.get("X-Api-Key")
        if key:
            check(not write, "Read-only API key", 403)
            t = tables["keys"]
            s = one(
                c,
                select(t).where(
                    t.c.digest == digest(key),
                    t.c.expires > now(),
                    t.c.status == "Active",
                ),
            )
        else:
            s = one(
                c,
                select(sessions).where(
                    sessions.c.digest == digest(request.cookies.get("bf", "")),
                    sessions.c.expires > now(),
                ),
            )
        check(s, "Please sign in again", 401)
        cid = s["company_id"]
        if write and request.headers.get("x-workspace"):
            check(
                request.headers["x-workspace"] == str(cid),
                "Workspace changed. Reload this tab.",
                409,
            )
        if write:
            c.execute(
                select(companies.c.id).where(companies.c.id == cid).with_for_update()
            )
        member = one(
            c,
            select(members)
            .join(users)
            .where(
                users.c.active == True,
                members.c.user_id == s["user_id"],
                members.c.company_id == cid,
                members.c.role.in_(roles),
            ),
        )
        check(member, "Membership unavailable", 401)
        r = Repo(
            c,
            cid,
            s["user_id"],
            member["role"],
            member["id"],
            request.state.rid,
            request.client.host,
        )
        r.session = s["id"]
        if key:
            check(
                r.role == "Admin" and request.url.path == "/api/v1/" + s["scope"],
                "API key scope denied",
                403,
            )
            r.audit("API key used", "keys", s["id"])
        yield r


DB = Depends(context)


class Form(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=256)
    name: str = ""
    email: str = ""
    password: str = ""
    current: str = ""
    company: str = ""
    token: str = ""
    remember: bool = False
    code: str = ""
    role: str = "Employee"
    id: int = 0
    preferences: dict = {}


def account(c, email):
    return one(c, select(users).where(users.c.email == email))


def current(r):
    return one(r.c, select(users).where(users.c.id == r.user))


def info(r):
    u = current(r)
    cos = r.c.execute(
        select(companies.c.id, companies.c.name, members.c.role)
        .join(members)
        .where(members.c.user_id == r.user, members.c.role.in_(roles))
    ).mappings()
    return clean(
        dict(
            user={k: u[k] for k in ["name", "email", "verified", "preferences", "id"]},
            otp=bool(u["otp"]),
            photo=bool(u["photo"]),
            company=r.company,
            companies=[dict(x) for x in cos],
            role=r.role,
            mid=r.mid,
            day=r.day,
            team=[
                {k: v for k, v in x.items() if k != "email" or r.role == "Admin"}
                for x in r.roster()
                if x["role"] in roles
            ],
        )
    )


@api.get("/auth/session")
def session_state(request: Request):
    if not request.cookies.get("bf"):
        return None
    try:
        for r in context(request):
            return info(r)
    except HTTPException as ex:
        if ex.status_code != 401:
            raise
    return None


@api.get("/auth/me")
def me(r=DB):
    return info(r)


def sign(c, resp, user, cid, remember, req):
    raw = secrets.token_urlsafe(40)
    secs = int(os.getenv("SESSION_EXPIRY", 43200)) * (14 if remember else 1)
    insert(
        c,
        sessions,
        user_id=user,
        company_id=cid,
        digest=digest(raw),
        expires=now() + timedelta(seconds=secs),
    )
    resp.set_cookie(
        "bf",
        raw,
        httponly=True,
        secure=prod,
        samesite="lax",
        max_age=secs if remember else None,
    )
    Repo(c, cid, user, rid=req.state.rid, ip=req.client.host).audit("Login")
    return {"ok": True}


@api.post("/auth/{action}")
def auth(action: str, f: Form, request: Request, response: Response):
    with transaction() as c:
        if action in ("login", "register", "forgot"):
            email = address(f.email)
            u = account(c, email)
            if action == "forgot":
                if u and u["active"]:
                    issue(c, email, "reset")
                return {"ok": True}
            if action == "register":
                check(not u, "Account already registered", 409)
                u = insert(
                    c,
                    users,
                    email=email,
                    name=string(f.name),
                    password_hash=password(f.password),
                )
                cid = tenant(c, u["id"], f.company)
                issue(c, email, "verify")
                return sign(c, response, u["id"], cid, f.remember, request)
            m = (
                one(
                    c,
                    select(members)
                    .where(members.c.user_id == u["id"], members.c.role.in_(roles))
                    .order_by(members.c.id),
                )
                if u
                else None
            )
            if not (
                verify(u, f.password)
                and m
                and (
                    not u["otp"]
                    or pyotp.TOTP(box.decrypt(u["otp"].encode()).decode()).verify(
                        f.code
                    )
                )
            ):
                if m:
                    Repo(
                        c,
                        m["company_id"],
                        u["id"],
                        rid=request.state.rid,
                        ip=request.client.host,
                    ).audit("Failed login")
                response.status_code = 401
                return {"detail": "Check email, password and authenticator code"}
            return sign(c, response, u["id"], m["company_id"], f.remember, request)
        check(action in ["verify", "reset", "invite"], "Unknown action", 404)
        tok = use(c, f.token, action)
        u = account(c, tok["email"])
        if action == "invite":
            if not u:
                u = insert(
                    c,
                    users,
                    email=tok["email"],
                    password_hash=password(f.password),
                    name=string(f.name),
                    verified=True,
                )
            else:
                check(
                    verify(u, f.password)
                    and (
                        not u["otp"]
                        or pyotp.TOTP(box.decrypt(u["otp"].encode()).decode()).verify(
                            f.code
                        )
                    ),
                    "Check account credentials",
                    403,
                )
            cid = tok["company_id"]
            insert(c, members, user_id=u["id"], company_id=cid, role=tok["role"])
            Repo(c, cid, u["id"]).audit("Invitation accepted")
            return sign(c, response, u["id"], cid, False, request)
        if action == "reset":
            c.execute(
                users.update()
                .where(users.c.id == u["id"])
                .values(password_hash=password(f.password))
            )
            c.execute(sessions.delete().where(sessions.c.user_id == u["id"]))
        c.execute(users.update().where(users.c.id == u["id"]).values(verified=True))
        return {"ok": True}


@api.post("/account/{action}")
def manage(action: str, f: Form, response: Response, r=DB):
    c = r.c
    u = current(r)
    if action == "logout":
        response.delete_cookie("bf")
        c.execute(sessions.delete().where(sessions.c.id == r.session))
    elif action == "profile":
        prefs = {
            k: bool(v)
            for k, v in f.preferences.items()
            if k in ["daily", "weekly", "alerts"]
        }
        c.execute(
            users.update()
            .where(users.c.id == r.user)
            .values(name=string(f.name), preferences=prefs)
        )
    elif action == "verify":
        issue(c, u["email"], "verify")
    elif action in ["password", "deactivate", "otp", "disable-otp", "setup"]:
        check(verify(u, f.current), "Incorrect current password", 403)
        if action == "setup":
            check(not u["otp"], "Already enabled")
            return {"secret": pyotp.random_base32()}
        if action == "password":
            c.execute(
                users.update()
                .where(users.c.id == r.user)
                .values(password_hash=password(f.password))
            )
            c.execute(
                tokens.delete().where(
                    tokens.c.email == u["email"], tokens.c.kind == "reset"
                )
            )
        elif action == "deactivate":
            for m in c.execute(
                select(members).where(
                    members.c.user_id == r.user, members.c.role == "Admin"
                )
            ).mappings():
                check(
                    c.scalar(
                        select(func.count())
                        .select_from(members.join(users))
                        .where(
                            members.c.company_id == m["company_id"],
                            members.c.role == "Admin",
                            users.c.active == True,
                        )
                    )
                    > 1,
                    "Assign another administrator first",
                )
            c.execute(users.update().where(users.c.id == r.user).values(active=False))
        else:
            import re

            secret = (
                f.token
                if action == "otp" and not u["otp"]
                else box.decrypt(u["otp"].encode()).decode()
                if u["otp"] and action == "disable-otp"
                else ""
            )
            check(
                re.fullmatch("[A-Z2-7]{32}", secret)
                and pyotp.TOTP(secret).verify(f.code),
                "Incorrect code",
            )
            c.execute(
                users.update()
                .where(users.c.id == r.user)
                .values(
                    otp=box.encrypt(secret.encode()).decode()
                    if action == "otp"
                    else None
                )
            )
        c.execute(sessions.delete().where(sessions.c.user_id == r.user))
        response.delete_cookie("bf")
    elif action in ("company", "switch"):
        cid = tenant(c, r.user, f.company) if action == "company" else f.id
        check(
            one(
                c,
                select(members).where(
                    members.c.company_id == cid,
                    members.c.user_id == r.user,
                    members.c.role.in_(roles),
                ),
            ),
            "Access denied",
            403,
        )
        c.execute(
            sessions.update().where(sessions.c.id == r.session).values(company_id=cid)
        )
    else:
        check(r.role == "Admin", "Admin required", 403)
        if action == "invite":
            check(
                f.role in roles
                and not any(x["email"] == address(f.email) for x in r.roster()),
                "Check role or existing member",
            )
            check(u["verified"], "Verify your email before inviting teammates", 403)
            issue(c, address(f.email), "invite", r.cid, f.role)
        elif action == "role":
            check(
                f.role in roles + ["Removed"] and f.id != r.mid, "Invalid role change"
            )
            m = r.get("memberships", f.id)
            r.edit("memberships", f.id, role=f.role)
            c.execute(
                sessions.delete().where(
                    sessions.c.user_id == m["user_id"], sessions.c.company_id == r.cid
                )
            )
            t = tables["keys"]
            c.execute(
                t.update()
                .where(t.c.user_id == m["user_id"], t.c.company_id == r.cid)
                .values(status="Revoked")
            )
            r.audit(
                "Role changed", "memberships", f.id, previous=m["role"], role=f.role
            )
        else:
            raise HTTPException(404, "Unknown action")
    r.audit(action, "users", r.user)
    return {"ok": True}
