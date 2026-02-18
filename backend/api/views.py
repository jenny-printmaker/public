from django.shortcuts import render
from django.http import JsonResponse, HttpResponseBadRequest, FileResponse
from rest_framework import viewsets
from .models import Question, School, Grade, Unit, Log
from .serializers import QuestionSerializer, SchoolSerializer, GradeSerializer, UnitSerializer

# Create your views here.
class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer

class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer

class UnitViewSet(viewsets.ModelViewSet):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer
    filterset_fields = ['school']

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    filterset_fields = ['school', 'grade', 'units']

# 必要になったときにインポートする（遅延インポート）
# これにより、Djangoの起動時にエラーが発生することを防ぐ
IMPORTS_AVAILABLE = False
IMPORT_ERROR = None

import matplotlib
matplotlib.use('Agg')  # GUI不要のバックエンドを指定
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import random as rd
import io
import os
import base64
from PIL import Image
import json
import textwrap
import re
import gc  # ガベージコレクション用
from django.views.decorators.csrf import csrf_exempt
import google.generativeai as genai
IMPORTS_AVAILABLE = True
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import ImageReader
from rest_framework.decorators import api_view

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(BASE_DIR, 'fonts')
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
#GEN_SHIN_GOTHIC_MEDIUM_TTF = os.path.join(FONTS_DIR, 'ZenKakuGothicNew-Regular.ttf')
NOTOSANSJP_BOLD_TTF = os.path.join(FONTS_DIR, 'NotoSansJP-SemiBold.ttf')
NOTOSERIFJP_REGULAR_TTF = os.path.join(FONTS_DIR, 'NotoSerifJP-Regular.ttf')
AREF_MEDIUM_TTF = os.path.join(FONTS_DIR, 'ArefRuqaaInk-Regular.ttf')
HANDOUT_TITLE_IMAGE = os.path.join(IMAGES_DIR, 'handout_title.png')

# Matplotlibで日本語フォントを利用できるように登録
DEFAULT_MPL_FONT = 'DejaVu Sans'
NOTOSERIFJP_FONT_NAME = 'DejaVu Serif'
if os.path.exists(NOTOSANSJP_BOLD_TTF):
    try:
        font_manager.fontManager.addfont(NOTOSANSJP_BOLD_TTF)
        DEFAULT_MPL_FONT = font_manager.FontProperties(fname=NOTOSANSJP_BOLD_TTF).get_name()
    except Exception:
        DEFAULT_MPL_FONT = 'DejaVu Sans'

# NotoSerifJPを登録
if os.path.exists(NOTOSERIFJP_REGULAR_TTF):
    try:
        font_manager.fontManager.addfont(NOTOSERIFJP_REGULAR_TTF)
        NOTOSERIFJP_FONT_NAME = font_manager.FontProperties(fname=NOTOSERIFJP_REGULAR_TTF).get_name()
    except Exception:
        NOTOSERIFJP_FONT_NAME = 'DejaVu Serif'

# 全体で利用するフォント設定
plt.rcParams['font.family'] = DEFAULT_MPL_FONT
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['text.usetex'] = False


hiragana= 'あいうえおかきくけこがぎぐげごさしすせそざじずぜぞたちつてとだぢづでどなにぬねのはひふへほばびぶべぼぱぴぷぺぽまみむめもやゆよらりるれろわをん'

MAX_QUESTIONS = 40
# DPI設定（200はPDF内画像として高品質、かつメモリ効率も良い）
FIGURE_DPI = 200  # Standardプラン（2GB RAM）にアップグレードしたため、200に設定


@csrf_exempt
def aiprint(request):
    # デバッグ用: リクエストメソッドとヘッダーをログに出力
    # Standardプランではprint文がバッファリングされる可能性があるため、
    # loggingモジュールを使用（推奨）
    import logging
    logger = logging.getLogger('api')
    
    # DEBUGレベルでログ出力（settings.pyでDEBUGレベルまで出力するように設定済み）
    logger.info(f"[DEBUG] Request method: {request.method}")  # DEBUG→INFOに変更（確実に出力されるように）
    logger.info(f"[DEBUG] Request path: {request.path}")
    logger.info(f"[DEBUG] Request Content-Type: {request.META.get('CONTENT_TYPE', 'N/A')}")
    logger.info(f"[DEBUG] Request META REQUEST_METHOD: {request.META.get('REQUEST_METHOD', 'N/A')}")
    logger.info(f"[DEBUG] Request META HTTP_X_REQUESTED_WITH: {request.META.get('HTTP_X_REQUESTED_WITH', 'N/A')}")
    
    if request.method == 'POST':
        
        # インポートが失敗している場合、エラーメッセージを返す
        if not IMPORTS_AVAILABLE:
            return JsonResponse({
                'error': f'Required packages not available: {IMPORT_ERROR}'
            }, status=500)
        
        try:
            # num_of_q は最大40問に制限（41周目に行かないようにする）
            raw_num_of_q = request.GET.get('num_of_q')
            try:
                num_of_q_int = int(raw_num_of_q) if raw_num_of_q is not None else 10
            except (TypeError, ValueError):
                return JsonResponse({'error': 'Invalid num_of_q parameter'}, status=400)

            if num_of_q_int < 1:
                num_of_q_int = 1
            if num_of_q_int > MAX_QUESTIONS:
                logger.warning(f"[WARNING] num_of_q capped: requested={num_of_q_int} max={MAX_QUESTIONS}")
                num_of_q_int = MAX_QUESTIONS

            num_of_q = num_of_q_int
            layout = request.GET.get('columnMode')
            title = request.GET.get('title')
            
            aikotoba = request.GET.get("secretWord")
            aikotoba_mode = request.GET.get("modeSecretword")
            # aikotoba_modeを真偽値に変換（"true"文字列の場合はTrue、それ以外はFalse）
            aikotoba_mode = aikotoba_mode and aikotoba_mode.lower() == "true"
            
            if len(aikotoba) == 0:
                aikotoba_mode = False

            extra_prompt = request.GET.get("extraPrompt")
            exp = extra_prompt
            count_answer = request.GET.get("countAnswer")

            image_files = request.FILES.getlist('images')
            uploaded_files = []  # PDFファイル用（エラーハンドリングのため、ここで初期化）

            if image_files:
                if count_answer == "each":
                    first_sentence = "それぞれの画像やPDFファイルに写っている各問題について、数値を変えた類題を、それぞれ"+str(num_of_q)+"題ずつ考えてください。その際、\n"
                else:
                    first_sentence = "それぞれの画像やPDFファイルに写っている問題について、数値を変えた類題を、合計で"+str(num_of_q)+"題考えてください。おおよそ各問題が均等な問題数になるようにしてください。その際、\n"
                    if extra_prompt:
                        extra_prompt = "また、以下の指示には確実に従ってください：" + extra_prompt
            
            # 画像やPDFがない場合（テキストのみの指示）
            else:
                if count_answer == "each":
                    first_sentence = f"以下の指示に基づいて、問題(特に指示がなければその例題)を生成してください。\n【指示】\n{extra_prompt}\n問題は、それぞれ{num_of_q}題作成してください。以下は注意点なので厳密に守ってください。\n"
                else:
                    first_sentence = f"以下の指示に基づいて、問題(特に指示がなければその例題)を生成してください。\n【指示】\n{extra_prompt}\n問題は、合計{num_of_q}題作成してください。おおよそ各問題が均等な問題数になるようにしてください。以下は注意点なので厳密に守ってください。\n"
                extra_prompt = ""
            
            
            
            
            # 図形
            buffer = io.BytesIO()
            # --- LaTeXを使わず、matplotlibのmathtextで描画 ---
            plt.rcParams['text.usetex'] = False
            plt.rcParams['font.family'] = DEFAULT_MPL_FONT
            plt.rcParams['mathtext.fontset'] = 'cm'

            # Create the PDF object, using the buffer as its "file."
            p = canvas.Canvas(buffer)

            pdfmetrics.registerFont(TTFont('NotoSansJP-Bold', NOTOSANSJP_BOLD_TTF))
            pdfmetrics.registerFont(TTFont('Aref', AREF_MEDIUM_TTF))
            font_size = 14
            p.setFont('NotoSansJP-Bold', font_size)


            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

            print(image_files)

            image_parts = []
            uploaded_files = []  # PDFファイル用
            if image_files:
                for file in image_files:
                    # ファイルのMIMEタイプを取得
                    content_type = file.content_type or ''
                    
                    # PDFファイルの場合
                    if content_type == 'application/pdf' or file.name.lower().endswith('.pdf'):
                        try:
                            # PDFファイルを一時ファイルに保存してアップロード
                            import tempfile
                            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                                # ファイルの内容を読み込んで一時ファイルに書き込む
                                for chunk in file.chunks():
                                    tmp_file.write(chunk)
                                tmp_file_path = tmp_file.name
                            
                            # Gemini Files APIでPDFをアップロード
                            uploaded_file = genai.upload_file(
                                path=tmp_file_path,
                                mime_type='application/pdf'
                            )
                            uploaded_files.append(uploaded_file)
                            
                            # 一時ファイルを削除
                            try:
                                os.unlink(tmp_file_path)
                            except Exception:
                                pass
                            
                            logger.info(f"[DEBUG] PDF file uploaded: {file.name}")
                        except Exception as e:
                            logger.error(f"[ERROR] Failed to upload PDF file {file.name}: {str(e)}")
                            # PDFアップロードに失敗した場合はスキップ
                            continue
                    
                    # 画像ファイルの場合（既存の処理）
                    else:
                        try:
                            # メモリ削減: 画像をリサイズ（最大幅1280px、高さはアスペクト比維持）
                            # 1920px→1280pxに変更して約55%のメモリ削減
                            pil_image = Image.open(file)
                            max_size = (1280, 1280)
                            pil_image.thumbnail(max_size, Image.Resampling.LANCZOS)
                            
                            # RGBA画像をRGBに変換（JPEGは透明度をサポートしないため）
                            if pil_image.mode in ('RGBA', 'LA', 'P'):
                                # RGBA/LA/Pモードの場合はRGBに変換
                                # アルファチャンネルがある場合は白背景に合成
                                if pil_image.mode == 'P':
                                    pil_image = pil_image.convert('RGBA')
                                if pil_image.mode in ('RGBA', 'LA'):
                                    # 白背景を作成
                                    rgb_image = Image.new('RGB', pil_image.size, (255, 255, 255))
                                    # RGBA画像を白背景に合成
                                    rgb_image.paste(pil_image, mask=pil_image.split()[3] if pil_image.mode == 'RGBA' else pil_image.split()[1])
                                    pil_image = rgb_image
                            elif pil_image.mode != 'RGB':
                                # その他のモードもRGBに変換
                                pil_image = pil_image.convert('RGB')
                            
                            # リサイズ後の画像をBytesIOに保存
                            img_buffer = io.BytesIO()
                            pil_image.save(img_buffer, format='JPEG', quality=85, optimize=True)
                            img_buffer.seek(0)
                            
                            image_parts.append({
                                "mime_type": "image/jpeg",  # リサイズ後はJPEG
                                "data": img_buffer.read()
                            })
                            
                            # メモリ解放
                            pil_image.close()
                            img_buffer.close()
                        except Exception as e:
                            logger.error(f"[ERROR] Failed to process image file {file.name}: {str(e)}")
                            # 画像処理に失敗した場合はスキップ
                            continue
            

            # Gemini APIに渡すプロンプトを作成
            prompt_text = (
                 first_sentence +
                 "問題文（通し番号と日本語の部分を除く）をTeX形式の文字列で（例：'$y=x+1$'のように$をつける）出力し、\n"
                 "問題の答え（通し番号を除く）もTeX形式の文字列で（例：'$3$'のように$をつける）出力してください。\n"
                 "ただし、分数は\dfrac{分子}{分母}のようにしてください。\n"
                 "また、画像やPDFが筆算だった場合は、筆算ではなく普通の計算として出力してください。"
                 "画像やPDFが四角を含む計算だった場合は、四角ではなくxを変数として出力してください。"
                 "文字だけの問題文や解答だったときは、'text{}'は絶対に使用せず、'$'も絶対に使用せず、純粋なテキストだけを出力してください。"
                 "三角形、角、弧、合同、平行などの数学記号は絶対に使用せず、できるだけ日本語にしてください。"
                 "不等号を出力する際、'\le'などのコマンドを使用するとバグが起きます。不等号の際は絶対に'\le'などのコマンドは使用せず、'≦'など記号で代用してください。"
                 "矢印を出力する際、'\rightarrow'などのコマンドを使用するとバグが起きるので絶対に使わず、矢印は'→'など記号で代用してください。"
                 r"連立方程式を出力する際は、必ず \begin{cases} と \end{cases} を使い、各式の区切りには厳密に \\ を使用してください。\n"
                 "それぞれの問題の答えは、他のどの問題の答えとも被らないようにしてください。\n"
                 "結果はJSON形式で、questionという名前で問題文のリストを、answerという名前で答えのリストを、全体でリストが1つずつになるようまとめて作成してください。"
                 "出力に日本語や英語などテキストは含めない・「```json」「```」のような不要な文字は外す、を徹底して出力して下さい。\n"
                 "ただし、問題文が文章題の場合は問題文にテキストも使用し、答えに単位がある場合は答えにテキストも使用して付けてください。その際、無駄な改行はなくしてください。"
                 +str(extra_prompt)
             )

            # Geminiモデルのインスタンス化
            # 画像を扱う場合は 'gemini-pro-vision' モデルを使用します
            model = genai.GenerativeModel('gemini-2.5-pro')

            # 画像、PDF、テキストを一緒に渡す
            # Base64エンコードされた画像を直接渡す方法
            # PDFファイルはFiles APIでアップロード済み
            request_content = [prompt_text]
            
            # 画像がある場合のみ、リストに追加結合する
            if image_parts:
                request_content.extend(image_parts)
            
            # PDFファイルがある場合も追加
            if uploaded_files:
                request_content.extend(uploaded_files)

            # Gemini APIへのリクエスト（結合したリストを渡す）
            # メモリ削減: リクエスト前に不要なデータをクリア
            if image_parts:
                # 画像データは既にrequest_contentに含まれているので、image_partsは不要
                del image_parts
            if uploaded_files:
                # PDFファイルは既にrequest_contentに含まれているので、uploaded_filesは不要
                # ただし、アップロードされたファイルオブジェクトは保持する必要があるため、ここでは削除しない
                pass
            gc.collect()
            
            # タイムアウト対策: ストリーミングで受信（メモリ効率も向上）
            # stream=Trueで少しずつ受信することで、タイムアウトを回避
            # ただし、JSONレスポンスの場合は完全なレスポンスが返るまで待つ必要がある
            try:
                # ストリーミングで受信
                response_stream = model.generate_content(request_content, stream=True)
                
                # ストリーミングレスポンスを完全なレスポンスに変換
                # チャンクを結合して完全なテキストを取得
                response_text_parts = []
                for chunk in response_stream:
                    # Gemini APIのストリーミングレスポンスは、chunk.textで直接アクセス可能
                    if hasattr(chunk, 'text') and chunk.text:
                        response_text_parts.append(chunk.text)
                    # フォールバック: candidates構造から取得
                    elif hasattr(chunk, 'candidates') and chunk.candidates:
                        if hasattr(chunk.candidates[0], 'content') and hasattr(chunk.candidates[0].content, 'parts'):
                            for part in chunk.candidates[0].content.parts:
                                if hasattr(part, 'text') and part.text:
                                    response_text_parts.append(part.text)
                
                # 完全なレスポンスオブジェクトを作成（後続のコードとの互換性のため）
                class ResponseWrapper:
                    def __init__(self, text):
                        self.text = text
                
                full_response_text = ''.join(response_text_parts)
                if not full_response_text:
                    raise ValueError("Empty response from streaming API")
                
                response = ResponseWrapper(full_response_text)
                
            except Exception as stream_error:
                # ストリーミングが失敗した場合は通常の方法にフォールバック
                logger.warning(f"[WARNING] Streaming failed, falling back to normal request: {stream_error}")
                response = model.generate_content(request_content)
            
            # メモリ削減: リクエスト完了後、request_contentをクリア
            del request_content
            gc.collect()

            # 応答のパース
            # Geminiの応答はtext属性に格納されています
            # メモリ削減: 全文printはログ肥大/メモリ増の原因になりうるため、先頭のみ出力
            response_text = response.text  # エラーハンドリングで使用するため、削除前に保存
            logger.info(f"[DEBUG] Response length: {len(response_text)} chars, preview: {response_text[:200]}")
            
            # LaTeXコマンドをUnicode記号に置換（不等号など）
            # 長いパターンを先に置換（\leqq → \leq → \le の順）で誤爆を防ぐ
            # JSON内では \leqq は \\leqq として表現されるため、'\\leqq' で置換
            # raw string (r'\leqq') と通常の文字列 ('\\leqq') は同じ意味
            response_text = response_text.replace('\\leqq', '≦').replace('\\geqq', '≧')
            response_text = response_text.replace('\\leq', '≦').replace('\\geq', '≧')
            response_text = response_text.replace('\\le', '≦').replace('\\ge', '≧')
            
            # JSON文字列内のエスケープされていないLaTeXコマンドをすべてエスケープ
            # すべてのLaTeXコマンド（\times, \div, \dfrac, \begin{cases} など）をエスケープ
            # エスケープされていない \ の後に英字が続くパターンを \\ に変換
            # これにより、JSONパースエラーを防ぐ
            # 注意: \times と \div はここでは置換せず、JSONパース後に置換する
            response_text = re.sub(r'(?<!\\)\\([a-zA-Z]+)', r'\\\\\1', response_text)
            
            cleaned_text = response_text.replace('```json', '').replace('```', '').strip()
            try:
                gemini_data = json.loads(cleaned_text)
            except json.JSONDecodeError as e:
                # エラー発生時に詳細な情報をログに出力
                logger.error(f"[ERROR] JSON parse error: {e.msg} at line {e.lineno}, column {e.colno}, char {e.pos}")
                # エラー位置の前後をログに出力
                lines = cleaned_text.split('\n')
                if e.lineno <= len(lines):
                    error_line = lines[e.lineno - 1]
                    logger.error(f"[ERROR] Error line content: {error_line}")
                    if e.colno <= len(error_line):
                        # エラー位置の前後20文字を表示
                        start = max(0, e.colno - 20)
                        end = min(len(error_line), e.colno + 20)
                        context = error_line[start:end]
                        marker_pos = e.colno - start
                        logger.error(f"[ERROR] Error context: {context}")
                        logger.error(f"[ERROR] Error position: {' ' * marker_pos}^")
                # エラーが発生したJSON文字列の一部をログに出力（最初の500文字）
                logger.error(f"[ERROR] JSON preview (first 500 chars): {cleaned_text[:500]}")
                raise
            
            # メモリ削減: パース完了後、不要な変数をクリア（response_textは後で使用するため保持）
            del response, cleaned_text
            
            # ここでresponse_textをJSONとしてパースする処理を追加
            # 例: json.loads(response_text)
            # ただし、Geminiの応答が常に綺麗なJSON形式とは限らないため、
            # エラーハンドリングや正規表現での抽出が必要になる場合があります。            
            #                 # 'answer' キーを使ってリストを取得
            questions = gemini_data.get('question') 
            answers = gemini_data.get('answer')

            # 生成結果の安全化（最大40問＆num_of_qに合わせて切り詰め）
            if not isinstance(questions, list) or not isinstance(answers, list):
                return JsonResponse({'error': 'Invalid AI response format'}, status=500)

            limit = min(MAX_QUESTIONS, num_of_q_int)
            questions = questions[:limit]
            answers = answers[:limit]

            # メモリ削減: 問題数が多い場合の警告と最適化（ここで初めて件数が確定）
            if len(questions) > 30:
                logger.warning(f"[WARNING] Large number of questions ({len(questions)}), optimizing memory usage...")
            

            def jap_tex(text):
                #日本語を含む文字列をCJK環境で包む
                #return fr'\begin{{CJK*}}{{UTF8}}{{ipxm}}{text}\end{{CJK*}}'
                return text

            q_num_lis = []
            for i in range(len(questions)):#問題数ぶんの数列
                q_num_lis.append(i)
            rd.shuffle(q_num_lis)#シャッフルして前からあいことばの文字数分取り出す
            # 合言葉の長さが問題数より大きい場合、問題数の長さに制限
            q_num_ai = q_num_lis[:min(len(aikotoba), len(questions))]#何番目の問題に割り振られたか

            k = 0 #そのページで何番目か
            # --- 設定値（定数化して調整しやすくします） ---

            from reportlab.lib.colors import HexColor
            A4_HEIGHT = 842
            aikotoba_color = HexColor('#4D74B2')

            # --- 問題ページのレイアウト設定 ---
            # layout == "one_column" のとき:
            #  - 1ページ5問
            #  - 問題文画像の横幅を2倍（=1カラム相当の幅で描画）
            questions_per_page = 5 if layout == "one_column" else 10
            num_columns = 1 if layout == "one_column" else 2
            question_figsize = (14, 2) if layout == "one_column" else (6, 2)
            # 折り返し文字数の目安を両レイアウトで2倍に拡大
            question_max_width = 70 if layout == "one_column" else 30
            question_img_w = 770 if layout == "one_column" else 330


            for i in range(len(questions)):
                # メモリ削減: 定期的にガベージコレクションを実行（5問ごと）
                # 10問→5問に変更してより頻繁にメモリ解放
                if i > 0 and i % 5 == 0:
                    gc.collect()
                
                # --- 1. ページヘッダーの描画 (改ページ処理) ---
                if i % questions_per_page == 0:
                    if i != 0:
                        p.showPage()
                    
                    # 1枚目（i == 0）のときだけヘッダー画像とタイトルを表示
                    if i == 0:
                        # ヘッダー画像 (上から24px, 左から24px, 548x65)
                        if os.path.exists(HANDOUT_TITLE_IMAGE):
                            p.drawImage(HANDOUT_TITLE_IMAGE, 24, A4_HEIGHT - 24 - 65, width=548, height=65, mask='auto')

                        # タイトル (上から61px, 左から45px, 16px) ※画像より後に描画
                        p.setFont('NotoSansJP-Bold', 16)
                        p.setFillColor('black')
                        p.drawString(45, A4_HEIGHT - 61, title)
                    
                    k = 0 # ページ内位置をリセット

                # --- 2. 問題文画像の生成 (Matplotlibを使用) ---
                image_buffer = io.BytesIO()
                # figsizeは表示サイズに合わせて調整 
                fig, ax = plt.subplots(figsize=question_figsize)
                try:
                    ax.axis("off")
                    # 左上揃えのための設定
                    ax.set_xlim(0, 1)
                    ax.set_ylim(0, 1)

                    bg_color = '#A500A5'
                    fig.patch.set_facecolor(bg_color) # 図全体の背景
                    ax.set_facecolor(bg_color)
                    
                    # mathtextの設定を確実に適用（NotoSerifJPを使用）
                    plt.rcParams['text.usetex'] = False
                    plt.rcParams['font.family'] = NOTOSERIFJP_FONT_NAME
                    plt.rcParams['mathtext.fontset'] = 'cm'

                    # 数式を含むテキストの処理
                    question_number = f"({i+1}) "
                    question_text_content = question_number + questions[i]
                    jap_question_text = jap_tex(question_text_content)
                    
                    # テキストを改行（$...$の数式は壊さないように処理）
                    # まず、数式部分を一時的に置き換えて保護
                    math_placeholders = {}
                    protected_text = jap_question_text
                    math_counter = 0
                    
                    # LaTeX環境（\begin{...}...\end{...}）を保護
                    # cases環境の場合は連立方程式として処理
                    def protect_latex_environments(text):
                        nonlocal math_counter, math_placeholders
                        result = text
                        pos = 0
                        while True:
                            begin_match = re.search(r'\\begin\{[^}]+\}', result[pos:])
                            if not begin_match:
                                break
                            begin_start = pos + begin_match.start()
                            env_name = begin_match.group(0).split('{')[1].split('}')[0].strip()
                            # 対応する\endを見つける
                            end_pattern = rf'\\end\{{{re.escape(env_name)}\}}'
                            end_match = re.search(end_pattern, result[begin_start + len(begin_match.group(0)):])
                            if not end_match:
                                break
                            end_start = begin_start + len(begin_match.group(0)) + end_match.start()
                            end_end = end_start + len(end_match.group(0))
                            # 環境全体を保護
                            env_text = result[begin_start:end_end]
                            # cases環境の場合は特別なマーカーを使用
                            if env_name == 'cases':
                                placeholder = f"__CASES_{math_counter}__"
                            else:
                                placeholder = f"__LATEX_ENV_{math_counter}__"
                            math_placeholders[placeholder] = env_text
                            result = result[:begin_start] + placeholder + result[end_end:]
                            math_counter += 1
                            pos = begin_start + len(placeholder)
                        return result
                    
                    # LaTeX環境を保護
                    protected_text = protect_latex_environments(protected_text)
                    
                    # $...$の数式を一時的に置き換え
                    # ただし、$...$の中にLaTeX環境のプレースホルダーが含まれている場合は、$を外して通常のテキストとして保護
                    def replace_math_with_latex_check(match):
                        nonlocal math_counter, math_placeholders
                        math_content = match.group(0)
                        content_without_dollar = math_content[1:-1]  # $を外す
                        # $...$の中にLaTeX環境のプレースホルダーが含まれている場合
                        if '__LATEX_ENV_' in math_content:
                            # プレースホルダーを元のLaTeX環境に戻す（長いプレースホルダーから先に）
                            restored_content = content_without_dollar
                            sorted_ph = sorted(math_placeholders.items(), key=lambda x: len(x[0]), reverse=True)
                            for ph, orig_text in sorted_ph:
                                if ph in restored_content:
                                    restored_content = restored_content.replace(ph, orig_text)
                            # $を外した内容を通常のテキストとして保護（mathtextとして解釈されないように）
                            placeholder = f"__TEXT_{math_counter}__"
                            math_placeholders[placeholder] = restored_content
                            math_counter += 1
                            return placeholder
                        else:
                            # 通常の数式として保護
                            placeholder = f"__MATH_{math_counter}__"
                            math_placeholders[placeholder] = math_content
                            math_counter += 1
                            return placeholder

                    def wrap_text_by_width(text, max_px, ax, renderer, fontsize=14, family=NOTOSERIFJP_FONT_NAME):
                        # 空文字ならそのまま
                        if not text:
                            return [""]
                        tokens = re.findall(r'__[A-Z]+_\d+__|[a-zA-Z0-9\.]+|\s+|.', text)
                        lines = []
                        current_line = ""
                        
                        for tok in tokens:
                            # 次のトークンを足した場合の文字列候補
                            candidate = (current_line + tok) if current_line else tok
                            
                            # 幅測定時にプレースホルダーが含まれていると正しく測れない、かつエラーになるため
                            # 仮の文字列に置換して幅を測定する
                            # 数式は長くなりやすいため、少し長めの "MMMM" 程度で仮置きして測定
                            measure_candidate = re.sub(r'__[A-Z]+_\d+__', 'MM', candidate)
                            measure_candidate = re.sub(r'__CASES_\d+__', 'MM', measure_candidate) # casesも同様
                            
                            # Matplotlibの機能を使って幅を計算
                            t = ax.text(0, 0, measure_candidate, fontsize=fontsize, ha='left', va='top', family=family)
                            bbox = t.get_window_extent(renderer=renderer)
                            t.remove() # 測定用なので即削除
                            
                            # 幅が収まる、または現在の行が空なら追加
                            if bbox.width <= max_px or not current_line:
                                current_line = candidate
                            else:
                                # 収まらない場合は改行
                                lines.append(current_line)
                                current_line = tok # 次の行の先頭にする
                                
                        if current_line:
                            lines.append(current_line)
                            
                        return lines
                    
                    protected_text = re.sub(r'\$[^$]+\$', replace_math_with_latex_check, protected_text)
                    
                    # textwrapは使わず、実測幅ベースで折り返すため、一旦行を壊さない
                    # （後段でwrap_text_by_widthを実行する）
                    fig.canvas.draw()
                    renderer = fig.canvas.get_renderer()

                    wrap_width_px = question_img_w - 10
                    
                    
                    # 新しい wrap_text_by_width を呼び出す
                    # protected_text には __MATH_0__ などのプレースホルダーが含まれた状態
                    wrapped_lines = wrap_text_by_width(protected_text, wrap_width_px, ax, renderer, font_size, NOTOSERIFJP_FONT_NAME)

                    # プレースホルダーを元の数式に戻す処理
                    sorted_placeholders = sorted(math_placeholders.items(), key=lambda x: len(x[0]), reverse=True)
                    for j, line in enumerate(wrapped_lines):
                        for placeholder, math_expr in sorted_placeholders:
                            if placeholder in line:
                                # cases以外を戻す
                                if not placeholder.startswith('__CASES_'):
                                    line = line.replace(placeholder, math_expr)
                        wrapped_lines[j] = line

                    # 連立方程式（cases環境）を処理
                    def process_cases_environment(cases_text):
                        """\begin{cases}...\end{cases}を連立方程式として処理"""
                        # \begin{cases}と\end{cases}を除去
                        content = cases_text.replace(r'\begin{cases}', '').replace(r'\end{cases}', '').strip()
                        # \\で区切られた式を取得
                        equations = [eq.strip() for eq in content.split(r'\\') if eq.strip()]
                        return equations
                    
                    # 複数行で描画（上端から下に向かって）
                    line_height = 0.2  # 行間の高さ（調整可能、フォントサイズ14ptに合わせて）- さらに広げました
                    current_line_idx = 0
                    for idx, line in enumerate(wrapped_lines):
                        # cases環境のプレースホルダーをチェック
                        cases_match = re.search(r'__CASES_(\d+)__', line)
                        if cases_match:
                            # 連立方程式を処理
                            cases_placeholder = cases_match.group(0)
                            cases_text = math_placeholders.get(cases_placeholder, '')
                            equations = process_cases_environment(cases_text)
                            
                            if len(equations) >= 2:
                                # 問題番号を分離
                                line_without_cases = line.replace(cases_placeholder, '')
                                question_num_match = re.search(r'^\((\d+)\)\s*', line_without_cases)
                                
                                # 中かっこを描画（2行にまたがって）
                                brace_y_top = 1.0 - (current_line_idx * line_height)
                                brace_y_bottom = 1.0 - ((current_line_idx + len(equations) - 1) * line_height)
                                # 中かっこを下の方に配置（中央より少し下）
                                brace_y_center = (brace_y_top + brace_y_bottom) / 2 - 0.05
                                # 中かっこを適切なフォントサイズで描画（さらに小さく）
                                brace_fontsize = int(14 * len(equations) * 1.0)  # 1.2から1.0に変更してさらに小さく


                                brace_x = 0.01
                                if question_num_match:
                                    # 問題番号がある場合、中かっこを問題番号の右側に配置
                                    brace_x = 0.06
                                ax.text(brace_x, brace_y_center, '{', fontsize=brace_fontsize, ha='left', va='center',
                                        family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                                
                                # 問題番号がある場合は描画
                                if question_num_match:
                                    question_num = question_num_match.group(0)
                                    y_pos = 1.0 - (current_line_idx * line_height)
                                    ax.text(0.01, y_pos, question_num, fontsize=14, ha='left', va='top',
                                            family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                                    equation_x_start = brace_x + 0.03
                                else:
                                    equation_x_start = brace_x + 0.03
                                
                                # 各式を縦並びで描画
                                for eq_idx, eq in enumerate(equations):
                                    y_pos = 1.0 - (current_line_idx * line_height)
                                    # 式を$...$で囲む（既に$で囲まれている場合はそのまま）
                                    if not eq.startswith('$'):
                                        eq = '$' + eq + '$'
                                    ax.text(equation_x_start, y_pos, eq, fontsize=14, ha='left', va='top',
                                            family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                                    current_line_idx += 1
                            else:
                                # 通常の行として描画
                                y_pos = 1.0 - (current_line_idx * line_height)
                                display_line = line.replace(cases_placeholder, cases_text)
                                ax.text(0.01, y_pos, display_line, fontsize=14, ha='left', va='top',
                                        family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                                current_line_idx += 1
                        else:
                            # 通常の行を描画
                            y_pos = 1.0 - (current_line_idx * line_height)
                            # $...$で囲まれた部分のみmathtextとして扱い、それ以外は通常のテキストとして描画
                            display_line = line
                            
                            # 残っているプレースホルダーを全て復元（確実に処理するため）
                            # __TEXT_, __LATEX_ENV_, __MATH_などのプレースホルダーが残っている場合
                            for ph, orig_text in sorted_placeholders:
                                if ph in display_line:
                                    # __CASES_は後で処理されるため、ここでは処理しない
                                    if not ph.startswith('__CASES_'):
                                        display_line = display_line.replace(ph, orig_text)
                            
                            # $...$の部分を一時的に保護
                            dollar_placeholders = {}
                            dollar_counter = 0
                            def replace_dollar_for_escape(match):
                                nonlocal dollar_counter
                                placeholder = f"__DOLLAR_ESC_{dollar_counter}__"
                                dollar_placeholders[placeholder] = match.group(0)
                                dollar_counter += 1
                                return placeholder
                            
                            # $...$の部分を保護
                            display_line = re.sub(r'\$[^$]+\$', replace_dollar_for_escape, display_line)
                            # バックスラッシュをエスケープ（matplotlibで正しく表示されるように）
                            # ただし、$...$内のバックスラッシュは既に保護されているので、$...$外のバックスラッシュのみエスケープ
                            display_line = display_line.replace('\\', r'\\')
                            # $...$の部分を元に戻す
                            for ph, dollar_expr in dollar_placeholders.items():
                                display_line = display_line.replace(ph, dollar_expr)

                            
                            ax.text(0.01, y_pos, display_line, fontsize=14, ha='left', va='top', 
                                    family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                            current_line_idx += 1

                    # レイアウトの調整と表示（左上揃えのため、余白を最小限に）
                    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
                    # メモリ削減: DPIを150に下げる
                    plt.savefig(image_buffer, dpi=FIGURE_DPI, format='png', transparent=True)
                finally:
                    # メモリ解放: figureを確実に閉じる
                    plt.close(fig)
                    # 明示的にfigureを削除
                    del fig, ax
                    # ガベージコレクションを実行（頻繁に実行するとパフォーマンスが低下するため、10問ごとにまとめて実行）

                image_buffer.seek(0)
                img = ImageReader(image_buffer)
                
                # メモリ削減: ImageReader使用後、バッファをクリア
                # (ただし、PDFに描画するまで必要なので、ここではクリアしない)

                # --- 3. 配置座標の計算 (px指定ベース) ---
                col = k % num_columns
                row = k // num_columns
                
                # 行の基準高さ
                # 1枚目（i < 10）のときは112pxから、2枚目以降は余白を大きめに取って上から始める
                if i < questions_per_page:
                    current_y_from_top = 112 + (row * 140)
                else:
                    # 2枚目以降は余白を大きめに取る（上から80px）
                    current_y_from_top = 80 + (row * 140)
                base_y = A4_HEIGHT - current_y_from_top
                
                # 列の開始位置 (1列目32px, 2列目は300pxほど右へ)
                base_x = 32 + (col * 280)

                # --- 4. 描画実行 ---
                
                # あいことばの描画（aikotoba_modeがTrueのときのみ）
                question_x = base_x  # デフォルトは左端
                if aikotoba_mode:
                    # 合言葉の長さが問題数より大きい場合のIndexErrorを防ぐ
                    if i in q_num_ai:
                        aikotoba_index = q_num_ai.index(i)
                        if aikotoba_index < len(aikotoba):
                            label_text = aikotoba[aikotoba_index]
                        else:
                            label_text = hiragana[rd.randint(0,len(hiragana)-1)]
                    else:
                        label_text = hiragana[rd.randint(0,len(hiragana)-1)]
                    print("aikotoba:"+str(aikotoba))
                    print("q_num_ai:"+str(q_num_ai))
                    print("i:"+str(i))
                    p.setFont('NotoSansJP-Bold', 12)
                    p.setFillColor(aikotoba_color)
                    p.drawString(base_x, base_y, label_text)

                    # 問題画像の描画 (あいことばの右)
                    label_width = p.stringWidth(label_text, 'NotoSansJP-Bold', 12)
                    # たて1列のときはスペースを狭める（8px → 4px）、それ以外は8px
                    spacing = 4 if layout == "one_column" else 8
                    question_x = base_x + label_width + spacing
                elif layout == "one_column":
                    # あいことばなし・たて1列のとき、base_xから左に16pxずらす
                    # （あいことばありのときのひらがな1文字分（約12px）+ スペース（4px）= 16px）
                    question_x = base_x - 16
                
                # 画像の高さ調整: あいことばの上端と問題文の上端を揃える
                # ReportLabのdrawStringはベースラインで描画するため、文字の上端を計算
                # NotoSansJP-Bold 12ptの場合、上昇分（ascent）は約9pt
                font_size = 12
                font_ascent = 9  # フォントの上昇分（ascent）
                img_w, img_h = question_img_w, 110 # 表示サイズ
                
                # あいことばの上端 = base_y + font_ascent
                # 画像の上端をあいことばの上端に合わせる
                # drawImageのy座標は画像の左下なので、上端を合わせるには img_h を引く
                question_y = base_y + font_ascent - img_h
                p.drawImage(img, x=question_x, y=question_y, width=img_w, height=img_h, mask='auto')

                k += 1

            if aikotoba_mode:
                p.showPage()
                p.setFont('NotoSansJP-Bold', font_size)
                p.drawString(32, 800, '次の答えになる問題の文字を並べてできる言葉は？')
                p.setStrokeColor(HexColor('#4D74B2'))
                
                # 線の太さを設定 (1px相当)
                p.setLineWidth(1)
                
                # 横線を引く
                line_x_start = 24
                line_x_end = line_x_start + 547
                line_y = 792  # タイトルの下
                
                p.line(line_x_start, line_y, line_x_end, line_y)
                
                # 塗りつぶし色を黒に戻しておく（後の描画に影響しないよう）
                p.setStrokeColor('black')
                    
                k = 0
                # 合言葉の長さが問題数より大きい場合、q_num_aiの長さに制限
                # q_num_aiは既にmin(len(aikotoba), len(questions))に制限されている
                for i in range(len(q_num_ai)):
                    if i%20 == 0 and i != 0:
                        p.showPage()
                        p.setFont('NotoSansJP-Bold', font_size)
                        p.drawString(32, 800, '次の答えになる問題の文字を並べてできる言葉は？')
                        p.setStrokeColor(HexColor('#4D74B2'))

                        # 2. 線の太さを設定 (1px相当)
                        p.setLineWidth(1)

                        # 3. 横線を引く (x1, y1, x2, y2)
                        # 例: 左端から24pxの位置から開始、長さ547px
                        line_x_start = 24
                        line_x_end = line_x_start + 547
                        line_y = 792 # タイトル画像や文字の下あたりに調整

                        p.line(line_x_start, line_y, line_x_end, line_y)

                        # 塗りつぶし色を黒に戻しておく（後の描画に影響しないよう）
                        p.setStrokeColor('black')

                        k = 0


                    image_buffer = io.BytesIO()

                    fig, ax = plt.subplots(figsize=(4, 0.5)) # グラフのサイズを設定
                    try:
                        ax.axis("off")

                        # f文字列を使わず、文字列結合で処理することでLaTeXコマンドのエスケープを保持
                        # 合言葉の長さが問題数より大きい場合のIndexErrorを防ぐ
                        if i < len(q_num_ai) and q_num_ai[i] < len(answers):
                            answer_text_with_colon = answers[q_num_ai[i]] + " :"
                        else:
                            # 範囲外の場合は空文字列またはデフォルト値を設定
                            answer_text_with_colon = " :"
                        ax.text(0.01, 0, answer_text_with_colon, fontsize=10, ha='left', va='center')
                        #ax.text(0.5, 0.5, questions[i], fontsize=10, ha='center', va='center')
                        

                        # --- レイアウトの調整と表示 ---
                        plt.tight_layout() # レイアウトを自動調整

                        # メモリ削減: DPIを150に下げる
                        plt.savefig(image_buffer, dpi=FIGURE_DPI, format='png')
                    finally:
                        # メモリ解放: figureを確実に閉じる
                        plt.close(fig)
                        gc.collect()  # ガベージコレクションを実行

                    image_buffer.seek(0)
                    img = ImageReader(image_buffer)

                    p.drawImage(img, x=10, y=750-37.5*k, width=300, height=37.5)

                    k += 1


            p.showPage()
            p.setFont('NotoSansJP-Bold', font_size)
            # 「答え」が見切れないようにy座標を調整（800から790に変更）
            p.drawString(32, 800, '答え')
            p.setStrokeColor(HexColor('#4D74B2'))

            # 線の太さを設定 (1px相当)
            p.setLineWidth(1)

            # 横線を引く
            line_x_start = 24
            line_x_end = line_x_start + 547
            line_y = 792  # タイトルの下

            p.line(line_x_start, line_y, line_x_end, line_y)

            # 塗りつぶし色を黒に戻しておく（後の描画に影響しないよう）
            p.setStrokeColor('black')

            k = 0
            for i in range(len(answers)):
                if layout == "one_column":
                    if i%10 == 0 and i != 0:
                        p.showPage()
                        p.setFont('NotoSansJP-Bold', font_size)
                        # 「答え」が見切れないようにy座標を調整（800から790に変更）
                        p.drawString(32, 800, '答え')
                        p.setStrokeColor(HexColor('#4D74B2'))

                        # 線の太さを設定 (1px相当)
                        p.setLineWidth(1)

                        # 横線を引く
                        line_x_start = 24
                        line_x_end = line_x_start + 547
                        line_y = 792  # タイトルの下

                        p.line(line_x_start, line_y, line_x_end, line_y)

                        # 塗りつぶし色を黒に戻しておく（後の描画に影響しないよう）
                        p.setStrokeColor('black')
                        k = 0
                else:
                    if i%40 == 0 and i != 0:
                        p.showPage()
                        p.setFont('NotoSansJP-Bold', font_size)
                        # 「答え」が見切れないようにy座標を調整（800から790に変更）
                        p.drawString(32, 800, '答え')
                        p.setStrokeColor(HexColor('#4D74B2'))

                        # 線の太さを設定 (1px相当)
                        p.setLineWidth(1)

                        # 横線を引く
                        line_x_start = 24
                        line_x_end = line_x_start + 547
                        line_y = 792  # タイトルの下

                        p.line(line_x_start, line_y, line_x_end, line_y)

                        # 塗りつぶし色を黒に戻しておく（後の描画に影響しないよう）
                        p.setStrokeColor('black')
                        k = 0

                # --- 答え画像の生成 (問題文と同じロジックを使用) ---
                # layout == "one_column" のときは答えも1列・横長にする
                if layout == "one_column":
                    answer_figsize = (14, 2)
                    answer_img_w = 700  # 元の約6倍の横幅相当
                    answers_per_row = 1
                else:
                    answer_figsize = (4, 2)
                    answer_img_w = 200
                    answers_per_row = 4
                image_buffer = io.BytesIO()
                # figsizeは表示サイズに合わせて調整 
                fig, ax = plt.subplots(figsize=answer_figsize)
                try:
                    ax.axis("off")
                    # 左上揃えのための設定
                    ax.set_xlim(0, 1)
                    ax.set_ylim(0, 1)

                    bg_color = '#A500A5'
                    fig.patch.set_facecolor(bg_color) # 図全体の背景
                    ax.set_facecolor(bg_color)
                    
                    # mathtextの設定を確実に適用（NotoSerifJPを使用）
                    plt.rcParams['text.usetex'] = False
                    plt.rcParams['font.family'] = NOTOSERIFJP_FONT_NAME
                    plt.rcParams['mathtext.fontset'] = 'cm'

                    # 数式を含むテキストの処理
                    answer_number = f"({i+1}) "
                    answer_text_content = answer_number + answers[i]
                    jap_answer_text = jap_tex(answer_text_content)
                    
                    # テキストを改行する（TeXの数式を壊さないように注意）
                    # 幅を指定して改行（問題文と同じ文字数目安を利用）
                    max_width = question_max_width  # 1行の最大文字数（調整可能）
                    
                    # テキストを改行（$...$の数式は壊さないように処理）
                    # まず、数式部分を一時的に置き換えて保護
                    math_placeholders = {}
                    protected_text = jap_answer_text
                    math_counter = 0
                    
                    # $...$の数式を一時的に置き換え
                    def replace_math(match):
                        nonlocal math_counter, math_placeholders
                        placeholder = f"__MATH_{math_counter}__"
                        math_placeholders[placeholder] = match.group(0)
                        math_counter += 1
                        return placeholder
                    
                    protected_text = re.sub(r'\$[^$]+\$', replace_math, protected_text)
                    
                    # textwrapで改行する前に、プレースホルダーが壊れないように保護
                    # プレースホルダーを1文字のマーカーに置き換え（文字数カウントを正確にするため）
                    short_placeholders = {}
                    short_counter = 0
                    marker_start = 0xE000  # 私用領域の開始
                    for ph in sorted(math_placeholders.keys(), key=len, reverse=True):
                        if ph in protected_text:
                            short_ph = chr(marker_start + short_counter)
                            short_placeholders[short_ph] = ph
                            protected_text = protected_text.replace(ph, short_ph)
                            short_counter += 1
                    
                    # textwrapで改行（数式部分は保護されている）
                    wrapped_text = textwrap.fill(protected_text, width=max_width, break_long_words=True)
                    wrapped_lines = wrapped_text.split('\n')
                    
                    # 短いプレースホルダー（1文字マーカー）を直接実際の数式に置き換える
                    for short_ph, original_ph in short_placeholders.items():
                        actual_expr = math_placeholders.get(original_ph, original_ph)
                        for j, line in enumerate(wrapped_lines):
                            wrapped_lines[j] = line.replace(short_ph, actual_expr)
                    
                    # 数式のプレースホルダーを元に戻す
                    sorted_placeholders = sorted(math_placeholders.items(), key=lambda x: len(x[0]), reverse=True)
                    for j, line in enumerate(wrapped_lines):
                        for placeholder, math_expr in sorted_placeholders:
                            if placeholder in line:
                                line = line.replace(placeholder, math_expr)
                        wrapped_lines[j] = line
                    
                    # 複数行で描画（上端から下に向かって）
                    line_height = 0.2  # 行間の高さ（問題文と揃える）
                    current_line_idx = 0
                    for idx, line in enumerate(wrapped_lines):
                        # 通常の行を描画
                        y_pos = 1.0 - (current_line_idx * line_height)
                        display_line = line
                        
                        # 残っているプレースホルダーを全て復元（確実に処理するため）
                        for ph, orig_text in sorted_placeholders:
                            if ph in display_line:
                                display_line = display_line.replace(ph, orig_text)
                        
                        # $...$の部分を一時的に保護
                        dollar_placeholders = {}
                        dollar_counter = 0
                        def replace_dollar_for_escape(match):
                            nonlocal dollar_counter
                            placeholder = f"__DOLLAR_ESC_{dollar_counter}__"
                            dollar_placeholders[placeholder] = match.group(0)
                            dollar_counter += 1
                            return placeholder
                        
                        # $...$の部分を保護
                        display_line = re.sub(r'\$[^$]+\$', replace_dollar_for_escape, display_line)
                        # バックスラッシュをエスケープ（matplotlibで正しく表示されるように）
                        display_line = display_line.replace('\\', r'\\')
                        # $...$の部分を元に戻す
                        for ph, dollar_expr in dollar_placeholders.items():
                            display_line = display_line.replace(ph, dollar_expr)

                        
                        ax.text(0.01, y_pos, display_line, fontsize=14, ha='left', va='top', 
                                family=NOTOSERIFJP_FONT_NAME, transform=ax.transAxes)
                        current_line_idx += 1

                    # レイアウトの調整と表示（左上揃えのため、余白を最小限に）
                    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
                    # メモリ削減: DPIを150に下げる
                    plt.savefig(image_buffer, dpi=FIGURE_DPI, format='png', transparent=True)
                finally:
                    # メモリ解放: figureを確実に閉じる
                    plt.close(fig)
                    # 明示的にfigureを削除
                    del fig, ax
                    # ガベージコレクションを実行（頻繁に実行するとパフォーマンスが低下するため、10問ごとにまとめて実行）

                image_buffer.seek(0)
                img = ImageReader(image_buffer)
                
                # メモリ削減: ImageReader使用後、バッファをクリア
                # (ただし、PDFに描画するまで必要なので、ここではクリアしない)

                if layout == "one_column":
                    # 1列縦並び
                    col = 0
                    row = k
                    answer_x = 24
                    answer_y = 670 - 75 * row
                    p.drawImage(img, x=answer_x, y=answer_y, width=answer_img_w, height=100)
                else:
                    # 横4列で表示（1列目: 10px, 2列目: 150px, 3列目: 290px, 4列目: 430px）
                    # 列幅は約140px（300px / 2列から140px / 4列に変更）
                    col = k % answers_per_row
                    row = k // answers_per_row
                    answer_x = 24 + col * 140
                    answer_y = 670 - 75 * row
                    p.drawImage(img, x=answer_x, y=answer_y, width=answer_img_w, height=100)

                k += 1
            
                

            # Close the PDF object cleanly, and we're done.
            p.showPage()
            p.save()
            
            # メモリ削減: PDF生成完了後、明示的にメモリを解放
            del p
            gc.collect()

            # FileResponse sets the Content-Disposition header so that browsers
            # present the option to save the file.
            buffer.seek(0)

            Log.objects.create(
                title=title,                # 変数の中身を入れる
                num_of_q=len(questions),          # request.GET.get(...)等で取得した値
                layout=layout,         # DBのカラム名=入れたい値
                aikotoba=aikotoba,
                extra_prompt=exp,
                num_of_img=len(image_files),     # 画像・PDFリストの長さを入れるなど
                question_content=response_text,  # response.textではなく、保存済みのresponse_textを使用
                success=True               # 成功したかどうか
            )
            
            # ログ記録後にresponse_textを削除
            del response_text
            
            # PDFファイルのクリーンアップ（Gemini Files APIでアップロードしたファイルを削除）
            if uploaded_files:
                for uploaded_file in uploaded_files:
                    try:
                        genai.delete_file(uploaded_file.name)
                        logger.info(f"[DEBUG] Deleted uploaded file: {uploaded_file.name}")
                    except Exception as e:
                        logger.warning(f"[WARNING] Failed to delete uploaded file {uploaded_file.name}: {str(e)}")

            return FileResponse(buffer, as_attachment=True, filename="プリント.pdf")

        except ValueError as e:
            # エラー時もPDFファイルのクリーンアップを実行
            if 'uploaded_files' in locals():
                for uploaded_file in uploaded_files:
                    try:
                        genai.delete_file(uploaded_file.name)
                        logger.info(f"[DEBUG] Deleted uploaded file (error cleanup): {uploaded_file.name}")
                    except Exception as cleanup_error:
                        logger.warning(f"[WARNING] Failed to delete uploaded file {uploaded_file.name}: {str(cleanup_error)}")
            
            Log.objects.create(
                title="",                # 変数の中身を入れる
                num_of_q=0,          # request.GET.get(...)等で取得した値
                layout="",         # DBのカラム名=入れたい値
                aikotoba="",
                extra_prompt="",
                num_of_img=0,     # 画像リストの長さを入れるなど
                question_content="",
                success=False                # 成功したかどうか
            )
            import traceback
            error_detail = traceback.format_exc()
            print(f"ValueError in aiprint: {error_detail}")  # コンソールに出力
            # エラーメッセージから原因を特定
            error_msg = str(e)
            if 'num_of_q' in error_msg.lower() or 'num_of_q' in error_detail:
                return JsonResponse({
                    'error': 'Invalid num_of_q parameter',
                    'detail': error_msg,
                    'traceback': error_detail
                }, status=400)
            else:
                return JsonResponse({
                    'error': 'Invalid parameter',
                    'detail': error_msg,
                    'traceback': error_detail
                }, status=400)
        except Exception as e:
            # エラー時もメモリ解放を確実に実行
            gc.collect()
            
            # エラー時もPDFファイルのクリーンアップを実行
            if 'uploaded_files' in locals():
                for uploaded_file in uploaded_files:
                    try:
                        genai.delete_file(uploaded_file.name)
                        logger.info(f"[DEBUG] Deleted uploaded file (error cleanup): {uploaded_file.name}")
                    except Exception as cleanup_error:
                        logger.warning(f"[WARNING] Failed to delete uploaded file {uploaded_file.name}: {str(cleanup_error)}")
            
            Log.objects.create(
                title="",                # 変数の中身を入れる
                num_of_q=0,          # request.GET.get(...)等で取得した値
                layout="",         # DBのカラム名=入れたい値
                aikotoba="",
                extra_prompt="",
                num_of_img=0,     # 画像リストの長さを入れるなど
                question_content="",
                success=False                # 成功したかどうか
            )
            # 予期しないエラーが発生した場合、詳細なエラー情報を返す
            import traceback
            error_detail = traceback.format_exc()
            print(f"Error in aiprint: {error_detail}")  # コンソールに出力
            return JsonResponse({
                'error': 'Internal server error',
                'detail': str(e),
                'type': type(e).__name__
            }, status=500)
    else:
        # POST以外のメソッドで来た場合のログとエラー
        print(f"[ERROR] Unexpected request method: {request.method}")
        print(f"[ERROR] Request path: {request.path}")
        print(f"[ERROR] Request GET params: {dict(request.GET)}")
        print(f"[ERROR] Request POST data: {dict(request.POST)}")
        
        return JsonResponse({
            'error': f'Method not allowed: {request.method}. Expected POST.',
            'received_method': request.method,
            'allowed_methods': ['POST']
        }, status=405)