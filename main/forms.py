from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from django.forms import modelformset_factory

from .models import Contact, PCRate, PilotPlan, Section, SiteSettings, Song, Step, WhyPoint

MAX_UPLOAD = 4 * 1024 * 1024  # Vercel rejects request bodies over ~4.5 MB


class ColorInput(forms.TextInput):
    input_type = "color"


class FileInput(forms.ClearableFileInput):
    template_name = "dashboard/file_input.html"


class AudioInput(forms.ClearableFileInput):
    template_name = "dashboard/audio_input.html"


class StyledMixin:
    """Size-limit uploads and give every field a clean widget."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for name, f in self.fields.items():
            if isinstance(f, forms.CharField) and not isinstance(f, forms.URLField):
                f.strip = False  # spaces typed at the start/end are part of the text (used for spacing)
            if isinstance(f.widget, forms.ClearableFileInput):
                f.widget = AudioInput() if name == "file" else FileInput()
            if isinstance(f.widget, forms.Textarea):
                f.widget.attrs["rows"] = 3

    def clean(self):
        data = super().clean()
        for name, f in self.fields.items():
            up = self.files.get(self.add_prefix(name))
            if up and up.size > MAX_UPLOAD:
                self.add_error(name, "File is too big (max 4 MB).")
        return data


TABLE_FIELDS = ["table_bg", "table_text", "table_line", "table_stripe_a", "table_stripe_b",
                "table_title_a", "table_title_b", "table_icon", "table_icon_size", "table_icon_side"]
PILOT_FIELDS = ["pilot_bg_a", "pilot_bg_b", "pilot_text", "pilot_border", "pilot_line", "pilot_special",
                "pilot_pill_a", "pilot_pill_b", "pilot_icon", "pilot_icon_size", "pilot_icon_side"]
LAYOUT_FIELDS = ["hero_position", "hero_height", "show_crown", "show_mascot", "show_gadgets", "show_hearts"]


class SiteForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        exclude = LAYOUT_FIELDS + TABLE_FIELDS + PILOT_FIELDS  # these live on the Layout and PC Rates tabs
        widgets = {"logo_width": forms.NumberInput(attrs={"min": 60, "max": 700, "step": 10})}


class TableStyleForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = TABLE_FIELDS
        widgets = {n: ColorInput() for n in TABLE_FIELDS if n.split("_")[1] in ("bg", "text", "line", "stripe", "title")}


class PilotStyleForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = PILOT_FIELDS
        widgets = {n: ColorInput() for n in PILOT_FIELDS if not n.startswith("pilot_icon")}


class CornerForm(StyledMixin, forms.ModelForm):
    def clean_box_width(self):
        w = self.cleaned_data["box_width"]
        if w and w < 300:
            raise forms.ValidationError("Use 0 for normal size, or 300 or more.")
        return w

    class Meta:
        model = Section
        fields = ["box_width", "box_pad", "corner_tl", "corner_tr", "corner_bl", "corner_br", "corner_size", "corner_offset",
                  "edge_t", "edge_b", "edge_l", "edge_r", "edge_size"]


class HeroLayoutForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = LAYOUT_FIELDS


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ["label", "order", "active"]
        widgets = {"order": forms.HiddenInput()}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["label"].strip = False


def section_formset(data=None):
    FS = modelformset_factory(Section, form=SectionForm, extra=0, can_delete=False)
    return FS(data, queryset=Section.objects.all(), prefix="sections")


def _form(model, fields):
    meta = type("Meta", (), {"model": model, "fields": fields})
    return type(f"{model.__name__}Form", (StyledMixin, forms.ModelForm), {"Meta": meta})


# section key -> (tab label, hint, model, fields)
SECTIONS = {
    "rates": ("PC Rates", "Each row is one line on the PC Rent board. Colors and the default icon are in the Table style card.",
              PCRate, ["text", "icon", "order", "active"]),
    "pilots": ("Pilot Rates", "Details and prices: one line per row. Colors and the default icon are in the Table style card.",
               PilotPlan, ["title", "icon", "tag", "details", "prices", "special", "order", "active"]),
    "steps": ("How to Inquire", "The steps shown in order.", Step, ["emoji", "text", "order", "active"]),
    "why": ("Why Us", "The check-list under Why Choose Us.", WhyPoint, ["text", "order", "active"]),
    "songs": ("Music", "Background songs. The visitor taps the music button to play; songs play in this order.", Song,
              ["title", "artist", "file", "url", "order", "active"]),
    "contacts": ("Contacts", "Accounts and profile pictures.", Contact,
                 ["platform", "name", "username", "link", "photo", "order", "active"]),
}


# dashboard tab -> page section that gets corner pictures
CORNER_SECTIONS = {"rates": "rent", "pilots": "pilot", "steps": "inquire", "why": "why", "contacts": "contact"}


def formset_for(key, data=None, files=None):
    _, _, model, fields = SECTIONS[key]
    FS = modelformset_factory(model, form=_form(model, fields), extra=1, can_delete=True)
    return FS(data, files, queryset=model.objects.all(), prefix=key)


class PasswordForm(PasswordChangeForm):
    pass
