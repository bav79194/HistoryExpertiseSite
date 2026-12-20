from decimal import Decimal
from django.test import TestCase
from django.core.exceptions import ValidationError
from rest_framework.test import APIClient
from .models import User, Area, WorkType, AreaType, Application, PricingSettings, HomePage, ScientificProject, Expert


class ApplicationFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        PricingSettings.objects.all().delete()
        self.user = User.objects.create_user(phone='79000000001', password='test-password')
        self.other = User.objects.create_user(phone='79000000002', password='test-password')
        self.area = Area.objects.create(name='Тестовая зона', min_cost=2, max_cost=4)
        self.work = WorkType.objects.create(name='Разведка', code='survey', price_multiplier=2)
        self.kind = AreaType.objects.create(name='Площадной', price_multiplier=Decimal('1.5'))
        self.payload = {'area': self.area.pk, 'work_type': self.work.pk, 'area_type': self.kind.pk, 'area_size': '10', 'size_unit': 'm2'}

    def test_public_estimate_and_hectares(self):
        response = self.client.post('/api/estimate/', self.payload, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {'estimated_min': '60.00', 'estimated_max': '120.00'})
        response = self.client.post('/api/estimate/', {**self.payload, 'area_size': '.001', 'size_unit': 'ha'}, format='json')
        self.assertEqual(response.status_code, 400)  # same precision as the persisted field
        response = self.client.post('/api/estimate/', {**self.payload, 'area_size': '.01', 'size_unit': 'ha'}, format='json')
        self.assertEqual(response.data['estimated_min'], '600.00')

    def test_submission_stores_owner_and_estimate_and_blocks_client_status(self):
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/applications/', {**self.payload, 'user': self.other.pk, 'estimated_min': '1', 'status': 'completed', 'admin_comment': 'Forged'}, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        record = Application.objects.get(pk=response.data['id'])
        self.assertEqual(record.user_id, self.user.pk)
        self.assertEqual(record.estimated_min, Decimal('60'))
        self.assertEqual(record.status, 'new')
        self.assertFalse(record.admin_comment)
        self.area.min_cost = 50
        self.area.save()
        record.refresh_from_db()
        self.assertEqual(record.estimated_min, Decimal('60'))

    def test_login_and_registration_support_submission(self):
        response = self.client.post('/api/auth/register/', {'phone':'79000000003','password':'test-password','first_name':'Иван','last_name':'Иванов'}, format='json')
        self.assertEqual(response.status_code, 201)
        response = self.client.post('/api/auth/login/', {'phone':'79000000003','password':'test-password'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+response.data['access'])
        response = self.client.post('/api/applications/', self.payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Application.objects.get().user.phone, '79000000003')

    def test_private_orders_and_read_only_status(self):
        self.client.force_authenticate(self.user)
        order = self.client.post('/api/applications/', self.payload, format='json').data
        self.assertEqual(self.client.patch('/api/applications/'+str(order['id'])+'/', {'status':'completed'}, format='json').status_code, 405)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get('/api/applications/').data, [])
        self.assertEqual(self.client.get('/api/applications/'+str(order['id'])+'/').status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post('/api/applications/', self.payload, format='json').status_code, 401)

    def test_invalid_area_size_and_missing_fields(self):
        self.client.force_authenticate(self.user)
        for size in ('0', '-1', 'NaN', '10000000000'):
            for url in ('/api/estimate/', '/api/applications/'):
                self.assertEqual(self.client.post(url, {**self.payload, 'area_size':size}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/estimate/', {}, format='json').status_code, 400)
        self.assertEqual(Application.objects.count(), 0)

    def test_admin_formula_controls_both_estimate_and_saved_price(self):
        PricingSettings.objects.create(formula='rate * area_m2 + 5000')
        response = self.client.post('/api/estimate/', self.payload, format='json')
        self.assertEqual(response.data['estimated_min'], '5020.00')
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/applications/', self.payload, format='json')
        self.assertEqual(response.data['estimated_min'], '5020.00')

    def test_bad_formulas_are_rejected(self):
        for formula in ('__import__("os")', 'rate.__class__', '2 ** 1000000', 'rate / 0', '-100', 'missing + 1'):
            with self.subTest(formula=formula), self.assertRaises(ValidationError):
                PricingSettings(formula=formula).full_clean()
        PricingSettings.objects.create(formula='rate / (area_m2 - 10)')
        self.assertEqual(self.client.post('/api/estimate/', self.payload, format='json').status_code, 400)

    def test_admin_can_update_status_and_comment(self):
        self.client.force_authenticate(self.user)
        order = self.client.post('/api/applications/', self.payload, format='json').data
        admin = User.objects.create_superuser(phone='79000000004', password='test-password')
        self.client.force_login(admin)
        response = self.client.post('/admin/core/application/'+str(order['id'])+'/change/', {'status':'processing','admin_comment':'Свяжемся с вами завтра','_save':'Сохранить'})
        self.assertEqual(response.status_code, 302)
        response = self.client.get('/api/applications/')
        self.assertEqual(response.data[0]['status_label'], 'В работе')
        self.assertEqual(response.data[0]['admin_comment'], 'Свяжемся с вами завтра')

    def test_content_from_database_renders_and_escapes(self):
        HomePage.objects.create(title='Название из админки', info_title='О центре', info_text='Первая строка\nВторая строка')
        ScientificProject.objects.create(title='Новая работа', description='<script>bad()</script>')
        Expert.objects.create(full_name='Новый эксперт', bio='Биография из админки', show_on_main=True)
        Expert.objects.create(full_name='Скрытый эксперт', show_on_main=False)
        response = self.client.get('/')
        for value in ('Название из админки','О центре','Новая работа','Новый эксперт'):
            self.assertContains(response, value)
        self.assertNotContains(response, 'Скрытый эксперт')
        self.assertContains(self.client.get('/about/'), 'Биография из админки')
        self.assertContains(self.client.get('/science/'), '&lt;script&gt;')
