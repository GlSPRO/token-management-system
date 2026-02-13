from django.db import connection, models, transaction
from django.contrib.auth.models import User
from decimal import Decimal
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


def _use_postgres_routines():
    return connection.vendor == 'postgresql'


def _call_issue_tokens_sp(issuer_id, token_id, label_id, quantity, price_per_unit):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT sp_issue_tokens(%s,%s,%s,%s,%s)",
            [issuer_id, token_id, label_id, quantity, price_per_unit],
        )


def _call_label_sell_sp(label_id, token_id, investor_id, quantity, price_per_unit):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT sp_label_sell_tokens(%s,%s,%s,%s,%s)",
            [label_id, token_id, investor_id, quantity, price_per_unit],
        )


def _call_run_dividend_sp(schedule_id):
    with connection.cursor() as cursor:
        cursor.execute("SELECT sp_run_dividend_schedule(%s)", [schedule_id])


class Issuer(models.Model):
    name = models.CharField(max_length=200)
    cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"Issuer: {self.name}"

    def sell_to_label(self, token, label, quantity, price_per_unit):
        """Mint and sell `quantity` tokens to a label at `price_per_unit`.
        This increases token.total_minted and transfers funds.
        """
        if not label.primary_token:
            raise ValueError('Лейблу не назначен основной токен')
        if label.primary_token_id != token.id:
            raise ValueError('Лейбл может работать только со своим основным токеном')
        quantity = Decimal(quantity)
        total = Decimal(price_per_unit) * quantity

        if _use_postgres_routines():
            _call_issue_tokens_sp(self.id, token.id, label.id, quantity, price_per_unit)
            token.refresh_from_db()
            label.refresh_from_db()
            self.refresh_from_db()
            return

        if label.cash_balance < total:
            raise ValueError('Label has insufficient funds')
        if token.max_supply is not None and token.total_minted + quantity > token.max_supply:
            raise ValueError('Exceeds token max supply')

        with transaction.atomic():
            token.total_minted += quantity
            token.save()

            label.cash_balance -= total
            label.save()

            self.cash_balance += total
            self.save()

            holding, _ = Holding.objects.get_or_create(token=token, label=label, defaults={'quantity': Decimal('0')})
            holding.quantity += quantity
            holding.save()

            Transaction.objects.create(
                token=token,
                tx_type=Transaction.TYPE_ISSUE,
                quantity=quantity,
                price_per_unit=price_per_unit,
                from_name=self.name,
                to_name=label.name,
            )


class Token(models.Model):
    issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='tokens')
    name = models.CharField(max_length=200)
    symbol = models.CharField(max_length=20)

    max_supply = models.DecimalField(max_digits=30, decimal_places=8, null=True, blank=True)
    total_minted = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))

    # current market reference price (not authoritative)
    price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    base_price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.symbol})"

    @property
    def available_supply(self):
        if self.max_supply is None:
            return None
        return self.max_supply - self.total_minted


class Emission(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='emissions')
    issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='emissions')
    amount = models.DecimalField(max_digits=30, decimal_places=8)
    price_per_token = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    comment = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Emission {self.token.symbol} {self.amount}"


class DealEmitterLabel(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='deals_emitter_label')
    emitter = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='deals_with_labels')
    label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='deals_with_emitters')
    amount = models.DecimalField(max_digits=30, decimal_places=8)
    price_per_token = models.DecimalField(max_digits=20, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.token.symbol} {self.amount} -> {self.label.name}"


class DealLabelInvestor(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='deals_label_investor')
    label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='deals_with_investors')
    investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='deals_with_labels')
    amount = models.DecimalField(max_digits=30, decimal_places=8)
    price_per_token = models.DecimalField(max_digits=20, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.label.name} -> {self.investor.name} {self.token.symbol}"


class LabelBalance(models.Model):
    label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='balances')
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='label_balances')
    amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('label', 'token')

    def __str__(self):
        return f"{self.label.name} {self.token.symbol}: {self.amount}"


class InvestorBalance(models.Model):
    investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='balances')
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='investor_balances')
    amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    invested_sum = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('investor', 'token')

    def __str__(self):
        return f"{self.investor.name} {self.token.symbol}: {self.amount}"


class Payout(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='payouts')
    investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='payouts')
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    percent = models.DecimalField(max_digits=5, decimal_places=2)
    payout_sum = models.DecimalField(max_digits=20, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payout {self.token.symbol} -> {self.investor.name}"


class Label(models.Model):
    name = models.CharField(max_length=200)
    token_display_name = models.CharField(max_length=200, blank=True, help_text='Имя токена, отображаемое инвестору')
    cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
    avatar_url = models.URLField(blank=True)
    popularity_score = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    profitability_score = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    sales_limit = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
    primary_token = models.ForeignKey(
        'Token',
        on_delete=models.PROTECT,
        related_name='assigned_labels',
        null=True,
        blank=True,
        help_text='Основной токен, с которым работает лейбл',
    )
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Label: {self.name}"

    def sell_to_investor(self, token, investor, quantity, price_per_unit):
        if not self.primary_token:
            raise ValueError('Лейблу не назначен основной токен')
        if token.id != self.primary_token_id:
            raise ValueError('Лейбл может работать только со своим основным токеном')
        quantity = Decimal(quantity)
        total = Decimal(price_per_unit) * quantity

        if _use_postgres_routines():
            _call_label_sell_sp(self.id, token.id, investor.id, quantity, price_per_unit)
            investor.refresh_from_db()
            self.refresh_from_db()
            return

        holding = Holding.objects.filter(token=token, label=self).first()
        if not holding or holding.quantity < quantity:
            raise ValueError('Label does not have enough tokens')
        if investor.cash_balance < total:
            raise ValueError('Investor has insufficient funds')

        with transaction.atomic():
            holding.quantity -= quantity
            holding.save()

            investor.cash_balance -= total
            investor.save()

            self.cash_balance += total
            self.save()

            inv_holding, _ = Holding.objects.get_or_create(token=token, investor=investor, defaults={'quantity': Decimal('0')})
            inv_holding.quantity += quantity
            inv_holding.save()

            Transaction.objects.create(
                token=token,
                tx_type=Transaction.TYPE_LABEL_TO_INVESTOR,
                quantity=quantity,
                price_per_unit=price_per_unit,
                from_name=self.name,
                to_name=investor.name,
            )


class Investor(models.Model):
    name = models.CharField(max_length=200)
    cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"Investor: {self.name}"

    def portfolio_value(self):
        # Sum of current token price * quantity
        holdings = Holding.objects.filter(investor=self)
        total = Decimal('0')
        for h in holdings.select_related('token'):
            price = h.token.price or Decimal('0')
            total += price * h.quantity
        return total


class Holding(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE)
    label = models.ForeignKey(Label, on_delete=models.CASCADE, null=True, blank=True)
    investor = models.ForeignKey(Investor, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))

    class Meta:
        unique_together = (('token', 'label'), ('token', 'investor'))

    def __str__(self):
        owner = self.label or self.investor
        return f"Holding {self.quantity} {self.token.symbol} owned by {owner}"


class Transaction(models.Model):
    TYPE_ISSUE = 'ISSUE'
    TYPE_LABEL_TO_INVESTOR = 'LABEL_TO_INVESTOR'
    TYPE_CHOICES = [
        (TYPE_ISSUE, 'Issue'),
        (TYPE_LABEL_TO_INVESTOR, 'Label to Investor'),
    ]

    token = models.ForeignKey(Token, on_delete=models.CASCADE)
    tx_type = models.CharField(max_length=40, choices=TYPE_CHOICES)
    quantity = models.DecimalField(max_digits=30, decimal_places=8)
    price_per_unit = models.DecimalField(max_digits=20, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)

    from_name = models.CharField(max_length=200, null=True, blank=True)
    to_name = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"{self.tx_type} {self.quantity} {self.token.symbol} @ {self.price_per_unit}"


class PriceHistory(models.Model):
    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='price_history')
    price = models.DecimalField(max_digits=20, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.token.symbol} {self.price} @ {self.created_at}"


class UserProfile(models.Model):
    ROLE_ISSUER = 'issuer'
    ROLE_LABEL = 'label'
    ROLE_INVESTOR = 'investor'
    ROLE_CHOICES = [
        (ROLE_ISSUER, 'Issuer'),
        (ROLE_LABEL, 'Label'),
        (ROLE_INVESTOR, 'Investor'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    issuer = models.ForeignKey(Issuer, on_delete=models.SET_NULL, null=True, blank=True)
    label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True)
    investor = models.ForeignKey(Investor, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Profile {self.user.username} ({self.role})"


class UserPreference(models.Model):
    """Персональные настройки интерфейса и поведения клиента."""

    THEME_LIGHT = 'light'
    THEME_DARK = 'dark'

    DATE_FMT_CHOICES = [
        ('DD.MM.YYYY', 'DD.MM.YYYY'),
        ('YYYY-MM-DD', 'YYYY-MM-DD'),
    ]
    TIME_FMT_CHOICES = [
        ('24h', '24-hour (23:59)'),
        ('12h', '12-hour (11:59 PM)'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    theme = models.CharField(max_length=20, default=THEME_LIGHT)
    date_format = models.CharField(max_length=20, choices=DATE_FMT_CHOICES, default='DD.MM.YYYY')
    time_format = models.CharField(max_length=10, choices=TIME_FMT_CHOICES, default='24h')
    number_format = models.CharField(max_length=20, default='1 234,56')
    page_size = models.PositiveIntegerField(default=20, validators=[MinValueValidator(5), MaxValueValidator(200)])
    default_currency = models.CharField(max_length=10, default='USD')
    telegram_chat_id = models.CharField(max_length=32, blank=True, default='')
    hotkeys = models.JSONField(default=dict, blank=True)
    saved_filters = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Preferences for {self.user.username}"


class TokenOrder(models.Model):
    """Заявка на операции с токенами (лейбл ↔ эмитент, инвестор ↔ лейбл)."""

    TYPE_LABEL_PURCHASE = 'LABEL_PURCHASE'
    TYPE_INVESTOR_PURCHASE = 'INVESTOR_PURCHASE'
    TYPE_INVESTOR_SELL = 'INVESTOR_SELL'
    TYPE_CHOICES = [
        (TYPE_LABEL_PURCHASE, 'Label purchase from issuer'),
        (TYPE_INVESTOR_PURCHASE, 'Investor purchase from label'),
        (TYPE_INVESTOR_SELL, 'Investor sell back to label'),
    ]

    STATUS_NEW = 'NEW'
    STATUS_APPROVED = 'APPROVED'
    STATUS_WAIT_PAYMENT = 'WAIT_PAYMENT'
    STATUS_REJECTED = 'REJECTED'
    STATUS_FILLED = 'FILLED'
    STATUS_CHOICES = [
        (STATUS_NEW, 'New'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_WAIT_PAYMENT, 'Waiting payment'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_FILLED, 'Filled'),
    ]

    PAYMENT_SBP = 'sbp'
    PAYMENT_CARD = 'card'
    PAYMENT_OTHER = 'other'
    PAYMENT_METHOD_CHOICES = [
        (PAYMENT_SBP, 'СБП'),
        (PAYMENT_CARD, 'Банковская карта'),
        (PAYMENT_OTHER, 'Другие'),
    ]

    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='orders')
    issuer = models.ForeignKey(Issuer, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    investor = models.ForeignKey(Investor, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    order_type = models.CharField(max_length=32, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    quantity = models.DecimalField(max_digits=30, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
    price_per_unit = models.DecimalField(max_digits=20, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_orders')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    reserved_amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    investment_amount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    investment_term_days = models.PositiveIntegerField(null=True, blank=True)
    payment_method = models.CharField(max_length=16, choices=PAYMENT_METHOD_CHOICES, blank=True)
    payment_reference = models.CharField(max_length=255, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['token', 'order_type']),
            models.Index(fields=['status']),
        ]

    def clean(self):
        if self.order_type == self.TYPE_LABEL_PURCHASE and not (self.issuer and self.label):
            raise ValueError('Label purchase must reference issuer and label')
        if self.order_type in (self.TYPE_INVESTOR_PURCHASE, self.TYPE_INVESTOR_SELL) and not (self.label and self.investor):
            raise ValueError('Investor operations require label and investor references')

    def __str__(self):
        return f"Order {self.id} {self.order_type} {self.quantity} {self.token.symbol}"


class DividendPayout(models.Model):
    """Конкретное начисление процентов инвестору."""

    STATUS_PENDING = 'PENDING'
    STATUS_PAID = 'PAID'
    STATUS_FAILED = 'FAILED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PAID, 'Paid'),
        (STATUS_FAILED, 'Failed'),
    ]

    schedule = models.ForeignKey('DividendSchedule', on_delete=models.CASCADE, related_name='payouts')
    investor = models.ForeignKey(Investor, on_delete=models.CASCADE, related_name='dividend_payouts')
    holding_quantity = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    payout_amount = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('schedule', 'investor')

    def __str__(self):
        return f"Payout {self.schedule.token.symbol} -> {self.investor.name} ({self.status})"


class DividendSchedule(models.Model):
    """План начисления процентов по конкретному токену."""

    STATUS_PLANNED = 'PLANNED'
    STATUS_EXECUTED = 'EXECUTED'
    STATUS_CANCELLED = 'CANCELLED'
    STATUS_CHOICES = [
        (STATUS_PLANNED, 'Planned'),
        (STATUS_EXECUTED, 'Executed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='dividend_schedules')
    percentage = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.01')), MaxValueValidator(Decimal('100'))])
    scheduled_for = models.DateTimeField()
    description = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PLANNED)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_dividend_schedules')
    executed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dividend {self.percentage}% for {self.token.symbol} on {self.scheduled_for.date()}"

    def execute_schedule(self):
        """Запуск начисления: для Postgres вызывает функцию, иначе выполняет ORM-расчёт."""
        if self.status != self.STATUS_PLANNED:
            raise ValueError('Schedule already processed')

        if _use_postgres_routines():
            _call_run_dividend_sp(self.id)
            self.refresh_from_db()
            return

        price = self.token.price or Decimal('0')
        percentage = self.percentage / Decimal('100')

        with transaction.atomic():
            holdings = (
                Holding.objects.select_for_update()
                .filter(token=self.token, investor__isnull=False)
                .select_related('investor')
            )
            for holding in holdings:
                qty = holding.quantity or Decimal('0')
                amount = qty * price * percentage
                if amount <= 0:
                    continue
                investor = holding.investor
                investor.cash_balance += amount
                investor.save(update_fields=['cash_balance'])
                DividendPayout.objects.update_or_create(
                    schedule=self,
                    investor=investor,
                    defaults={
                        'holding_quantity': qty,
                        'payout_amount': amount,
                        'status': DividendPayout.STATUS_PAID,
                        'paid_at': timezone.now(),
                    },
                )
            self.status = self.STATUS_EXECUTED
            self.executed_at = timezone.now()
            self.save(update_fields=['status', 'executed_at'])


class AnalyticsSnapshot(models.Model):
    """Сводные значения для отчётности/визуализаций."""

    token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='analytics_snapshots')
    as_of = models.DateTimeField()
    total_labels = models.PositiveIntegerField(default=0)
    total_investors = models.PositiveIntegerField(default=0)
    label_inventory = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    investor_inventory = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
    average_price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    notes = models.CharField(max_length=255, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('token', 'as_of')
        indexes = [models.Index(fields=['as_of'])]

    def __str__(self):
        return f"Snapshot {self.token.symbol} @ {self.as_of.isoformat()}"


class Announcement(models.Model):
    AUDIENCE_ALL = 'all'
    AUDIENCE_LABEL = 'label'
    AUDIENCE_INVESTOR = 'investor'
    AUDIENCE_CHOICES = [
        (AUDIENCE_ALL, 'Все'),
        (AUDIENCE_LABEL, 'Лейблы'),
        (AUDIENCE_INVESTOR, 'Инвесторы'),
    ]

    issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=200)
    message = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default=AUDIENCE_ALL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.audience})"


class TokenCreationRequest(models.Model):
    STATUS_NEW = 'NEW'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_FULFILLED = 'FULFILLED'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Новый'),
        (STATUS_APPROVED, 'Одобрен'),
        (STATUS_REJECTED, 'Отклонён'),
        (STATUS_FULFILLED, 'Выпущен'),
    ]

    issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='token_requests')
    label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True, related_name='token_requests')
    token_name = models.CharField(max_length=200)
    symbol = models.CharField(max_length=20)
    quantity = models.DecimalField(max_digits=30, decimal_places=8)
    price = models.DecimalField(max_digits=20, decimal_places=8)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Запрос {self.token_name} ({self.status})"
