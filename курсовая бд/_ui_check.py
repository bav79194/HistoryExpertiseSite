import os
os.environ['DJANGO_SETTINGS_MODULE']='config.test_settings'
import django
django.setup()
from django.core.management import call_command
from core.models import Area, WorkType, AreaType, User, HomePage, ScientificProject, Expert
call_command('migrate',verbosity=0)
Area.objects.create(name='Тестовая зона',min_cost=2,max_cost=4)
WorkType.objects.create(name='Разведка',code='survey',price_multiplier=2)
AreaType.objects.create(name='Площадной',price_multiplier='1.5')
User.objects.create_user(phone='79999999001',password='local-ui-check-only')
HomePage.objects.create(title='Историко-культурная экспертиза ЧелГУ',info_title='Чем мы занимаемся',info_text='Исследования историко-культурного наследия и археологические работы.')
for index in range(6):
    ScientificProject.objects.create(title='Исследование участка '+str(index+1),description='Описание работы, заполненное администратором.',photo='home/3._Леопард.jpg')
    Expert.objects.create(full_name='Специалист '+str(index+1),position='Археолог',photo='home/3._Леопард.jpg',show_on_main=True)
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.core.wsgi import get_wsgi_application
from wsgiref.simple_server import make_server
print('Isolated UI test server ready',flush=True)
make_server('127.0.0.1',8001,StaticFilesHandler(get_wsgi_application())).serve_forever()
