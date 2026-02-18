from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SchoolViewSet, GradeViewSet, UnitViewSet, QuestionViewSet, aiprint

router = DefaultRouter()
router.register(r'schools', SchoolViewSet)
router.register(r'grades', GradeViewSet)
router.register(r'units', UnitViewSet)
router.register(r'questions', QuestionViewSet)

urlpatterns = [
    path('aiprint/', aiprint, name='aiprint'),
    path('', include(router.urls)),
]