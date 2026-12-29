"""Extra tables: add a new one or duplicate an existing one (built-in or extra)."""
from .models import Contact, PCRate, PilotPlan, Section, SiteSettings, Step, WhyPoint

KIND_MODEL = {"rent": PCRate, "pilot": PilotPlan, "inquire": Step, "why": WhyPoint, "contact": Contact}
KIND_NAME = {"rent": "PC Rent style", "pilot": "Pilot Rates style", "inquire": "How to Inquire style",
             "why": "Why Us style", "contact": "Contact style"}
# dashboard tab of each built-in kind
KIND_TAB = {"rent": "rates", "pilot": "pilots", "inquire": "steps", "why": "why", "contact": "contacts"}
# SiteSettings fields that make up each design (the icon is a file, kept apart)
STYLE_KEYS = {
    "rent": ["table_bg", "table_text", "table_line", "table_stripe_a", "table_stripe_b", "table_title_a",
             "table_title_b", "table_icon_size", "table_icon_side"],
    "pilot": ["pilot_bg_a", "pilot_bg_b", "pilot_text", "pilot_border", "pilot_line", "pilot_special",
              "pilot_pill_a", "pilot_pill_b", "pilot_icon_size", "pilot_icon_side"],
}
ICON_FIELD = {"rent": "table_icon", "pilot": "pilot_icon"}
TITLE_FIELD = {"rent": "rent_title", "pilot": "pilot_title", "inquire": "inquire_title", "why": "why_title",
               "contact": "contact_title"}
FILE_FIELDS = ["corner_tl", "corner_tr", "corner_bl", "corner_br", "edge_t", "edge_b", "edge_l", "edge_r"]
SIZE_FIELDS = ["text_scale", "box_width", "box_pad", "corner_size", "corner_offset", "edge_size"]


class StyleProxy:
    """Looks like SiteSettings to the templates, but a custom table's own values win."""

    def __init__(self, site, values):
        self._site, self._v = site, values

    def __getattr__(self, name):
        if name in self._v:
            return self._v[name]
        return getattr(self._site, name)


def style_for(section, site):
    """What the section template should read its colors and titles from."""
    if not section.custom:
        return site
    k = section.ukind
    v = {TITLE_FIELD[k]: section.title}
    if k in STYLE_KEYS:
        for name in STYLE_KEYS[k]:
            v[name] = section.style.get(name, getattr(site, name))
        v[ICON_FIELD[k]] = section.style_icon
    if k == "rent":
        v.update(rent_head=section.title.rpartition(" ")[0], rent_last=section.title.rpartition(" ")[2],
                 sale_main=section.sale_main, sale_tag=section.sale_tag)
    if k == "pilot":
        v["pilot_subtitle"] = section.subtitle
    return StyleProxy(site, v)


def items_for(section):
    """Active rows of one table."""
    model = KIND_MODEL[section.ukind]
    return model.objects.filter(active=True, section=section if section.custom else None)


def effective_style(section, site):
    """Style values of any table as a plain dict (used when copying)."""
    k = section.ukind
    if k not in STYLE_KEYS:
        return {}
    if section.custom:
        return {n: section.style.get(n, getattr(site, n)) for n in STYLE_KEYS[k]}
    return {n: getattr(site, n) for n in STYLE_KEYS[k]}


def _new_key(kind):
    have = set(Section.objects.values_list("key", flat=True))
    n = 2
    while f"{kind}{n}" in have:
        n += 1
    return f"{kind}{n}"


def _next_order():
    last = Section.objects.order_by("-order").first()
    return (last.order if last else 0) + 10


def create_table(kind, name):
    """A new, empty table with the default look of its kind."""
    site = SiteSettings.objects.first() or SiteSettings.objects.create()
    name = name.strip()[:60] or KIND_NAME[kind]
    sec = Section(key=_new_key(kind), label=name[:30], order=_next_order(), custom=True, kind=kind, title=name)
    base = Section(key=kind)  # a built-in stand-in so effective_style reads the site's values
    sec.style = effective_style(base, site)
    sec.save()
    return sec


def duplicate_table(src):
    """A copy of any table: look, pictures and every row."""
    site = SiteSettings.objects.first() or SiteSettings.objects.create()
    k = src.ukind
    new = Section(key=_new_key(k), custom=True, kind=k, order=_next_order(), active=src.active,
                  label=f"{src.label} (copy)"[:30])
    for f in SIZE_FIELDS:
        setattr(new, f, getattr(src, f))
    for f in FILE_FIELDS:
        setattr(new, f, getattr(src, f).name or "")
    new.style = effective_style(src, site)
    if src.custom:
        new.title, new.subtitle = src.title, src.subtitle
        new.sale_main, new.sale_tag = src.sale_main, src.sale_tag
        new.style_icon = src.style_icon.name or ""
    else:
        new.title = getattr(site, TITLE_FIELD[k])
        if k == "pilot":
            new.subtitle = site.pilot_subtitle
        if k == "rent":
            new.sale_main, new.sale_tag = site.sale_main, site.sale_tag
        if k in ICON_FIELD:
            new.style_icon = getattr(site, ICON_FIELD[k]).name or ""
    new.save()
    model = KIND_MODEL[k]
    for row in model.objects.filter(section=src if src.custom else None):
        row.pk = None
        row.section = new
        row.save()
    return new
