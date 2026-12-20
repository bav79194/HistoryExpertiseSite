from django.db import migrations


def seed_work_catalog(apps, schema_editor):
    WorkType = apps.get_model('core', 'WorkType')
    AreaType = apps.get_model('core', 'AreaType')

    work_types = [
        ('Археологические разведки', 'survey'),
        ('Подготовка раздела проекта по сохранению объекта культурного наследия', 'heritage_project'),
        ('Археологические раскопки', 'excavations'),
    ]
    for name, code in work_types:
        WorkType.objects.get_or_create(
            code=code,
            defaults={'name': name, 'price_multiplier': '1.0000'},
        )
    AreaType.objects.get_or_create(
        name='Участок под хозяйственное освоение',
        defaults={'price_multiplier': '1.0000'},
    )


class Migration(migrations.Migration):
    dependencies = [('core', '0009_seed_site_content')]
    operations = [migrations.RunPython(seed_work_catalog, migrations.RunPython.noop)]
