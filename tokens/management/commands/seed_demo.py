from django.core.management.base import BaseCommand
from decimal import Decimal

class Command(BaseCommand):
    help = 'Seed demo data for tokens app'

    def handle(self, *args, **options):
        from tokens.models import Issuer, Token, Label, Investor

        self.stdout.write('Seeding demo data...')
        issuer, _ = Issuer.objects.get_or_create(name='Acme Corp', defaults={'cash_balance': Decimal('100000.00')})
        label, _ = Label.objects.get_or_create(name='Main Label', defaults={'cash_balance': Decimal('50000.00')})
        investor1, _ = Investor.objects.get_or_create(name='Ivan Investor', defaults={'cash_balance': Decimal('10000.00')})
        investor2, _ = Investor.objects.get_or_create(name='Olga Investor', defaults={'cash_balance': Decimal('15000.00')})

        t1, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM', defaults={'name': 'Acme Token', 'price': Decimal('1.50'), 'max_supply': Decimal('1000000')})
        t2, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM-P', defaults={'name': 'Acme Preferred', 'price': Decimal('10.00'), 'max_supply': Decimal('500000')})

        # Issue some tokens to label via Issuer.sell_to_label
        try:
            issuer.sell_to_label(t1, label, quantity='1000', price_per_unit='1.00')
        except Exception as e:
            self.stderr.write('Issue t1: %s' % e)
        try:
            issuer.sell_to_label(t2, label, quantity='200', price_per_unit='8.00')
        except Exception as e:
            self.stderr.write('Issue t2: %s' % e)

        # Label sells to investors
        try:
            label.sell_to_investor(t1, investor1, quantity='100', price_per_unit='1.20')
        except Exception as e:
            self.stderr.write('Label->Investor1: %s' % e)
        try:
            label.sell_to_investor(t2, investor2, quantity='20', price_per_unit='9.00')
        except Exception as e:
            self.stderr.write('Label->Investor2: %s' % e)

        self.stdout.write('Seed complete.')
