from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


HEX = RegexValidator(r"^#[0-9a-fA-F]{6}$", "Pick a color.")


class SiteSettings(models.Model):
    # branding
    logo = models.FileField(
        "Big logo (picture)", upload_to="site/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. Shown as the big title on the first screen. A PNG with a see-through background looks best.")
    logo_width = models.PositiveIntegerField(
        "Logo width (px)", default=320, validators=[MinValueValidator(60), MaxValueValidator(700)],
        help_text="How wide the logo picture is on a computer (60 to 700). It shrinks on small phones.")
    short_name = models.CharField(
        "Big title text", max_length=20, blank=True, default="DRX",
        help_text="Optional. Leave empty to show only the logo picture. Also used in the top bar and footer.")
    brand_name = models.CharField("Name under the title", max_length=80, blank=True, default="Dara ClayHrt Dnz",
                                  help_text="Optional. Leave empty to hide.")
    badge = models.CharField(max_length=60, blank=True, default="PILOT & PC RENTS", help_text="Optional. Leave empty to hide.")
    tagline = models.CharField(max_length=80, blank=True, default="Play • Grind • Enjoy", help_text="Optional. Leave empty to hide.")
    icon = models.FileField(
        "Site icon (favicon)", upload_to="site/", blank=True,
        validators=[FileExtensionValidator(["png", "ico", "svg", "jpg", "jpeg", "webp"])])
    page_title = models.CharField(max_length=120, default="DRX – Dara ClayHrt Dnz | Pilot & PC Rents")
    meta_description = models.CharField(
        max_length=200, default="DRX by Dara ClayHrt Dnz: friendly game pilots and affordable PC rents. Play, grind, enjoy.")
    # hero buttons
    cta_primary = models.CharField("Hero button 1", max_length=30, blank=True, default="DM Us", help_text="Goes to Contact. Leave empty to hide.")
    cta_secondary = models.CharField("Hero button 2", max_length=30, blank=True, default="View Rates", help_text="Goes to PC Rent. Leave empty to hide.")
    # hero layout
    hero_position = models.CharField("Text position", max_length=6, default="right",
                                     choices=[("left", "Left"), ("center", "Center"), ("right", "Right")],
                                     help_text="Where the title block sits on the first screen (computer screens).")
    hero_height = models.CharField("First screen height", max_length=6, default="full",
                                   choices=[("full", "Full screen"), ("tall", "Tall (80%)"), ("short", "Short (60%)")])
    show_crown = models.BooleanField("Show crown", default=True)
    show_mascot = models.BooleanField("Show skull mascot", default=True)
    show_gadgets = models.BooleanField("Show controller & headphones", default=True)
    show_hearts = models.BooleanField("Show floating hearts", default=True)
    # PC Rent table design
    table_bg = models.CharField("Table background", max_length=7, default="#210421", validators=[HEX])
    table_text = models.CharField("Text color", max_length=7, default="#ffffff", validators=[HEX])
    table_line = models.CharField("Row line color", max_length=7, default="#7a687a", validators=[HEX])
    table_stripe_a = models.CharField("Border stripe color 1", max_length=7, default="#d91535", validators=[HEX])
    table_stripe_b = models.CharField("Border stripe color 2", max_length=7, default="#ffffff", validators=[HEX])
    table_title_a = models.CharField("Title color (first words)", max_length=7, default="#e7a6ff", validators=[HEX])
    table_title_b = models.CharField("Title color (last word)", max_length=7, default="#ffd83d", validators=[HEX])
    table_icon = models.FileField(
        "Side icon for all rows (small picture)", upload_to="site/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. Replaces the 💜. A row can have its own picture instead (in its card below).")
    table_icon_size = models.PositiveIntegerField(
        "Icon size (px)", default=32, validators=[MinValueValidator(16), MaxValueValidator(96)])
    table_icon_side = models.CharField("Icon side", max_length=5, default="left",
                                       choices=[("left", "Left of the text"), ("right", "Right of the text")])
    # Pilot Rates card design
    pilot_bg_a = models.CharField("Card background (top)", max_length=7, default="#ffffff", validators=[HEX])
    pilot_bg_b = models.CharField("Card background (bottom)", max_length=7, default="#f1e2ff", validators=[HEX])
    pilot_text = models.CharField("Text color", max_length=7, default="#24083f", validators=[HEX])
    pilot_border = models.CharField("Border color", max_length=7, default="#8b2fd0", validators=[HEX])
    pilot_line = models.CharField("Line between plans", max_length=7, default="#9b4fdc", validators=[HEX])
    pilot_special = models.CharField("Highlight color (plans marked red)", max_length=7, default="#b3122f", validators=[HEX])
    pilot_pill_a = models.CharField("Title pill color (top)", max_length=7, default="#8b2fd0", validators=[HEX])
    pilot_pill_b = models.CharField("Title pill color (bottom)", max_length=7, default="#3d0d73", validators=[HEX])
    pilot_icon = models.FileField(
        "Side icon for all plans (small picture)", upload_to="site/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. Shown beside each plan title. A plan can have its own picture instead (in its card below).")
    pilot_icon_size = models.PositiveIntegerField(
        "Icon size (px)", default=32, validators=[MinValueValidator(16), MaxValueValidator(96)])
    pilot_icon_side = models.CharField("Icon side", max_length=5, default="left",
                                       choices=[("left", "Left of the title"), ("right", "Right of the title")])
    # section titles
    rent_title = models.CharField("PC Rent title", max_length=60, default="DRX PC Rent")
    sale_main = models.CharField("Sale line (leave empty to hide)", max_length=80, blank=True, default="★ 100 php / 24 hrs ★")
    sale_tag = models.CharField("Sale banner (leave empty to hide)", max_length=80, blank=True, default="★ X-MAS SALE ★")
    pilot_title = models.CharField("Pilot Rates title", max_length=60, default="#DRX Pilot Rates")
    pilot_subtitle = models.CharField("Pilot Rates subtitle", max_length=80, blank=True, default="Our Dev / or Yours")
    inquire_title = models.CharField("How to Inquire title", max_length=60, default="How to Inquire ♡")
    why_title = models.CharField("Why Us title", max_length=60, default="Why Choose Us?")
    contact_title = models.CharField("Contact title", max_length=60, default="♛ Contact Us ♡")
    footer_note = models.CharField(max_length=80, default="All rights reserved.")

    class Meta:
        verbose_name_plural = "Site settings"

    def __str__(self):
        return "Website text"

    @property
    def display_name(self):
        """Best name to show where a short name is needed (dashboard title, alt text)."""
        return self.short_name or self.brand_name or "Website"

    @property
    def copyright_name(self):
        return " – ".join(x for x in (self.short_name, self.brand_name) if x)

    @property
    def rent_head(self):
        return self.rent_title.rpartition(" ")[0]

    @property
    def rent_last(self):
        return self.rent_title.rpartition(" ")[2]


SECTION_DEFAULTS = [  # key, menu name
    ("rent", "PC Rent"), ("pilot", "Pilot Rates"), ("inquire", "How to Inquire"),
    ("why", "Why Us"), ("contact", "Contact"),
]


SHAPES = [("normal", "Normal (rectangle)"), ("rounded", "Rounded"), ("circle", "Circle / oval"),
          ("heart", "Heart"), ("hexagon", "Hexagon"), ("diamond", "Diamond")]


class Section(models.Model):
    """One block of the page below the first screen: its order, menu name and visibility."""
    key = models.CharField(max_length=20, unique=True)
    label = models.CharField("Menu name", max_length=30)
    # extra tables added from the dashboard (the five built-in blocks have custom=False)
    custom = models.BooleanField(default=False)
    kind = models.CharField(max_length=10, blank=True, choices=SECTION_DEFAULTS,
                            help_text="Which design a custom table uses. Built-in blocks use their key.")
    title = models.CharField("Table title", max_length=60, blank=True)
    subtitle = models.CharField("Subtitle", max_length=80, blank=True)
    sale_main = models.CharField("Sale line (leave empty to hide)", max_length=80, blank=True)
    sale_tag = models.CharField("Sale banner (leave empty to hide)", max_length=80, blank=True)
    style = models.JSONField(default=dict, blank=True)
    style_icon = models.FileField(
        "Side icon for all rows (small picture)", upload_to="site/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. A row can have its own picture instead (in its card below).")
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField("Show on website", default=True)
    shape = models.CharField("Table shape", max_length=10, default="normal", choices=SHAPES,
                             help_text="Heart, hexagon and diamond cut the corners, so keep the text short or make the table wider. Circle and Heart become taller to keep their shape.")
    # size of the block on the page
    box_width = models.PositiveIntegerField(
        "Table width (px)", default=0, validators=[MaxValueValidator(1400)],
        help_text="Widest the table can be on a computer (300 to 1400). 0 = normal size. Phones always fit the screen.")
    box_pad = models.PositiveIntegerField(
        "Extra space inside, top and bottom (px)", default=0, validators=[MaxValueValidator(120)],
        help_text="Makes the table taller by adding room above and below the content (0 to 120).")
    text_scale = models.PositiveIntegerField(
        "Text size (%)", default=100, validators=[MinValueValidator(50), MaxValueValidator(250)],
        help_text="Makes all the writing in this table bigger or smaller. 100 = normal, 130 = bigger, 80 = smaller (50 to 250).")
    # small pictures in the corners of the block
    corner_tl = models.FileField("Top-left picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    corner_tr = models.FileField("Top-right picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    corner_bl = models.FileField("Bottom-left picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    corner_br = models.FileField("Bottom-right picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    corner_size = models.PositiveIntegerField(
        "Picture size (px)", default=90, validators=[MinValueValidator(24), MaxValueValidator(260)],
        help_text="On small phones the pictures shrink automatically.")
    corner_offset = models.IntegerField(
        "Overlap (px)", default=-10, validators=[MinValueValidator(-100), MaxValueValidator(80)],
        help_text="Negative = sticks out past the corner, positive = moves inside.")
    # small pictures in the middle of each edge (sit on the border line)
    edge_t = models.FileField("Top-middle picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    edge_b = models.FileField("Bottom-middle picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    edge_l = models.FileField("Left-middle picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    edge_r = models.FileField("Right-middle picture", upload_to="corners/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])])
    edge_size = models.PositiveIntegerField(
        "Middle picture size (px)", default=56, validators=[MinValueValidator(24), MaxValueValidator(220)],
        help_text="The middle pictures sit centered on the border line. On small phones they shrink and stick out less.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.label

    @property
    def ts(self):
        return "%g" % (round((self.text_scale or 100) / 100, 2))

    @property
    def tab(self):
        return f"table-{self.pk}"

    @property
    def ukind(self):
        return self.kind or self.key

    @property
    def template(self):
        return f"main/sections/{self.ukind}.html"


class PCRate(models.Model):
    section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.CASCADE, related_name="+", editable=False)
    text = models.CharField("Rate", max_length=60, help_text="e.g. 10 php / hour")
    icon = models.FileField(
        "Side icon (small picture)", upload_to="rates/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. Overrides the icon used for all rows.")
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "PC rate"

    def __str__(self):
        return self.text


class PilotPlan(models.Model):
    section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.CASCADE, related_name="+", editable=False)
    title = models.CharField(max_length=60)
    icon = models.FileField(
        "Side icon (small picture)", upload_to="pilots/", blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif", "svg"])],
        help_text="Optional. Overrides the icon used for all plans.")
    tag = models.CharField("Small tag", max_length=60, blank=True, help_text="e.g. (A.M)")
    details = models.TextField(blank=True, help_text="One line per row")
    prices = models.TextField(blank=True, help_text="One price per line")
    special = models.BooleanField("Highlight (red)", default=False)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def detail_lines(self):
        return [l.rstrip("\r\n") for l in self.details.splitlines() if l.strip()]

    @property
    def price_lines(self):
        return [l.rstrip("\r\n") for l in self.prices.splitlines() if l.strip()]


class Step(models.Model):
    section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.CASCADE, related_name="+", editable=False)
    emoji = models.CharField(max_length=8, default="💬")
    text = models.CharField(max_length=60)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text


class WhyPoint(models.Model):
    section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.CASCADE, related_name="+", editable=False)
    text = models.CharField(max_length=120)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text


class Song(models.Model):
    title = models.CharField(max_length=100)
    artist = models.CharField(max_length=100, blank=True)
    file = models.FileField(
        "Audio file", upload_to="songs/", blank=True,
        validators=[FileExtensionValidator(["mp3", "ogg", "wav", "m4a", "aac", "webm", "opus"])],
        help_text="Up to 4 MB. For bigger songs paste a direct link below instead.")
    url = models.URLField("or direct audio link", blank=True, help_text="e.g. https://.../song.mp3")
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if not self.file and not self.url:
            raise ValidationError("Upload an audio file or paste an audio link.")

    @property
    def src(self):
        return self.file.url if self.file else self.url


class Contact(models.Model):
    section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.CASCADE, related_name="+", editable=False)
    platform = models.CharField(max_length=10, choices=[("facebook", "Facebook"), ("discord", "Discord")])
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=60, blank=True)
    link = models.URLField()
    photo = models.ImageField(upload_to="profiles/", blank=True)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.get_platform_display()}: {self.name}"

    @property
    def initial(self):
        return self.name.strip()[:1]


class StoredFile(models.Model):
    name = models.CharField(max_length=255, unique=True)
    content_type = models.CharField(max_length=100)
    data = models.BinaryField()

    def __str__(self):
        return self.name
