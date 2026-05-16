from django.db import migrations


CANONICAL_ROLES = ["ADMIN", "SECRETAIRE", "MEDECIN", "PATIENT"]


def consolidate_roles(apps, schema_editor):
    Role = apps.get_model("legacy_app", "Role")

    for canonical in CANONICAL_ROLES:
        roles = list(Role.objects.filter(libelle__iexact=canonical).order_by("id"))
        if not roles:
            Role.objects.create(libelle=canonical, privileges="")
            continue

        keeper = roles[0]
        if keeper.libelle != canonical:
            keeper.libelle = canonical
            keeper.save(update_fields=["libelle"])

        for duplicate in roles[1:]:
            schema_editor.execute(
                "UPDATE utilisateur SET role_id = %s WHERE role_id = %s",
                [keeper.pk, duplicate.pk],
            )
            duplicate.delete()


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("legacy_app", "0004_ensure_rdv_and_canonical_roles"),
    ]

    operations = [
        migrations.RunPython(consolidate_roles, reverse_noop),
    ]
