from django.db import migrations

SECTIONS = [("rent", "PC Rent"), ("pilot", "Pilot Rates"), ("inquire", "How to Inquire"),
            ("why", "Why Us"), ("contact", "Contact")]


def seed(apps, schema_editor):
    Section = apps.get_model("main", "Section")
    for n, (key, label) in enumerate(SECTIONS, 1):
        Section.objects.get_or_create(key=key, defaults={"label": label, "order": n * 10})


class Migration(migrations.Migration):
    dependencies = [("main", "0007_layout")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
