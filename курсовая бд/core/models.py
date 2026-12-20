from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal


class UserManager(BaseUserManager):
    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError("Phone is required")
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('admin', 'Admin'),
    ]

    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, unique=True)
    password_hash = models.CharField(max_length=255, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['last_name', 'first_name']

    class Meta:
        db_table = 'users'

    def save(self, *args, **kwargs):
        self.is_staff = self.role == 'admin'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class OtpCode(models.Model):
    PURPOSE_CHOICES = [
        ('login', 'Login'),
        ('password_reset', 'Password reset'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_codes')
    code = models.CharField(max_length=10)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    class Meta:
        db_table = 'otp_codes'


class Area(models.Model):
    name = models.CharField(max_length=200)
    min_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    geo_lat = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    geo_lng = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)

    class Meta:
        db_table = 'areas'
        verbose_name = 'Зона и тариф'
        verbose_name_plural = 'Зоны и тарифы'

    def clean(self):
        super().clean()
        if self.min_cost < 0 or self.max_cost < self.min_cost:
            raise ValidationError('Тарифы должны быть неотрицательными; максимум не меньше минимума.')

    def __str__(self):
        return self.name


class WorkType(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    price_multiplier = models.DecimalField('Коэффициент стоимости', max_digits=8, decimal_places=4, default=Decimal('1'), validators=[MinValueValidator(Decimal('0.0001'))])

    class Meta:
        db_table = 'work_types'
        verbose_name = 'Вид работ'
        verbose_name_plural = 'Виды работ'

    def __str__(self):
        return self.name


class AreaType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    price_multiplier = models.DecimalField('Коэффициент стоимости', max_digits=8, decimal_places=4, default=Decimal('1'), validators=[MinValueValidator(Decimal('0.0001'))])

    class Meta:
        db_table = 'area_types'
        verbose_name = 'Тип участка'
        verbose_name_plural = 'Типы участков'

    def __str__(self):
        return self.name


class Application(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('processing', 'В работе'),
        ('completed', 'Завершена'),
        ('canceled', 'Отменена'),
    ]

    SIZE_UNIT_CHOICES = [
        ('m2', 'm2'),
        ('ha', 'ha'),
    ]

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='applications')
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name='applications', null=True, blank=True)
    work_type = models.ForeignKey(WorkType, on_delete=models.PROTECT, related_name='applications')
    area_type = models.ForeignKey(AreaType, on_delete=models.PROTECT, related_name='applications')

    area_size = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    location_lat = models.DecimalField('Широта выбранной точки', max_digits=10, decimal_places=7, null=True, blank=True)
    location_lng = models.DecimalField('Долгота выбранной точки', max_digits=11, decimal_places=7, null=True, blank=True)
    size_unit = models.CharField(max_length=10, choices=SIZE_UNIT_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    admin_comment = models.TextField(blank=True, null=True)
    estimated_min = models.DecimalField('Стоимость от, ₽', max_digits=18, decimal_places=2, null=True, blank=True, editable=False)
    estimated_max = models.DecimalField('Стоимость до, ₽', max_digits=18, decimal_places=2, null=True, blank=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'applications'
        ordering = ['-created_at', '-id']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f'Application #{self.id}'


class Expert(models.Model):
    full_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200, blank=True, null=True)
    education = models.TextField(blank=True, null=True)
    specialty = models.CharField(max_length=200, blank=True, null=True)
    degree = models.CharField(max_length=200, blank=True, null=True)
    experience_years = models.IntegerField(default=0)
    bio = models.TextField(blank=True, null=True)
    photo = models.FileField(
        upload_to='experts/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )
    show_on_main = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField('Порядок отображения', default=0)

    class Meta:
        db_table = 'experts'
        ordering = ['display_order', 'id']
        verbose_name = 'Участник команды'
        verbose_name_plural = 'Команда'

    def __str__(self):
        return self.full_name


class ScientificProject(models.Model):
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    photo = models.FileField(upload_to='projects/', blank=True, null=True, validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])])
    display_order = models.IntegerField(default=0)

    class Meta:
        db_table = 'scientific_projects'
        ordering = ['display_order', 'id']
        verbose_name = 'Работа'
        verbose_name_plural = 'Наши работы'

    def __str__(self):
        return self.title


class MuseumExhibit(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    image = models.FileField(
        upload_to='exhibits/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )
    display_order = models.IntegerField(default=0)

    class Meta:
        db_table = 'museum_exhibits'
        ordering = ['display_order', 'id']

    def __str__(self):
        return self.name


class Contact(models.Model):
    address = models.TextField(blank=True, null=True)
    working_hours = models.CharField(max_length=200, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    help_phone = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'contacts'
        verbose_name = 'Контакты'
        verbose_name_plural = 'Контакты'

    def __str__(self):
        return self.phone or 'Contact'


class HomePage(models.Model):
    title = models.CharField(
        max_length=300,
        verbose_name='Заголовок'
    )

    subtitle = models.TextField(
        blank=True,
        null=True,
        verbose_name='Подзаголовок'
    )

    hero_image = models.FileField(
        upload_to='home/',
        blank=True,
        null=True,
        verbose_name='Главное фото',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )

    info_title = models.CharField(
        max_length=300,
        blank=True,
        null=True,
        verbose_name='Заголовок информационного блока'
    )

    info_text = models.TextField(
        blank=True,
        null=True,
        verbose_name='Текст информационного блока'
    )

    info_image = models.FileField(
        upload_to='home/info/',
        blank=True,
        null=True,
        verbose_name='Фото информационного блока',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )

    class Meta:
        db_table = 'home_page'
        verbose_name = 'Главная страница'
        verbose_name_plural = 'Главная страница'

    def __str__(self):
        return self.title


class PricingSettings(models.Model):
    formula = models.CharField('Формула расчёта', max_length=500, default='rate * area_m2 * work_factor * plot_factor', help_text='rate — тариф зоны за м² (от/до); area_m2 — площадь в м²; work_factor — коэффициент вида работ; plot_factor — коэффициент типа участка. Разрешены числа, +, -, *, / и скобки. Например: rate * area_m2 + 5000.')
    explanation = models.CharField('Пояснение для посетителя', max_length=500, default='Предварительный расчёт. Окончательная стоимость уточняется после рассмотрения заявки.')
    base_min_rate = models.DecimalField('Базовый тариф от, ₽/м²', max_digits=12, decimal_places=2, default=Decimal('0'))
    base_max_rate = models.DecimalField('Базовый тариф до, ₽/м²', max_digits=12, decimal_places=2, default=Decimal('0'))

    class Meta:
        verbose_name = 'Формула расчёта'
        verbose_name_plural = 'Формула расчёта'

    def __str__(self):
        return 'Настройки расчёта стоимости'

    def clean(self):
        from .pricing import evaluate_formula
        try:
            evaluate_formula(self.formula, {'rate': Decimal('10'), 'area_m2': Decimal('100'), 'work_factor': Decimal('1'), 'plot_factor': Decimal('1')})
        except ValueError as exc:
            raise ValidationError({'formula': str(exc)})
