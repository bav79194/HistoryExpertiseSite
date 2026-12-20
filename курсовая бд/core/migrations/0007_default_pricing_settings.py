from django.db import migrations


def create_settings(apps, schema_editor):
    settings = apps.get_model('core', 'PricingSettings')
    if not settings.objects.exists():
        settings.objects.create()


class Migration(migrations.Migration):
    dependencies = [('core', '0006_pricingsettings')]
    operations = [migrations.RunPython(create_settings, migrations.RunPython.noop)]
