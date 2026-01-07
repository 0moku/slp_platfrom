from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# 1. 카테고리 (계층형 구조)
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="카테고리명")
    # parent가 비어있으면 1단계 대분류입니다. 'self'는 자기 자신을 참조한다는 뜻입니다.
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name="상위 카테고리")

    def __str__(self):
        return self.name

# 2. 자료 (PDF 및 영상 링크)
class Material(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='materials')
    title = models.CharField(max_length=200, verbose_name="자료 제목")
    # upload_to는 파일이 저장될 폴더 경로입니다.
    pdf_file = models.FileField(upload_to='pdfs/', null=True, blank=True, verbose_name="PDF 파일")
    video_file = models.FileField(upload_to='videos/', blank=True, null=True, verbose_name="비디오 파일")

    youtube_url = models.URLField(null=True, blank=True, verbose_name="유튜브 링크")
    is_premium = models.BooleanField(default=True, verbose_name="유료 회원 전용")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="등록일")

    def __str__(self):
        return self.title

# 3. 유저 프로필 (구독 정보 관리)
# Django 기본 User 모델에 '구독 만료일' 기능만 추가합니다.
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    subscription_expiry = models.DateField(null=True, blank=True, verbose_name="구독 만료일")

    def __str__(self):
        return f"{self.user.username}의 프로필"
    
    # 구독 중인지 확인하는 함수 (오늘 날짜와 만료일을 비교)
    @property
    def is_subscribed(self):
        if self.subscription_expiry and self.subscription_expiry >= timezone.now().date():
            return True
        return False