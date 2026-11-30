import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'development-only')
DEBUG = False
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']
ROOT_URLCONF = 'taller.urls'
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','taller']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware']
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
DATABASES = {'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ.get('POSTGRES_DB','tallerhub'),'USER':os.environ.get('POSTGRES_USER','tallerhub'),'PASSWORD':os.environ.get('POSTGRES_PASSWORD',''),'HOST':'postgres','PORT':5432}}
CACHES = {'default':{'BACKEND':'django.core.cache.backends.redis.RedisCache','LOCATION':'redis://redis:6379/0','KEY_PREFIX':'tallerhub'}}
SESSION_ENGINE='django.contrib.sessions.backends.cached_db'
LANGUAGE_CODE='es-es'
TIME_ZONE='Europe/Madrid'
USE_TZ=True
STATIC_URL='/static/'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='/login/'
DEMO_OTP=os.environ.get('DEMO_OTP')=='1'
MIDDLEWARE.append('taller.middleware.AdminOTPRequired')
