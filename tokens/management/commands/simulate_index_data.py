from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = 'Generate deterministic market activity to populate index charts'

    def handle(self, *args, **options):
        from tokens.models import (
            Holding,
            Investor,
            Issuer,
            Label,
            Token,
            TokenOrder,
            Transaction,
            UserProfile,
        )

        self.stdout.write(self.style.MIGRATE_HEADING('Creating simulated market data'))
        now = timezone.now()

        issuer, _ = Issuer.objects.get_or_create(
            name='Demo Emitter',
            defaults={'cash_balance': Decimal('500000.00')},
        )

        token, _ = Token.objects.get_or_create(
            issuer=issuer,
            symbol='DEM',
            defaults={
                'name': 'Demo Music Token',
                'price': Decimal('10.00'),
                'max_supply': Decimal('1000000'),
            },
        )
        token.price = Decimal('10.00')
        token.total_minted = Decimal('0')
        token.save(update_fields=['price', 'total_minted'])

        labels = []
        for name in ['Nebula Music', 'Aurora Sounds', 'Pulse Records']:
            label, _ = Label.objects.get_or_create(
                name=name,
                defaults={'cash_balance': Decimal('150000.00'), 'sales_limit': Decimal('250000.00')},
            )
            label.cash_balance = Decimal('150000.00')
            label.save(update_fields=['cash_balance'])
            labels.append(label)

        investors = []
        for name in ['Ivan Investor', 'Mia Collector', 'Liam Trader']:
            investor, _ = Investor.objects.get_or_create(
                name=name,
                defaults={'cash_balance': Decimal('80000.00')},
            )
            investor.cash_balance = Decimal('80000.00')
            investor.save(update_fields=['cash_balance'])
            investors.append(investor)

        def ensure_profile(username, role, issuer_obj=None, label_obj=None, investor_obj=None):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@example.com'},
            )
            if created:
                user.set_password('demo12345')
                user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': role})
            profile.role = role
            profile.issuer = issuer_obj
            profile.label = label_obj
            profile.investor = investor_obj
            profile.save()
            return user

        issuer_user = ensure_profile('demo_issuer', UserProfile.ROLE_ISSUER, issuer_obj=issuer)
        for idx, label in enumerate(labels, start=1):
            ensure_profile(f'label_{idx}', UserProfile.ROLE_LABEL, label_obj=label)
        for idx, investor in enumerate(investors, start=1):
            ensure_profile(f'investor_{idx}', UserProfile.ROLE_INVESTOR, investor_obj=investor)

        Holding.objects.filter(token=token).delete()
        Transaction.objects.filter(token=token).delete()
        TokenOrder.objects.filter(token=token).delete()

        issuer.cash_balance = Decimal('500000.00')
        issuer.save(update_fields=['cash_balance'])

        issue_scenarios = [
            {'label': labels[0], 'hours': 96, 'quantity': Decimal('1500'), 'price': Decimal('9.5')},
            {'label': labels[1], 'hours': 72, 'quantity': Decimal('2000'), 'price': Decimal('10.0')},
            {'label': labels[2], 'hours': 48, 'quantity': Decimal('1800'), 'price': Decimal('11.2')},
            {'label': labels[0], 'hours': 36, 'quantity': Decimal('1200'), 'price': Decimal('11.0')},
            {'label': labels[1], 'hours': 24, 'quantity': Decimal('1000'), 'price': Decimal('12.4')},
            {'label': labels[2], 'hours': 12, 'quantity': Decimal('900'), 'price': Decimal('13.2')},
        ]

        for entry in issue_scenarios:
            timestamp = now - timezone.timedelta(hours=entry['hours'])
            issuer.sell_to_label(token, entry['label'], quantity=entry['quantity'], price_per_unit=entry['price'])
            tx = Transaction.objects.filter(token=token, tx_type=Transaction.TYPE_ISSUE).order_by('-id').first()
            Transaction.objects.filter(pk=tx.pk).update(created_at=timestamp)
            order = TokenOrder.objects.create(
                token=token,
                issuer=issuer,
                label=entry['label'],
                order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                status=TokenOrder.STATUS_FILLED,
                quantity=entry['quantity'],
                price_per_unit=entry['price'],
                created_by=issuer_user,
                processed_at=timestamp,
            )
            TokenOrder.objects.filter(pk=order.pk).update(created_at=timestamp, processed_at=timestamp)

        sale_scenarios = [
            {'label': labels[0], 'investor': investors[0], 'hours': 90, 'quantity': Decimal('200'), 'price': Decimal('10.2')},
            {'label': labels[1], 'investor': investors[1], 'hours': 60, 'quantity': Decimal('300'), 'price': Decimal('11.8')},
            {'label': labels[2], 'investor': investors[2], 'hours': 30, 'quantity': Decimal('180'), 'price': Decimal('12.9')},
            {'label': labels[0], 'investor': investors[1], 'hours': 18, 'quantity': Decimal('160'), 'price': Decimal('13.5')},
            {'label': labels[1], 'investor': investors[2], 'hours': 8, 'quantity': Decimal('140'), 'price': Decimal('14.1')},
        ]

        for entry in sale_scenarios:
            timestamp = now - timezone.timedelta(hours=entry['hours'])
            entry['label'].sell_to_investor(token, entry['investor'], quantity=entry['quantity'], price_per_unit=entry['price'])
            tx = Transaction.objects.filter(token=token, tx_type=Transaction.TYPE_LABEL_TO_INVESTOR).order_by('-id').first()
            if tx:
                Transaction.objects.filter(pk=tx.pk).update(created_at=timestamp)

        self.stdout.write(self.style.SUCCESS('Demo market history ready. Login demo_issuer / demo12345'))
