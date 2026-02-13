from decimal import Decimal

from rest_framework import serializers
from django.db.models import Sum
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from django.utils.text import slugify
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from .models import (
    Issuer,
    Token,
    Label,
    Investor,
    Holding,
    Transaction,
    PriceHistory,
    UserProfile,
    UserPreference,
    TokenOrder,
    DividendSchedule,
    DividendPayout,
    AnalyticsSnapshot,
    Announcement,
    TokenCreationRequest,
    Emission,
    DealEmitterLabel,
    DealLabelInvestor,
    LabelBalance,
    InvestorBalance,
    Payout,
)
from .utils import get_primary_issuer


def _mask_sensitive(value):
    if not value:
        return value
    raw = str(value)
    if len(raw) <= 4:
        return "*" * len(raw)
    return f"{raw[:2]}{'*' * (len(raw) - 4)}{raw[-2:]}"


class UsernameOrEmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """JWT login by username or email. No Telegram checks are used."""

    def validate(self, attrs):
        login_value = (attrs.get(self.username_field) or '').strip()
        if '@' in login_value:
            user = User.objects.filter(email__iexact=login_value).first()
            if user:
                attrs[self.username_field] = user.get_username()
        try:
            return super().validate(attrs)
        except AuthenticationFailed as exc:
            raise AuthenticationFailed('Неверный логин или пароль') from exc


class IssuerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Issuer
        fields = '__all__'


class TokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Token
        fields = '__all__'


class EmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Emission
        fields = '__all__'


class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = '__all__'


class InvestorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Investor
        fields = '__all__'


class HoldingSerializer(serializers.ModelSerializer):
    token = TokenSerializer(read_only=True)

    class Meta:
        model = Holding
        fields = '__all__'


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'


class PriceHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceHistory
        fields = '__all__'


class UserPreferenceSerializer(serializers.ModelSerializer):
    def validate_telegram_chat_id(self, value):
        if value in (None, ''):
            return ''
        if not str(value).lstrip('-').isdigit():
            raise serializers.ValidationError('telegram_chat_id должен быть числом (ID чата Telegram).')
        return str(value)

    class Meta:
        model = UserPreference
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')


class TokenOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = TokenOrder
        fields = '__all__'
        read_only_fields = ('created_at', 'processed_at', 'created_by')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
        return data


class DividendScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DividendSchedule
        fields = '__all__'
        read_only_fields = ('created_by', 'created_at', 'executed_at')


class DividendPayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = DividendPayout
        fields = '__all__'
        read_only_fields = ('created_at', 'paid_at')


class AnalyticsSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalyticsSnapshot
        fields = '__all__'
        read_only_fields = ('created_at',)


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = '__all__'
        read_only_fields = ('issuer', 'created_at')


class TokenCreationRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = TokenCreationRequest
        fields = '__all__'
        read_only_fields = ('issuer', 'status', 'created_at')


class LabelTokenSerializer(serializers.ModelSerializer):
    issuer = serializers.CharField(source='issuer.name')
    available = serializers.SerializerMethodField()
    display_name = serializers.SerializerMethodField()
    purchased_amount = serializers.SerializerMethodField()

    class Meta:
        model = Token
        fields = (
            'id',
            'name',
            'display_name',
            'symbol',
            'description',
            'price',
            'issuer',
            'purchased_amount',
            'available',
            'max_supply',
            'total_minted',
        )

    def get_available(self, obj):
        if obj.max_supply is None:
            return None
        return max((obj.max_supply or Decimal('0')) - (obj.total_minted or Decimal('0')), Decimal('0'))

    def get_display_name(self, obj):
        label = self.context.get('label')
        if label and label.token_display_name:
            return label.token_display_name
        return obj.name

    def get_purchased_amount(self, obj):
        label = self.context.get('label')
        if not label:
            return Decimal('0')
        agg = DealEmitterLabel.objects.filter(label=label, token=obj).aggregate(total=Sum('amount'))
        return agg['total'] or Decimal('0')


class LabelPurchaseSerializer(serializers.Serializer):
    quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    comment = serializers.CharField(required=False, allow_blank=True)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be positive')
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be positive')
        return value


class LabelOrderSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    issuer_name = serializers.CharField(source='issuer.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    can_pay = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = TokenOrder
        fields = (
            'id',
            'token_symbol',
            'issuer_name',
            'quantity',
            'price_per_unit',
             'reserved_amount',
            'status',
            'status_display',
            'order_type',
            'created_at',
            'processed_at',
            'notes',
            'payment_method',
            'payment_reference',
            'paid_at',
            'can_pay',
            'can_cancel',
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
        return data

    def get_can_pay(self, obj):
        return obj.order_type == TokenOrder.TYPE_LABEL_PURCHASE and obj.status == TokenOrder.STATUS_WAIT_PAYMENT

    def get_can_cancel(self, obj):
        return obj.status in (TokenOrder.STATUS_NEW, TokenOrder.STATUS_WAIT_PAYMENT)


class LabelDealSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    issuer_name = serializers.CharField(source='issuer.name', read_only=True)

    class Meta:
        model = TokenOrder
        fields = (
            'id',
            'token_symbol',
            'issuer_name',
            'quantity',
            'price_per_unit',
            'status',
            'created_at',
            'processed_at',
        )


class LabelHistorySerializer(serializers.Serializer):
    timestamp = serializers.DateTimeField()
    event_type = serializers.CharField()
    description = serializers.CharField()
    amount = serializers.DecimalField(max_digits=20, decimal_places=2, allow_null=True)


class LabelProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = ('name', 'token_display_name', 'cash_balance', 'sales_limit', 'avatar_url', 'popularity_score', 'profitability_score')


class InvestorPurchaseSerializer(serializers.Serializer):
    label_id = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    investment_amount = serializers.DecimalField(max_digits=20, decimal_places=2, required=False, allow_null=True)
    investment_term_days = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    comment = serializers.CharField(required=False, allow_blank=True)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be positive')
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be positive')
        return value

    def validate_investment_amount(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError('Investment amount must be positive')
        return value


class LabelInvestorOrderSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    investor_name = serializers.CharField(source='investor.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    can_approve = serializers.SerializerMethodField()
    reason = serializers.SerializerMethodField()

    class Meta:
        model = TokenOrder
        fields = (
            'id',
            'token_symbol',
            'investor_name',
            'quantity',
            'price_per_unit',
            'status',
            'status_display',
            'created_at',
            'processed_at',
            'reserved_amount',
            'investment_amount',
            'investment_term_days',
            'can_approve',
            'reason',
        )

    def _available_amount(self, obj):
        balance_map = self.context.get('balance_map') or {}
        return balance_map.get(obj.token_id, Decimal('0'))

    def get_can_approve(self, obj):
        available = self._available_amount(obj)
        quantity = obj.quantity or Decimal('0')
        return available >= quantity

    def get_reason(self, obj):
        if not self.get_can_approve(obj):
            return 'Not enough tokens on balance. Pay your issuer order first.'
        return ''


class InvestorOrderSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    label_name = serializers.CharField(source='label.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = TokenOrder
        fields = (
            'id',
            'token_symbol',
            'label_name',
            'quantity',
            'price_per_unit',
            'status',
            'status_display',
            'created_at',
            'processed_at',
            'investment_amount',
            'investment_term_days',
            'notes',
        )


class EmitterLabelOrderSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    label_name = serializers.CharField(source='label.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = TokenOrder
        fields = (
            'id',
            'token_symbol',
            'label_name',
            'quantity',
            'price_per_unit',
            'status',
            'status_display',
            'payment_method',
            'payment_reference',
            'paid_at',
            'created_at',
            'processed_at',
            'notes',
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
        return data


class TokenCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    symbol = serializers.CharField(max_length=20)
    description = serializers.CharField(allow_blank=True, required=False)
    max_supply = serializers.DecimalField(max_digits=30, decimal_places=8, required=False, allow_null=True)
    base_price = serializers.DecimalField(max_digits=20, decimal_places=8)
    initial_amount = serializers.DecimalField(max_digits=30, decimal_places=8, required=False, allow_null=True)
    emission_price = serializers.DecimalField(max_digits=20, decimal_places=8, required=False, allow_null=True)
    emission_comment = serializers.CharField(max_length=255, required=False, allow_blank=True)


class EmitterDealSerializer(serializers.Serializer):
    token_id = serializers.IntegerField()
    label_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=30, decimal_places=8)
    price_per_token = serializers.DecimalField(max_digits=20, decimal_places=8)
    comment = serializers.CharField(required=False, allow_blank=True)


class LabelSaleSerializer(serializers.Serializer):
    investor_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=30, decimal_places=8)
    price_per_token = serializers.DecimalField(max_digits=20, decimal_places=8)
    comment = serializers.CharField(required=False, allow_blank=True)


class LabelBalanceSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    token_name = serializers.CharField(source='token.name', read_only=True)
    token_id = serializers.IntegerField(source='token.id', read_only=True)

    class Meta:
        model = LabelBalance
        fields = ('token_id', 'token_symbol', 'token_name', 'amount', 'updated_at')


class InvestorBalanceSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    token_name = serializers.CharField(source='token.name', read_only=True)

    class Meta:
        model = InvestorBalance
        fields = ('token_symbol', 'token_name', 'amount', 'invested_sum', 'updated_at')


class DealEmitterLabelSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    label_name = serializers.CharField(source='label.name', read_only=True)

    class Meta:
        model = DealEmitterLabel
        fields = ('id', 'token_symbol', 'label_name', 'amount', 'price_per_token', 'created_at')


class DealLabelInvestorSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)
    investor_name = serializers.CharField(source='investor.name', read_only=True)

    class Meta:
        model = DealLabelInvestor
        fields = ('id', 'token_symbol', 'investor_name', 'amount', 'price_per_token', 'created_at')


class PayoutSerializer(serializers.ModelSerializer):
    token_symbol = serializers.CharField(source='token.symbol', read_only=True)

    class Meta:
        model = Payout
        fields = ('id', 'token_symbol', 'amount', 'percent', 'payout_sum', 'created_at')


class IssuerSellSerializer(serializers.Serializer):
    token_id = serializers.IntegerField()
    label_id = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
    price_per_unit = serializers.DecimalField(max_digits=20, decimal_places=8)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be positive')
        return value

    def validate_price_per_unit(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be positive')
        return value


class LabelSellSerializer(serializers.Serializer):
    investor_id = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
    price_per_unit = serializers.DecimalField(max_digits=20, decimal_places=8)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be positive')
        return value

    def validate_price_per_unit(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be positive')
        return value


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(allow_blank=True, required=False)
    first_name = serializers.CharField(allow_blank=True, required=False)
    last_name = serializers.CharField(allow_blank=True, required=False)
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES)
    label_id = serializers.IntegerField(required=False, allow_null=True)
    investor_id = serializers.IntegerField(required=False, allow_null=True)
    token_id = serializers.IntegerField(required=False, allow_null=True)
    label_name = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._label_token = None
        self._requested_label = None
        self._auto_token_payload = None

    def validate(self, attrs):
        role = attrs.get('role')
        token_id = attrs.get('token_id')
        label_id = attrs.get('label_id')
        self._label_token = None
        self._requested_label = None
        self._auto_token_payload = None

        if role == UserProfile.ROLE_LABEL:
            label = None
            if label_id:
                try:
                    label = Label.objects.get(pk=label_id)
                except Label.DoesNotExist as exc:
                    raise serializers.ValidationError({'label_id': 'Лейбл не найден'}) from exc
                self._requested_label = label

            if label and label.primary_token_id:
                self._label_token = label.primary_token
                if token_id and token_id != label.primary_token_id:
                    raise serializers.ValidationError({'token_id': 'Лейбл уже привязан к другому токену'})
            if token_id:
                try:
                    token = Token.objects.get(pk=token_id)
                except Token.DoesNotExist as exc:
                    raise serializers.ValidationError({'token_id': 'Токен не найден'}) from exc
                self._label_token = token
            label_name = attrs.get('label_name', '').strip()
            if not label and not label_name:
                raise serializers.ValidationError({'label_name': 'Введите название лейбла'})

            if not self._label_token:
                base_label_name = label_name or (label.name if label else attrs.get('username', 'label'))
                token_readable = f"{base_label_name}_token"
                token_slug = slugify(token_readable)[:20].upper() or 'LABELTOKEN'
                self._auto_token_payload = {
                    'name': token_readable,
                    'symbol': token_slug,
                }

        return attrs

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('A user with that username already exists')
        return value

    def create(self, validated_data):
        username = validated_data['username']
        password = validated_data['password']
        email = validated_data.get('email', '')
        first_name = validated_data.get('first_name', '')
        last_name = validated_data.get('last_name', '')
        role = validated_data['role']

        user = User.objects.create(username=username, email=email, first_name=first_name, last_name=last_name)
        user.set_password(password)
        user.save()

        profile = UserProfile.objects.create(user=user, role=role)

        label_id = validated_data.get('label_id')
        investor_id = validated_data.get('investor_id')
        if label_id and not self._requested_label:
            try:
                self._requested_label = Label.objects.get(pk=label_id)
            except Label.DoesNotExist:
                self._requested_label = None
        if self._requested_label:
            profile.label = self._requested_label
        if investor_id and Investor.objects.filter(pk=investor_id).exists():
            profile.investor_id = investor_id

        # If role corresponds to a domain object and none provided, create one automatically
        if role == UserProfile.ROLE_INVESTOR and profile.investor is None:
            inv = Investor.objects.create(name=username)
            profile.investor = inv
        if role == UserProfile.ROLE_LABEL:
            label_name = validated_data.get('label_name', '').strip() or username
            if profile.label is None:
                defaults = {'name': label_name}
                profile.label = Label.objects.create(**defaults)
            else:
                if label_name and profile.label.name != label_name:
                    profile.label.name = label_name
                    profile.label.save(update_fields=['name'])

            if self._label_token is None and self._auto_token_payload:
                issuer = get_primary_issuer()
                token_defaults = {
                    'issuer': issuer,
                    'name': self._auto_token_payload['name'],
                    'symbol': self._auto_token_payload['symbol'],
                    'price': Decimal('0'),
                    'base_price': Decimal('0'),
                    'description': f"Токен для лейбла {label_name}",
                }
                self._label_token = Token.objects.create(**token_defaults)

            if self._label_token and profile.label.primary_token_id != self._label_token.id:
                profile.label.primary_token = self._label_token
                profile.label.save(update_fields=['primary_token'])
        if role == UserProfile.ROLE_ISSUER:
            issuer = get_primary_issuer()
            if profile.issuer_id != issuer.id:
                profile.issuer = issuer
        profile.save()

        return user


class PasswordResetSerializer(serializers.Serializer):
    telegram_chat_id = serializers.CharField(required=True, allow_blank=False)
    new_password = serializers.CharField(write_only=True, min_length=8, required=False)

    def validate(self, attrs):
        chat_id = (attrs.get('telegram_chat_id') or '').strip()
        if not chat_id.lstrip('-').isdigit():
            raise serializers.ValidationError('telegram_chat_id ?????? ???? ??????.')

        prefs = UserPreference.objects.filter(telegram_chat_id=chat_id).select_related('user')
        count = prefs.count()
        if count == 0:
            raise serializers.ValidationError('???????????? ? ????? telegram_chat_id ?? ??????.')
        if count > 1:
            raise serializers.ValidationError('telegram_chat_id ?? ????????. ?????????? ? ??????????????.')

        self._user = prefs.first().user
        return attrs

    def save(self, **kwargs):
        user = getattr(self, '_user', None)
        if not user:
            chat_id = (self.validated_data.get('telegram_chat_id') or '').strip()
            pref = UserPreference.objects.filter(telegram_chat_id=chat_id).select_related('user').first()
            user = pref.user if pref else None
        if not user:
            raise serializers.ValidationError('???????????? ?? ??????.')

        new_password = self.validated_data.get('new_password') or get_random_string(12)
        self._plain_password = new_password
        user.set_password(new_password)
        user.save(update_fields=['password'])
        return user

    @property
    def plain_password(self):
        return getattr(self, '_plain_password', None)
