from django.urls import path
from . import views

urlpatterns = [
    path('', views.GeneratorView.as_view(), name='generator'),
    path('generate/', views.generate_csv, name='generate_csv'),
    path('validate/', views.validate_import, name='validate_import'),
    path('import/', views.import_vlans, name='import_vlans'),
    path('import_ndfc/', views.import_ndfc_csv, name='import_ndfc_csv'),
]