from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('instructor/', views.instructor_view, name='instructor'),
    path('instructor/preview/<str:codigo>/', views.flayer_preview, name='flayer_preview'),
    path('instructor/descargar/<str:codigo>/', views.descargar_flayer, name='descargar_flayer'),
    path('inscripcion/<str:codigo>/', views.inscripcion_view, name='inscripcion'),
    path('confirmacion/<str:radicado>/', views.confirmacion_view, name='confirmacion'),
]