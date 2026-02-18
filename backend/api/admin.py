from django.contrib import admin
from .models import School, Grade, Unit, Question, Log # ★ 1. モデルをインポートする

# ★ 2. 各モデルを管理サイトに登録する
admin.site.register(School)
admin.site.register(Grade)
admin.site.register(Unit)
admin.site.register(Question)

class LogAdmin(admin.ModelAdmin):
    # 1. 一覧画面（リスト）に日時を表示する設定
    list_display = ('id', 'title', 'datetime', 'success')

    # 2. 詳細画面（クリックした後）に日時を表示する設定
    # ※これを書かないと、詳細画面では消えてしまいます
    readonly_fields = ('datetime',)

# オプション付きで登録
admin.site.register(Log, LogAdmin)