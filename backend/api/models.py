from django.db import models

# Create your models here.

# 学校モデル
class School(models.Model):
    title = models.CharField(max_length=100)
    is_public = models.BooleanField(default=True)

    def __str__(self):
        return self.title

# 学年モデル
class Grade(models.Model):
    title = models.IntegerField(unique=True)
    is_public = models.BooleanField(default=True)

    def __str__(self):
        # シリアライザが文字列として扱いやすいように__str__を設定
        return str(self.title)

# 単元モデル
class Unit(models.Model):
    title = models.CharField(max_length=100)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="units")
    is_public = models.BooleanField(default=True)

    def __str__(self):
        return self.title

# 問題モデル
class Question(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_public = models.BooleanField(default=True)
    
    # S3へのパスを保存。upload_toでS3内の保存先フォルダを指定
    thumbnail = models.ImageField(upload_to='thumbnails/')
    prompt_text = models.TextField(blank=True, null=True)
    prompt_image = models.ImageField(upload_to='prompt_images/')

    # 外部キーと多対多関係
    # on_delete: 親モデルが削除された場合の挙動
    # related_name: 親モデルからの逆参照の名前  
    school = models.ForeignKey(School, on_delete=models.SET_NULL, null=True, related_name="questions")
    grade = models.ForeignKey(Grade, on_delete=models.SET_NULL, null=True, related_name="questions")
    units = models.ManyToManyField(Unit, related_name="questions")

    def __str__(self):
        return self.title

class Log(models.Model):
    datetime = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)
    title = models.CharField(max_length=200)
    num_of_q = models.IntegerField()
    layout = models.TextField()
    aikotoba = models.TextField()
    extra_prompt = models.TextField()
    num_of_img = models.IntegerField()
    question_content = models.TextField()

    def __str__(self):
        # シリアライザが文字列として扱いやすいように__str__を設定
        return str(self.title)