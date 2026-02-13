from django.db import migrations

def enforce_single_issuer(apps, schema_editor):
    Issuer = apps.get_model('tokens', 'Issuer')
    Token = apps.get_model('tokens', 'Token')
    Emission = apps.get_model('tokens', 'Emission')
    DealEmitterLabel = apps.get_model('tokens', 'DealEmitterLabel')
    UserProfile = apps.get_model('tokens', 'UserProfile')
    TokenOrder = apps.get_model('tokens', 'TokenOrder')
    Announcement = apps.get_model('tokens', 'Announcement')
    TokenCreationRequest = apps.get_model('tokens', 'TokenCreationRequest')

    issuers = Issuer.objects.order_by('id')
    if not issuers.exists():
        Issuer.objects.create(name='Primary Issuer')
        return

    primary = issuers.first()
    for issuer in issuers.exclude(pk=primary.pk):
        Token.objects.filter(issuer=issuer).update(issuer=primary)
        Emission.objects.filter(issuer=issuer).update(issuer=primary)
        DealEmitterLabel.objects.filter(emitter=issuer).update(emitter=primary)
        UserProfile.objects.filter(issuer=issuer).update(issuer=primary)
        TokenOrder.objects.filter(issuer=issuer).update(issuer=primary)
        Announcement.objects.filter(issuer=issuer).update(issuer=primary)
        TokenCreationRequest.objects.filter(issuer=issuer).update(issuer=primary)
    Issuer.objects.exclude(pk=primary.pk).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('tokens', '0012_label_primary_token'),
    ]

    operations = [
        migrations.RunPython(enforce_single_issuer, migrations.RunPython.noop),
    ]
