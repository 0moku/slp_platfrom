from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ▼▼▼ [핵심] 이 줄이 없으면 'logout' 에러가 뜹니다! 꼭 넣어주세요. ▼▼▼
    path('accounts/', include('django.contrib.auth.urls')),
    
    # 우리의 메인 앱 연결
    path('', include('materials.urls')),
]

# 미디어 파일(PDF 등)을 위한 설정 (개발 모드일 때만 작동)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)