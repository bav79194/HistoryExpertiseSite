from django.contrib import admin
from django import forms
from django.utils.html import format_html
from .models import (
    User,
    OtpCode,
    Area,
    WorkType,
    AreaType,
    Application,
    Expert,
    ScientificProject,
    MuseumExhibit,
    Contact,
    HomePage,
    PricingSettings,
)

admin.site.site_header = 'Управление сайтом ЧелГУ'
admin.site.site_title = 'Администрирование'
admin.site.index_title = 'Контент сайта, тарифы и заявки'


class AreaAdminForm(forms.ModelForm):
    class Meta:
        model = Area
        fields = '__all__'
        labels = {'name': 'Название зоны', 'min_cost': 'Минимальная цена за м², ₽', 'max_cost': 'Максимальная цена за м², ₽', 'geo_lat': 'Широта', 'geo_lng': 'Долгота'}
        help_texts = {'min_cost': 'Стоимость = тариф × площадь в м² × коэффициент вида работ × коэффициент типа участка. 1 га = 10 000 м².'}


class ExpertAdminForm(forms.ModelForm):
    class Meta:
        model = Expert
        fields = '__all__'
        labels = {'full_name': 'ФИО', 'position': 'Должность', 'specialty': 'Специальность', 'education': 'Образование', 'degree': 'Учёная степень', 'experience_years': 'Стаж, лет', 'bio': 'О специалисте', 'photo': 'Фотография', 'show_on_main': 'Показывать на главной'}


class ProjectAdminForm(forms.ModelForm):
    class Meta:
        model = ScientificProject
        fields = '__all__'
        labels = {'title': 'Название работы', 'description': 'Описание', 'photo': 'Фотография', 'display_order': 'Порядок отображения'}


class PhotoPreviewMixin:
    @admin.display(description='Предпросмотр фото')
    def photo_preview(self, obj):
        photo = getattr(obj, 'photo', None)
        return format_html('<img src="{}" style="max-width:240px;max-height:180px;border-radius:20px;object-fit:contain">', photo.url) if photo else 'Фото не загружено'


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('phone', 'last_name', 'first_name', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('phone', 'last_name', 'first_name')


@admin.register(OtpCode)
class OtpCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'purpose', 'expires_at', 'used')
    list_filter = ('purpose', 'used')


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    form = AreaAdminForm
    list_display = ('name', 'min_cost', 'max_cost')


@admin.register(WorkType)
class WorkTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'price_multiplier')
    list_editable = ('price_multiplier',)
    search_fields = ('name', 'code')


@admin.register(AreaType)
class AreaTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_multiplier')
    list_editable = ('price_multiplier',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'area',
        'work_type',
        'area_type',
        'status',
        'estimated_min',
        'estimated_max',
        'created_at',
    )
    list_filter = ('status', 'work_type', 'area_type')
    search_fields = ('user__phone', 'user__last_name', 'user__first_name')
    readonly_fields = ('user', 'area', 'work_type', 'area_type', 'area_size', 'size_unit', 'estimated_min', 'estimated_max', 'created_at', 'updated_at')
    list_editable = ('status',)
    fieldsets = (
        ('Заявитель и участок', {'fields': ('user', 'area', 'work_type', 'area_type', 'area_size', 'size_unit')}),
        ('Расчёт при подаче заявки', {'fields': ('estimated_min', 'estimated_max', 'created_at', 'updated_at')}),
        ('Обработка заявки', {'fields': ('status', 'admin_comment')}),
    )

    def has_add_permission(self, request):
        return False


@admin.register(Expert)
class ExpertAdmin(PhotoPreviewMixin, admin.ModelAdmin):
    form = ExpertAdminForm
    readonly_fields = ('photo_preview',)
    list_display = (
        'full_name',
        'position',
        'specialty',
        'experience_years',
        'show_on_main',
        'display_order',
    )
    list_filter = ('show_on_main',)
    search_fields = ('full_name', 'position', 'specialty')
    list_editable = ('show_on_main', 'display_order')


@admin.register(ScientificProject)
class ScientificProjectAdmin(PhotoPreviewMixin, admin.ModelAdmin):
    form = ProjectAdminForm
    readonly_fields = ('photo_preview',)
    list_display = (
        'title',
        'display_order',
        'photo',
    )
    search_fields = ('title',)
    list_editable = ('display_order',)


@admin.register(MuseumExhibit)
class MuseumExhibitAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'display_order',
        'image',
    )
    search_fields = ('name',)
    list_editable = ('display_order',)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        'phone',
        'email',
        'address',
        'working_hours',
    )

@admin.register(HomePage)
class HomePageAdmin(admin.ModelAdmin):
    list_display = (
        'title',
    )
    fieldsets = (
        ('Первый экран', {'fields': ('title', 'subtitle', 'hero_image')}),
        ('О нас', {'fields': ('info_title', 'info_text', 'info_image'), 'description': 'Заголовок, текст и фотография раздела «О нас». Работы и команду редактируйте в отдельных разделах админки.'}),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not HomePage.objects.exists()


@admin.register(PricingSettings)
class PricingSettingsAdmin(admin.ModelAdmin):
    list_display = ('formula', 'base_min_rate', 'base_max_rate')

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not PricingSettings.objects.exists()
