import mimetypes
import os
import re
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import SuspiciousFileOperation
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils._os import safe_join
from django.views.decorators.http import require_POST

from .forms import CORNER_SECTIONS, CornerForm, CustomTableForm, HeroLayoutForm, PilotStyleForm, TableStyleForm, PasswordForm, SECTIONS, SiteForm, formset_for, section_formset
from .tables import KIND_MODEL, KIND_NAME, KIND_TAB, create_table, duplicate_table, items_for, style_for
from .models import Contact, PCRate, PilotPlan, SECTION_DEFAULTS, Section, SiteSettings, Song, StoredFile, Step, WhyPoint


def get_site():
    return SiteSettings.objects.first() or SiteSettings.objects.create()


def ensure_sections():
    """Make sure every page section has a row (safety net if the seed migration was skipped)."""
    have = set(Section.objects.values_list("key", flat=True))
    for n, (key, label) in enumerate(SECTION_DEFAULTS, 1):
        if key not in have:
            Section.objects.create(key=key, label=label, order=n * 10)


def home(request):
    ensure_sections()
    site = SiteSettings.objects.first() or SiteSettings()
    sections = list(Section.objects.filter(active=True))
    for sec in sections:  # each table brings its own rows and look
        sec.items, sec.st = items_for(sec), style_for(sec, site)
    return render(request, "main/home.html", {
        "site": site,
        "sections": sections,
        "section_keys": {x.key for x in sections},
        "songs": [{"title": s.title, "artist": s.artist, "src": s.src} for s in Song.objects.filter(active=True) if s.src],
        "is_admin": request.user.is_authenticated and request.user.is_staff,
    })


def media(request, name):
    if settings.USE_DB_MEDIA:
        f = StoredFile.objects.filter(name=name).first()
        if not f:
            raise Http404
        data, ctype = bytes(f.data), f.content_type
    else:  # running on your own computer: files are on disk
        try:
            path = safe_join(settings.MEDIA_ROOT, name)
        except SuspiciousFileOperation:
            raise Http404
        if not os.path.isfile(path):
            raise Http404
        with open(path, "rb") as fh:
            data = fh.read()
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    total = len(data)
    headers = {"Cache-Control": "public, max-age=3600", "Accept-Ranges": "bytes"}
    m = re.match(r"bytes=(\d*)-(\d*)$", request.headers.get("Range", ""))  # Safari/iOS need byte ranges for audio
    if m and (m[1] or m[2]):
        start = int(m[1]) if m[1] else max(total - int(m[2]), 0)
        end = min(int(m[2]), total - 1) if m[1] and m[2] else total - 1
        if start > end or start >= total:
            return HttpResponse(status=416, headers={"Content-Range": f"bytes */{total}"})
        headers["Content-Range"] = f"bytes {start}-{end}/{total}"
        return HttpResponse(data[start:end + 1], status=206, content_type=ctype, headers=headers)
    return HttpResponse(data, content_type=ctype, headers=headers)


# ---------- admin login + dashboard ----------
MAX_TRIES, LOCK_SECONDS = 5, 300


def _ip(request):
    return (request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", "?"))


def admin_required(view):
    @wraps(view)
    def wrapper(request, *a, **kw):
        u = request.user
        if not (u.is_authenticated and u.is_active and u.is_staff):
            return redirect("admin-login")
        return view(request, *a, **kw)
    return wrapper


def admin_login(request):
    u = request.user
    if u.is_authenticated and u.is_staff:
        return redirect("dashboard")
    error = ""
    if request.method == "POST":
        key = f"login-fail:{_ip(request)}"
        if cache.get(key, 0) >= MAX_TRIES:
            error = "Too many attempts. Try again in a few minutes."
        else:
            user = authenticate(request, username=request.POST.get("username", "").strip(),
                                password=request.POST.get("password", ""))
            if user and user.is_staff:
                cache.delete(key)
                login(request, user)
                return redirect("dashboard")
            cache.set(key, cache.get(key, 0) + 1, LOCK_SECONDS)
            error = "Wrong username or password."
    return render(request, "dashboard/login.html", {"error": error, "site": get_site()}, status=401 if error else 200)


@require_POST
def admin_logout(request):
    logout(request)
    return redirect("home")


def _table_pk(section):
    """'table-7' -> 7 (the dashboard tab of an extra table), else None."""
    m = re.fullmatch(r"table-(\d+)", section)
    return int(m[1]) if m else None


@admin_required
def dashboard(request, section="site"):
    extra = list(Section.objects.filter(custom=True))
    pk = _table_pk(section)
    if section not in ("site", "layout", "account", *SECTIONS) and pk not in {x.pk for x in extra}:
        raise Http404
    tabs = ([("site", "Site & Icon"), ("layout", "Layout")] + [(k, v[0]) for k, v in SECTIONS.items()]
            + [(f"table-{x.pk}", x.label) for x in extra] + [("account", "Password")])
    label = dict(tabs)
    icons = {"site": "🎨", "layout": "🧩", "rates": "💻", "pilots": "🎮", "steps": "📝", "why": "⭐", "contacts": "💬",
             "songs": "🎵", "account": "🔒"}
    nav = [("Website", [(k, label[k], icons[k]) for k in ("site", "layout")]),
           ("Tables", [(k, label[k], icons[k]) for k in ("rates", "pilots", "steps", "why", "contacts")]
            + [(f"table-{x.pk}", x.label, "★") for x in extra]),
           ("More", [("songs", label["songs"], icons["songs"]), ("account", label["account"], icons["account"])])]
    # where the live preview scrolls to for each tab
    anchors = {"rates": "rent", "pilots": "pilot", "steps": "inquire", "why": "why", "contacts": "contact"}
    anchors.update({f"table-{x.pk}": x.key for x in extra})
    ctx = {"tabs": tabs, "nav": nav, "section": section, "title": label[section], "site": get_site(),
           "preview_anchor": anchors.get(section, "home")}
    post = request.method == "POST"
    if pk:
        return _custom_table(request, ctx, next(x for x in extra if x.pk == pk), post)
    if section == "site":
        form = SiteForm(request.POST if post else None, request.FILES if post else None, instance=get_site())
        if post and form.is_valid():
            form.save()
            messages.success(request, "Saved. Site text and icon are live.")
            return redirect("dashboard", section)
        ctx["form"] = form
    elif section == "layout":
        ensure_sections()
        hero = HeroLayoutForm(request.POST if post else None, instance=get_site(), prefix="hero")
        fs = section_formset(request.POST if post else None)
        if post and hero.is_valid() and fs.is_valid():
            hero.save()
            fs.save()
            messages.success(request, "Saved. The new layout is live.")
            return redirect("dashboard", section)
        ctx["form"], ctx["formset"] = hero, fs
        ctx["kinds"] = KIND_NAME.items()
        ctx["hint"] = "Choose how the first screen looks, then use the arrows to move the sections up or down."
    elif section == "account":
        form = PasswordForm(request.user, request.POST if post else None)
        if post and form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)
            messages.success(request, "Password changed.")
            return redirect("dashboard", section)
        ctx["form"] = form
    else:
        fs = formset_for(section, request.POST if post else None, request.FILES if post else None)
        style = None
        if section in ("rates", "pilots"):  # the table's colors and default icon live beside its rows
            StyleForm = TableStyleForm if section == "rates" else PilotStyleForm
            style = StyleForm(request.POST if post else None, request.FILES if post else None,
                              instance=get_site(), prefix="style")
        corner = None
        if section in CORNER_SECTIONS:  # small pictures in the block's corners
            ensure_sections()
            corner = CornerForm(request.POST if post else None, request.FILES if post else None,
                                instance=Section.objects.get(key=CORNER_SECTIONS[section]), prefix="corner")
        valid = [f.is_valid() for f in (fs, style, corner) if f is not None]  # check all so every error shows
        if post and all(valid):
            fs.save()
            style and style.save()
            corner and corner.save()
            messages.success(request, "Saved. Changes are live.")
            return redirect("dashboard", section)
        ctx["formset"], ctx["hint"], ctx["style_form"], ctx["corner_form"] = fs, SECTIONS[section][1], style, corner
        if section in CORNER_SECTIONS:
            ctx["table"] = Section.objects.get(key=CORNER_SECTIONS[section])
    if post:
        messages.error(request, "Please fix the highlighted fields.")
    return render(request, "dashboard/dashboard.html", ctx)


def _custom_table(request, ctx, sec, post):
    """Dashboard page of one extra table: its name/colors, size & pictures and its rows."""
    kind = sec.ukind
    tab = KIND_TAB[kind]
    data, files = (request.POST, request.FILES) if post else (None, None)
    info = CustomTableForm(data, files, instance=sec, prefix="info")
    corner = CornerForm(data, files, instance=sec, prefix="corner")
    fs = formset_for(tab, data, files, table=sec)
    valid = [f.is_valid() for f in (info, corner, fs)]  # check all so every error shows
    if post and all(valid):
        info.save()
        corner.save()
        rows = fs.save(commit=False)
        for obj in fs.deleted_objects:
            obj.delete()
        for obj in rows:
            obj.section = sec
            obj.save()
        messages.success(request, "Saved. Changes are live.")
        return redirect("dashboard", f"table-{sec.pk}")
    if post:
        messages.error(request, "Please fix the highlighted fields.")
    ctx.update(formset=fs, corner_form=corner, info_form=info, table=sec, custom=True,
               hint=f"An extra table ({KIND_NAME[kind]}). Edit its look, size and rows below. Use Layout to move it up or down.")
    return render(request, "dashboard/dashboard.html", ctx)


@admin_required
@require_POST
def add_table(request):
    kind = request.POST.get("kind", "")
    if kind not in KIND_MODEL:
        raise Http404
    sec = create_table(kind, request.POST.get("name", ""))
    messages.success(request, "New table added. Fill in its rows below.")
    return redirect("dashboard", f"table-{sec.pk}")


@admin_required
@require_POST
def copy_table(request, pk):
    ensure_sections()
    new = duplicate_table(get_object_or_404(Section, pk=pk))
    messages.success(request, "Table duplicated. Edit the copy below.")
    return redirect("dashboard", f"table-{new.pk}")


@admin_required
@require_POST
def delete_table(request, pk):
    sec = get_object_or_404(Section, pk=pk, custom=True)  # the five built-in blocks can only be hidden
    sec.delete()
    messages.success(request, "Table deleted.")
    return redirect("dashboard", "layout")
