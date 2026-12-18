from django.db import migrations


def move_corners(apps, schema_editor):
    """Pictures uploaded to the old PC Rent / Pilot Rates corner fields move to the new Section pictures."""
    Site = apps.get_model("main", "SiteSettings")
    Section = apps.get_model("main", "Section")
    site = Site.objects.first()
    if not site:
        return
    for key, prefix in (("rent", "table"), ("pilot", "pilot")):
        sec = Section.objects.filter(key=key).first()
        if not sec:
            continue
        moved = False
        for c in ("tl", "tr", "bl", "br"):
            old = getattr(site, f"{prefix}_corner_{c}")
            if old and not getattr(sec, f"corner_{c}"):  # never overwrite a picture already set on the section
                setattr(sec, f"corner_{c}", old.name)
                moved = True
        if moved:
            size = getattr(site, f"{prefix}_corner_size") or 64
            sec.corner_size = size
            sec.corner_offset = -round(size * 0.3)  # same overlap the old tables had
            sec.save()


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0013_edges"),
    ]

    operations = [
        migrations.RunPython(move_corners, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='sitesettings',
            name='pilot_corner_bl',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='pilot_corner_br',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='pilot_corner_size',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='pilot_corner_tl',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='pilot_corner_tr',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='table_corner_bl',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='table_corner_br',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='table_corner_size',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='table_corner_tl',
        ),
        migrations.RemoveField(
            model_name='sitesettings',
            name='table_corner_tr',
        ),
    ]
