from django.urls import path
from . import views

app_name = 'materials'

urlpatterns = [
    # 메인 페이지
    path('', views.index, name='index'),
    
    # 상세 페이지 (예: /3/)
    path('<int:pk>/', views.detail, name='detail'),
    
    # 회원가입 페이지 (예: /signup/)
    path('signup/', views.signup, name='signup'),

    # PDF 뷰어 전용 주소
    path('pdf_view/<int:pk>/', views.pdf_view, name='pdf_view'),

    # 영상 뷰어 전용 주소
    path('video_view/<int:pk>/', views.video_view, name='video_view'),
]