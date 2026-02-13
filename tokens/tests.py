import json
from django.test import TestCase
from decimal import Decimal
from io import BytesIO
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import (
    Issuer,
    Token,
    Label,
    Investor,
    Holding,
    UserProfile,
    DividendSchedule,
    DividendPayout,
)


class AdminBackupRestoreTests(TestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
        )
        self.client.force_login(self.superuser)

    def test_backup_restore_admin_page_available(self):
        res = self.client.get('/admin/maintenance/backup-restore/')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Backup and restore')

    def test_backup_download_from_admin_page(self):
        res = self.client.post('/admin/maintenance/backup-restore/', {'action': 'backup'})
        self.assertEqual(res.status_code, 200)
        self.assertIn('application/json', res['Content-Type'])
        self.assertIn('attachment; filename="backup_', res['Content-Disposition'])

    def test_audit_log_admin_page_available(self):
        res = self.client.get('/admin/maintenance/audit-log/')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Audit log')
        self.assertNotContains(res, 'Cannot read audit log')


class APIRoleTests(TestCase):
    def setUp(self):
        # create domain objects
        self.issuer = Issuer.objects.create(name='ACME', cash_balance=Decimal('0'))
        self.label = Label.objects.create(name='LabelCo', cash_balance=Decimal('10000'))
        self.investor = Investor.objects.create(name='Alice', cash_balance=Decimal('5000'))
        self.token = Token.objects.create(issuer=self.issuer, name='TestToken', symbol='TT', max_supply=Decimal('1000000'), price=Decimal('10'))
        self.label.primary_token = self.token
        self.label.save(update_fields=['primary_token'])

        # create users and profiles
        self.issuer_user = User.objects.create_user('issuer1', password='pass')
        self.label_user = User.objects.create_user('label1', password='pass')
        self.investor_user = User.objects.create_user('investor1', password='pass')

        UserProfile.objects.create(user=self.issuer_user, role=UserProfile.ROLE_ISSUER, issuer=self.issuer)
        UserProfile.objects.create(user=self.label_user, role=UserProfile.ROLE_LABEL, label=self.label)
        UserProfile.objects.create(user=self.investor_user, role=UserProfile.ROLE_INVESTOR, investor=self.investor)

        # API clients
        self.issuer_client = APIClient()
        self.label_client = APIClient()
        self.investor_client = APIClient()

        # obtain tokens
        def auth_client(user, client):
            refresh = RefreshToken.for_user(user)
            client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        auth_client(self.issuer_user, self.issuer_client)
        auth_client(self.label_user, self.label_client)
        auth_client(self.investor_user, self.investor_client)

    def test_end_to_end_flow(self):
        # issuer sells 200 tokens to label via API
        res = self.issuer_client.post(f'/api/issuers/{self.issuer.id}/sell_to_label/', {
            'token_id': self.token.id,
            'label_id': self.label.id,
            'quantity': '200',
            'price_per_unit': '10'
        }, format='json')
        self.assertEqual(res.status_code, 200)

        # label sells 50 to investor via API
        res2 = self.label_client.post(f'/api/labels/{self.label.id}/sell_to_investor/', {
            'token_id': self.token.id,
            'investor_id': self.investor.id,
            'quantity': '50',
            'price_per_unit': '20'
        }, format='json')
        self.assertEqual(res2.status_code, 200)

        # investor portfolio
        res3 = self.investor_client.get(f'/api/investors/{self.investor.id}/portfolio/')
        self.assertEqual(res3.status_code, 200)
        data = res3.json()
        self.assertIn('portfolio_value', data)

    def test_user_preferences_flow(self):
        payload = {
            'theme': 'dark',
            'date_format': 'YYYY-MM-DD',
            'time_format': '12h',
            'number_format': '1,234.56',
            'page_size': 40,
            'default_currency': 'EUR',
            'hotkeys': {'refresh': 'Ctrl+R'},
            'saved_filters': {'token': self.token.id},
        }
        res = self.investor_client.post('/api/user-preferences/', payload, format='json')
        self.assertEqual(res.status_code, 201)
        pref_id = res.data['id']
        res_get = self.investor_client.get('/api/user-preferences/')
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.data['results'][0]['id'], pref_id)

    def test_token_order_creation(self):
        payload = {
            'token': self.token.id,
            'label': self.label.id,
            'investor': self.investor.id,
            'order_type': 'INVESTOR_PURCHASE',
            'status': 'NEW',
            'quantity': '5',
            'price_per_unit': '12',
        }
        res = self.investor_client.post('/api/orders/', payload, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['order_type'], 'INVESTOR_PURCHASE')

    def test_dividend_schedule_execute_endpoint(self):
        Holding.objects.create(token=self.token, investor=self.investor, quantity=Decimal('10'))
        self.token.price = Decimal('10')
        self.token.save(update_fields=['price'])
        schedule = DividendSchedule.objects.create(
            token=self.token,
            percentage=Decimal('10'),
            scheduled_for=timezone.now(),
            created_by=self.issuer_user,
        )
        res = self.issuer_client.post(f'/api/dividend-schedules/{schedule.id}/execute/')
        self.assertEqual(res.status_code, 200)
        schedule.refresh_from_db()
        self.assertEqual(schedule.status, DividendSchedule.STATUS_EXECUTED)
        payout_exists = DividendPayout.objects.filter(schedule=schedule, investor=self.investor).exists()
        self.assertTrue(payout_exists)

    def test_landing_page_available(self):
        res = self.client.get('/')
        self.assertContains(res, 'TOCKENS', status_code=200)

    def test_top_labels_page_sorts_by_scores(self):
        self.label.popularity_score = Decimal('9.5')
        self.label.profitability_score = Decimal('8.1')
        self.label.save()
        label2 = Label.objects.create(name='Beta', cash_balance=Decimal('2000'), popularity_score=Decimal('5'), profitability_score=Decimal('9'))
        res = self.client.get('/labels/top/')
        self.assertEqual(res.status_code, 200)
        labels = list(res.context['labels'])
        self.assertEqual(labels[0].name, 'LabelCo')
        self.assertIn('LabelCo', res.content.decode('utf-8'))

    def test_investor_portal_requires_login(self):
        res = self.client.get('/investor/portal/')
        self.assertEqual(res.status_code, 302)

    def test_investor_portal_for_investor_user(self):
        self.client.force_login(self.investor_user)
        res = self.client.get('/investor/portal/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('investor-logout', res.content.decode('utf-8'))

    def test_investor_withdraw_endpoint(self):
        self.client.force_login(self.investor_user)
        self.investor.cash_balance = Decimal('1000')
        self.investor.save()
        payload = json.dumps({'amount': '100'})
        res = self.client.post('/api/investor/withdraw/', payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)

    def test_issuer_portal_requires_login(self):
        res = self.client.get('/issuer/portal/')
        self.assertEqual(res.status_code, 302)

    def test_issuer_portal_access(self):
        self.client.force_login(self.issuer_user)
        res = self.client.get('/issuer/portal/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('btn-logout', res.content.decode('utf-8'))

    def test_rbac_label_cannot_access_issuer_base_index(self):
        res = self.label_client.get('/api/emitter/base_index/')
        self.assertIn(res.status_code, (403, 404))

    def test_investor_roi_period_and_csv_export(self):
        # create payout in range
        from .models import Payout
        Payout.objects.create(
            token=self.token,
            investor=self.investor,
            amount=Decimal('10'),
            percent=Decimal('5'),
            payout_sum=Decimal('10'),
        )
        res = self.investor_client.get('/api/investor/roi/?date_from=2000-01-01&date_to=2100-01-01')
        self.assertEqual(res.status_code, 200)
        self.assertIn('roi', res.json())

        csv_res = self.investor_client.get('/api/investor/roi/?export=csv')
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn('text/csv', csv_res['Content-Type'])

    def test_label_index_csv_export(self):
        # create at least one sale to have index points
        self.issuer_client.post(
            f'/api/issuers/{self.issuer.id}/sell_to_label/',
            {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '50', 'price_per_unit': '10'},
            format='json'
        )
        self.label_client.post(
            f'/api/labels/{self.label.id}/sell_to_investor/',
            {'token_id': self.token.id, 'investor_id': self.investor.id, 'quantity': '10', 'price_per_unit': '12'},
            format='json'
        )
        res = self.label_client.get('/api/label/index/?export=csv')
        self.assertEqual(res.status_code, 200)
        self.assertIn('text/csv', res['Content-Type'])

    def test_label_deals_import_export_integration(self):
        # issuer -> label to create inventory for label import operation
        self.issuer_client.post(
            f'/api/issuers/{self.issuer.id}/sell_to_label/',
            {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '100', 'price_per_unit': '10'},
            format='json'
        )

        csv_content = "token_id,investor_id,amount,price_per_token\n{},{},{},{}\n".format(
            self.token.id, self.investor.id, '5', '11'
        )
        upload = SimpleUploadedFile('import.csv', csv_content.encode('utf-8'), content_type='text/csv')
        import_res = self.label_client.post('/api/label/deals/import/', {'file': upload}, format='multipart')
        self.assertEqual(import_res.status_code, 200)
        self.assertGreaterEqual(import_res.json().get('imported', 0), 1)

        export_res = self.label_client.get('/api/label/deals/export/')
        self.assertEqual(export_res.status_code, 200)
        self.assertIn('text/csv', export_res['Content-Type'])

    def test_sql_injection_like_payload_is_handled(self):
        # endpoint expects decimal amount; injection-like string must fail gracefully
        self.client.force_login(self.investor_user)
        payload = json.dumps({'amount': "1; DROP TABLE tokens_token;--"})
        res = self.client.post('/api/investor/withdraw/', payload, content_type='application/json')
        self.assertIn(res.status_code, (400, 422))
        # ensure token table still queryable
        self.assertTrue(Token.objects.filter(id=self.token.id).exists())

    def test_payment_reference_is_masked_in_orders_api(self):
        payload = {
            'token': self.token.id,
            'label': self.label.id,
            'investor': self.investor.id,
            'order_type': 'INVESTOR_PURCHASE',
            'status': 'NEW',
            'quantity': '3',
            'price_per_unit': '15',
            'payment_reference': 'CARD-1234567890',
        }
        create_res = self.investor_client.post('/api/orders/', payload, format='json')
        self.assertEqual(create_res.status_code, 201)
        list_res = self.investor_client.get('/api/orders/')
        self.assertEqual(list_res.status_code, 200)
        results = list_res.json().get('results', [])
        self.assertTrue(results)
        self.assertNotEqual(results[0].get('payment_reference'), 'CARD-1234567890')

    def test_emitter_base_index_csv_export(self):
        self.issuer_client.post(
            f'/api/issuers/{self.issuer.id}/sell_to_label/',
            {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '30', 'price_per_unit': '10'},
            format='json'
        )
        res = self.issuer_client.get('/api/emitter/base_index/?date_from=2000-01-01&date_to=2100-01-01&export=csv')
        self.assertEqual(res.status_code, 200)
        self.assertIn('text/csv', res['Content-Type'])

    def test_investor_sees_label_token_display_name(self):
        self.label.token_display_name = 'Мой токен лейбла'
        self.label.save(update_fields=['token_display_name'])
        self.client.force_login(self.investor_user)
        res = self.client.get(f'/api/investor/labels/{self.label.id}/tokens/')
        self.assertEqual(res.status_code, 200)
        tokens = res.json().get('tokens', [])
        self.assertTrue(tokens)
        self.assertEqual(tokens[0]['name'], 'Мой токен лейбла')

    def test_sell_to_investor_rejects_when_investor_has_no_funds(self):
        self.issuer_client.post(
            f'/api/issuers/{self.issuer.id}/sell_to_label/',
            {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '20', 'price_per_unit': '10'},
            format='json'
        )
        self.investor.cash_balance = Decimal('0')
        self.investor.save(update_fields=['cash_balance'])
        before_qty = Holding.objects.get(token=self.token, label=self.label).quantity
        res = self.label_client.post(
            f'/api/labels/{self.label.id}/sell_to_investor/',
            {'token_id': self.token.id, 'investor_id': self.investor.id, 'quantity': '5', 'price_per_unit': '12'},
            format='json'
        )
        self.assertEqual(res.status_code, 400)
        after_qty = Holding.objects.get(token=self.token, label=self.label).quantity
        self.assertEqual(before_qty, after_qty)
