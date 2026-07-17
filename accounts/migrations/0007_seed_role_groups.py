from django.db import migrations

# Valores fixos (não importar accounts.roles.Roles): migrations não devem
# depender de código que pode mudar no futuro.
ROLE_NAMES = ['admin', 'activeUser', 'cliente']


def seed_role_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    for name in ROLE_NAMES:
        Group.objects.get_or_create(name=name)


def unseed_role_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=ROLE_NAMES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0006_company_created_at_company_email_company_and_more'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(seed_role_groups, unseed_role_groups),
    ]
