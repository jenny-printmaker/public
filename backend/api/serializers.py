# your_app/serializers.py
from rest_framework import serializers
from django.conf import settings
from .models import Question, School, Grade, Unit

class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ['id', 'title']

class GradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = ['id', 'title']

class UnitSerializer(serializers.ModelSerializer):
    # Schoolモデルのtitleを文字列として表示
    school = serializers.StringRelatedField()

    class Meta:
        model = Unit
        fields = ['id', 'title', 'school']

class QuestionSerializer(serializers.ModelSerializer):
    # 関連モデルの表現方法をここで指定
    # 関連するSchoolオブジェクトの__str__()メソッドが返す文字列に変換して表示
    school = serializers.StringRelatedField()
    grade = serializers.SlugRelatedField(slug_field='title', read_only=True)
    units = serializers.SlugRelatedField(slug_field='title', read_only=True, many=True)
    
    # 画像URLを完全なS3 URLに変換
    thumbnail = serializers.SerializerMethodField()
    prompt_image = serializers.SerializerMethodField()

    def get_thumbnail(self, obj):
        if obj.thumbnail:
            return obj.thumbnail.url
        return None
    
    def get_prompt_image(self, obj):
        if obj.prompt_image:
            return obj.prompt_image.url
        return None

    class Meta:
        model = Question
        fields = [
            'id',
            'title',
            'description',
            'thumbnail',
            'prompt_text',
            'prompt_image',
            'school',
            'grade',
            'units'
        ]