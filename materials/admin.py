from django.contrib import admin
from .models import Category, Material, UserProfile

# 1. 카테고리 관리
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent') # 목록에 보여질 항목
    search_fields = ('name',)         # 검색 기능 추가

# 2. 자료 관리
@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_premium', 'created_at')
    list_filter = ('category', 'is_premium') # 우측에 필터 기능 추가
    search_fields = ('title',)

# 3. 유저 프로필 관리
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'subscription_expiry', 'is_subscribed')