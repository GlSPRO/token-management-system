from decimal import Decimal
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('tokens', '0002_audit'),
    ]

    operations = [
        migrations.AddField(
            model_name='token',
            name='base_price',
            field=models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20),
        ),
        migrations.CreateModel(
            name='DealEmitterLabel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, max_digits=30)),
                ('price_per_token', models.DecimalField(decimal_places=8, max_digits=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('emitter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_labels', to='tokens.issuer')),
                ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_emitters', to='tokens.label')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_emitter_label', to='tokens.token')),
            ],
        ),
        migrations.CreateModel(
            name='DealLabelInvestor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, max_digits=30)),
                ('price_per_token', models.DecimalField(decimal_places=8, max_digits=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_labels', to='tokens.investor')),
                ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_investors', to='tokens.label')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_label_investor', to='tokens.token')),
            ],
        ),
        migrations.CreateModel(
            name='Emission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, max_digits=30)),
                ('price_per_token', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20)),
                ('comment', models.CharField(blank=True, max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('issuer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emissions', to='tokens.issuer')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emissions', to='tokens.token')),
            ],
        ),
        migrations.CreateModel(
            name='Payout',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, max_digits=20)),
                ('percent', models.DecimalField(decimal_places=2, max_digits=5)),
                ('payout_sum', models.DecimalField(decimal_places=2, max_digits=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payouts', to='tokens.investor')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payouts', to='tokens.token')),
            ],
        ),
        migrations.CreateModel(
            name='InvestorBalance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                ('invested_sum', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='balances', to='tokens.investor')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='investor_balances', to='tokens.token')),
            ],
            options={
                'unique_together': {('investor', 'token')},
            },
        ),
        migrations.CreateModel(
            name='LabelBalance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='balances', to='tokens.label')),
                ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='label_balances', to='tokens.token')),
            ],
            options={
                'unique_together': {('label', 'token')},
            },
        ),
    ]
