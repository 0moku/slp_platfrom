from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Material, UserProfile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views.decorators.clickjacking import xframe_options_sameorigin

def index(request):
    # 1. 3단 구조(상위->중위->하위)를 최적화해서 가져오기
    # prefetch_related를 두 번 써서 손자까지 미리 가져옵니다.
    categories = Category.objects.filter(parent=None).prefetch_related('children__children')
    
    context = {
        'categories': categories,
    }
    return render(request, 'materials/index.html', context)

# materials/views.py

def detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    materials = category.materials.all() # related_name='materials' 설정했다면 이렇게 사용
    
    # 사이드바용 전체 카테고리
    categories = Category.objects.filter(parent=None).prefetch_related('children__children')

    # ▼▼▼ [수정할 부분] 구독 여부 체크 로직 개선 ▼▼▼
    is_subscribed = False
    if request.user.is_authenticated:
        # 1. 관리자(superuser)라면 무조건 구독자로 인정! (프리패스)
        if request.user.is_superuser:
            is_subscribed = True
        # 2. 일반 유저라면 프로필의 구독 상태 확인
        elif hasattr(request.user, 'userprofile'):
            is_subscribed = request.user.userprofile.is_subscribed

    context = {
        'category': category,
        'materials': materials,
        'categories': categories,
        'current_category': category,
        'is_subscribed': is_subscribed, # 이제 관리자는 True로 들어감
    }
    return render(request, 'materials/detail.html', context)

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('materials:index')
    else:
        form = UserCreationForm()
    
    context = {'form': form}
    return render(request, 'materials/signup.html', context)

@xframe_options_sameorigin
def pdf_view(request, pk):
    material = get_object_or_404(Material, pk=pk)
    
    # 보안 검사: 로그인 안 했거나, 구독 안 했으면 튕겨냄 (관리자는 제외)
    if not request.user.is_superuser:
        if not request.user.is_authenticated:
            return redirect('login')
        
        # 프로필이 없거나 구독이 만료된 경우
        if not hasattr(request.user, 'userprofile') or not request.user.userprofile.is_subscribed:
            return redirect('materials:detail', pk=pk) # 다시 상세 페이지로 돌려보냄

    context = {
        'material': material,
    }
    return render(request, 'materials/pdf_view.html', context)

    # 영상도 iframe(액자) 보안 이슈가 있을 수 있으니 스티커를 붙여줍니다.
@xframe_options_sameorigin
def video_view(request, pk):
    material = get_object_or_404(Material, pk=pk)
    
    # 보안 검사 (관리자 제외, 비구독자 차단)
    if not request.user.is_superuser:
        if not request.user.is_authenticated:
            return redirect('login')
        if not hasattr(request.user, 'userprofile') or not request.user.userprofile.is_subscribed:
            return redirect('materials:detail', pk=pk)

    context = {
        'material': material,
    }
    return render(request, 'materials/video_view.html', context)