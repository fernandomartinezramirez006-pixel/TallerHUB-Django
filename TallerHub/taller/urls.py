from django.urls import path
from django.contrib import admin
from . import views as v
urlpatterns=[path('admin/',admin.site.urls),path('',v.home,name='home'),path('login/',v.login_view,name='login'),path('otp/',v.otp,name='otp'),path('logout/',v.logout_view,name='logout'),path('orden/nueva/',v.new_order,name='new_order'),path('orden/<int:pk>/',v.order,name='order'),path('revisiones/',v.revisions,name='revisions'),path('revisiones/<str:pk>/<str:action>/',v.revision_action,name='revision_action'),path('dashboard/',v.dashboard,name='dashboard')]
