#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MBTI64 Team Builder ユーザーマニュアル PDF 生成スクリプト"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus.flowables import Flowable
import os

# ── フォント設定（日本語対応）──────────────────────────────
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))

FONT_BOLD  = 'HeiseiKakuGo-W5'
FONT_NORMAL = 'HeiseiMin-W3'

# ── カラーパレット（アプリデザインに合わせる）─────────────
C_ACCENT    = colors.HexColor('#6d28d9')
C_ACCENT_BG = colors.HexColor('#ede9fe')
C_ACCENT_S  = colors.HexColor('#8b5cf6')
C_TEXT      = colors.HexColor('#1e293b')
C_TEXT2     = colors.HexColor('#334155')
C_SUB       = colors.HexColor('#475569')
C_MUTED     = colors.HexColor('#64748b')
C_BORDER    = colors.HexColor('#e2e8f0')
C_BORDER2   = colors.HexColor('#cbd5e1')
C_BG        = colors.HexColor('#f8fafc')
C_GREEN     = colors.HexColor('#166534')
C_GREEN_BG  = colors.HexColor('#dcfce7')
C_YELLOW    = colors.HexColor('#92400e')
C_YELLOW_BG = colors.HexColor('#fef3c7')
C_RED       = colors.HexColor('#991b1b')
C_RED_BG    = colors.HexColor('#fee2e2')
C_PURPLE    = colors.HexColor('#5b21b6')
C_PURPLE_BG = colors.HexColor('#ede9fe')
C_WHITE     = colors.white

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm

# ── スタイル定義 ──────────────────────────────────────────
def make_styles():
    s = {}
    s['h_cover_title'] = ParagraphStyle(
        'h_cover_title', fontName=FONT_BOLD, fontSize=26,
        textColor=C_WHITE, leading=36, alignment=TA_CENTER
    )
    s['h_cover_sub'] = ParagraphStyle(
        'h_cover_sub', fontName=FONT_NORMAL, fontSize=13,
        textColor=colors.HexColor('#ddd6fe'), leading=20, alignment=TA_CENTER
    )
    s['h1'] = ParagraphStyle(
        'h1', fontName=FONT_BOLD, fontSize=16,
        textColor=C_WHITE, leading=22, spaceBefore=0, spaceAfter=6,
        leftIndent=0
    )
    s['h2'] = ParagraphStyle(
        'h2', fontName=FONT_BOLD, fontSize=12,
        textColor=C_ACCENT, leading=18, spaceBefore=14, spaceAfter=4
    )
    s['h3'] = ParagraphStyle(
        'h3', fontName=FONT_BOLD, fontSize=10,
        textColor=C_TEXT2, leading=16, spaceBefore=8, spaceAfter=3
    )
    s['body'] = ParagraphStyle(
        'body', fontName=FONT_NORMAL, fontSize=9,
        textColor=C_TEXT, leading=15, spaceBefore=3, spaceAfter=3
    )
    s['body_indent'] = ParagraphStyle(
        'body_indent', fontName=FONT_NORMAL, fontSize=9,
        textColor=C_TEXT, leading=15, spaceBefore=2, spaceAfter=2,
        leftIndent=10
    )
    s['note'] = ParagraphStyle(
        'note', fontName=FONT_NORMAL, fontSize=8,
        textColor=C_SUB, leading=13, spaceBefore=2, spaceAfter=2,
        leftIndent=6
    )
    s['label'] = ParagraphStyle(
        'label', fontName=FONT_BOLD, fontSize=9,
        textColor=C_TEXT2, leading=14
    )
    s['badge'] = ParagraphStyle(
        'badge', fontName=FONT_BOLD, fontSize=9,
        textColor=C_WHITE, leading=14, alignment=TA_CENTER
    )
    s['toc'] = ParagraphStyle(
        'toc', fontName=FONT_NORMAL, fontSize=10,
        textColor=C_TEXT, leading=18, leftIndent=0
    )
    s['toc_num'] = ParagraphStyle(
        'toc_num', fontName=FONT_BOLD, fontSize=10,
        textColor=C_ACCENT, leading=18
    )
    s['footer'] = ParagraphStyle(
        'footer', fontName=FONT_NORMAL, fontSize=8,
        textColor=C_MUTED, leading=12, alignment=TA_CENTER
    )
    s['url'] = ParagraphStyle(
        'url', fontName=FONT_NORMAL, fontSize=8,
        textColor=C_ACCENT_S, leading=13
    )
    return s

ST = make_styles()

# ── カスタム Flowable：色付きブロック ──────────────────────
class ColorBlock(Flowable):
    """背景色付きの四角いブロック"""
    def __init__(self, width, height, bg_color, border_color=None, radius=3):
        super().__init__()
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.border_color = border_color
        self.radius = radius

    def draw(self):
        self.canv.setFillColor(self.bg_color)
        if self.border_color:
            self.canv.setStrokeColor(self.border_color)
            self.canv.setLineWidth(0.5)
        else:
            self.canv.setStrokeColor(self.bg_color)
        self.canv.roundRect(0, 0, self.width, self.height, self.radius, fill=1, stroke=1 if self.border_color else 0)

# ── ヘルパー：セクションヘッダー ──────────────────────────
def section_header(number, title, width):
    """紫背景のセクションヘッダーを返す（Table使用）"""
    num_cell = Paragraph(f'{number}', ParagraphStyle(
        'sh_num', fontName=FONT_BOLD, fontSize=13,
        textColor=colors.HexColor('#ddd6fe'), leading=18, alignment=TA_CENTER
    ))
    title_cell = Paragraph(title, ST['h1'])
    tbl = Table([[num_cell, title_cell]], colWidths=[12*mm, width - 12*mm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_ACCENT),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING',  (0,0), (0,0), 8),
        ('RIGHTPADDING', (0,0), (0,0), 4),
        ('LEFTPADDING',  (1,0), (1,0), 6),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('ROUNDEDCORNERS', [4]),
    ]))
    return tbl

def info_box(title, content_paragraphs, width, bg=None, border=None):
    """情報ボックス（KeepTogetherで改ページ防止）"""
    bg = bg or C_ACCENT_BG
    border = border or C_BORDER2
    rows = [[Paragraph(title, ST['h3'])]]
    for p in content_paragraphs:
        rows.append([p])
    tbl = Table(rows, colWidths=[width])
    style = [
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX',        (0,0), (-1,-1), 0.5, border),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('ROUNDEDCORNERS', [4]),
    ]
    tbl.setStyle(TableStyle(style))
    return KeepTogether(tbl)

def score_badge(score, label, bg, fg):
    return Table([[
        Paragraph(str(score), ParagraphStyle(
            'sb_score', fontName=FONT_BOLD, fontSize=11,
            textColor=fg, leading=14, alignment=TA_CENTER
        )),
        Paragraph(label, ParagraphStyle(
            'sb_label', fontName=FONT_NORMAL, fontSize=8,
            textColor=fg, leading=12, alignment=TA_LEFT
        ))
    ]], colWidths=[12*mm, None])

def step_table(steps, width):
    """ステップ番号付きの手順テーブル"""
    rows = []
    for i, (title, body) in enumerate(steps, 1):
        num = Paragraph(str(i), ParagraphStyle(
            'step_num', fontName=FONT_BOLD, fontSize=10,
            textColor=C_WHITE, leading=14, alignment=TA_CENTER
        ))
        content = [Paragraph(title, ST['h3'])]
        if body:
            content.append(Paragraph(body, ST['note']))
        cell = [num, content]
        rows.append(cell)

    tbl = Table(rows, colWidths=[8*mm, width - 8*mm])
    style = []
    for i in range(len(rows)):
        style += [
            ('BACKGROUND',   (0,i), (0,i), C_ACCENT),
            ('VALIGN',       (0,i), (0,i), 'MIDDLE'),
            ('ALIGN',        (0,i), (0,i), 'CENTER'),
            ('TOPPADDING',   (0,i), (-1,i), 4),
            ('BOTTOMPADDING',(0,i), (-1,i), 4),
            ('LEFTPADDING',  (1,i), (1,i), 6),
        ]
        bg = C_BG if i % 2 == 0 else C_WHITE
        style.append(('BACKGROUND', (1,i), (1,i), bg))
    style += [
        ('BOX',       (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID', (0,0), (-1,-1), 0.3, C_BORDER),
        ('ROUNDEDCORNERS', [3]),
    ]
    tbl.setStyle(TableStyle(style))
    return tbl

# ── ページ装飾（ヘッダー・フッター）─────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    # フッター
    canvas.setFillColor(C_BORDER)
    canvas.rect(MARGIN, 10*mm, w - 2*MARGIN, 0.3, fill=1, stroke=0)
    canvas.setFillColor(C_MUTED)
    canvas.setFont(FONT_NORMAL, 7.5)
    canvas.drawCentredString(w/2, 7*mm, f'MBTI64 Team Builder  操作マニュアル  |  p.{doc.page}')
    canvas.setFillColor(C_ACCENT)
    canvas.setFont(FONT_BOLD, 7.5)
    canvas.drawRightString(w - MARGIN, 7*mm, 'norihikokawabata-oss.github.io/mbti64/team.html')
    canvas.restoreState()

def on_first_page(canvas, doc):
    """表紙はフッターなし"""
    pass

# ── メインビルド ─────────────────────────────────────────
def build_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=20*mm,
        title='MBTI64 Team Builder 操作マニュアル',
        author='norihikokawabata-oss',
        subject='ワークショップ向けチームビルディングツール',
    )
    W = PAGE_W - 2 * MARGIN  # 本文幅
    story = []

    # ════════════════════════════════════════
    # 表紙
    # ════════════════════════════════════════
    # 紫背景バナー
    cover_tbl = Table([[
        Paragraph('MBTI64', ParagraphStyle(
            'cv_app', fontName=FONT_BOLD, fontSize=11,
            textColor=colors.HexColor('#c4b5fd'), leading=16, alignment=TA_CENTER
        )),
        Paragraph('Team Builder', ParagraphStyle(
            'cv_prod', fontName=FONT_BOLD, fontSize=28,
            textColor=C_WHITE, leading=36, alignment=TA_LEFT
        )),
    ]], colWidths=[30*mm, W-30*mm])
    cover_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), C_ACCENT),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
        ('TOPPADDING',   (0,0), (-1,-1), 14),
        ('BOTTOMPADDING',(0,0), (-1,-1), 14),
        ('ROUNDEDCORNERS', [6]),
    ]))
    story.append(Spacer(1, 30*mm))
    story.append(cover_tbl)
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph('操 作 マ ニ ュ ア ル', ParagraphStyle(
        'cv_manual', fontName=FONT_BOLD, fontSize=16,
        textColor=C_ACCENT, leading=22, alignment=TA_CENTER, letterSpacing=4
    )))
    story.append(Spacer(1, 4*mm))
    story.append(HRFlowable(width=W, thickness=1, color=C_BORDER))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'チームのMBTI64コードを入力するだけで、相性・特性・仕事アドバイスを即座に可視化するワークショップ専用ツールです。',
        ParagraphStyle('cv_desc', fontName=FONT_NORMAL, fontSize=10,
                       textColor=C_SUB, leading=16, alignment=TA_CENTER)
    ))
    story.append(Spacer(1, 10*mm))

    # 目次
    toc_data = [
        [Paragraph('目 次', ParagraphStyle('toc_h', fontName=FONT_BOLD, fontSize=12,
                                            textColor=C_ACCENT, leading=18)), ''],
        ['1', '概要とアクセス方法'],
        ['2', '画面構成'],
        ['3', 'メンバーの追加・削除'],
        ['4', 'サブタイプ（A/B/C/D）とは'],
        ['5', 'タブ① レーダーチャート'],
        ['6', 'タブ② 相性マトリクス'],
        ['7', 'タブ③ シミュレーター'],
        ['8', 'タブ④ アドバイス'],
        ['9', '右パネル — チーム分析'],
        ['10', 'データ保存・セッション復元'],
        ['11', 'PNG / JSON エクスポート'],
        ['12', 'よくある質問（FAQ）'],
    ]
    toc_rows = [toc_data[0]]
    for num, title in toc_data[1:]:
        toc_rows.append([
            Paragraph(num, ST['toc_num']),
            Paragraph(title, ST['toc']),
        ])

    toc_tbl = Table(toc_rows, colWidths=[10*mm, W-10*mm])
    toc_tbl.setStyle(TableStyle([
        ('SPAN',         (0,0), (-1,0)),
        ('BACKGROUND',   (0,0), (-1,0), C_BG),
        ('TOPPADDING',   (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0), (-1,-1), 4),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (1,1), (-1,-1), 0.3, C_BORDER),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(toc_tbl)
    story.append(Spacer(1, 8*mm))
    story.append(Paragraph(
        'https://norihikokawabata-oss.github.io/mbti64/team.html',
        ST['url']
    ))
    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 1: 概要とアクセス方法
    # ════════════════════════════════════════
    story.append(section_header('1', '概要とアクセス方法', W))
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('ツールの概要', ST['h2']))
    story.append(Paragraph(
        'MBTI64 Team Builder は、チームメンバーのMBTI64コードを入力するだけで、'
        '相性スコア・特性分析・仕事アドバイスをリアルタイムに表示するワークショップ専用ツールです。'
        'インストール不要で、ブラウザだけで動作します。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    feature_data = [
        ['機 能', '内 容'],
        ['📊 レーダーチャート', '6軸でメンバーの特性を比較（最大5人同時表示）'],
        ['🔥 相性マトリクス',   '全ペアの相性スコアをヒートマップで表示'],
        ['🧪 シミュレーター',   '新メンバー追加前にチームスコアへの影響を予測'],
        ['💼 仕事アドバイス',   '個人の強み・配慮点と、チームへの動的アドバイス'],
        ['📈 チーム分析',       '総合スコア・4特性・サブタイプ分布・警告を表示'],
        ['💾 自動保存',         'ブラウザを閉じても前回のデータを復元できる'],
        ['📤 エクスポート',     'PNG画像・JSONデータとして出力可能'],
    ]
    feature_rows = []
    for i, row in enumerate(feature_data):
        if i == 0:
            feature_rows.append([Paragraph(str(c), ST['label']) for c in row])
        else:
            feature_rows.append([
                Paragraph(row[0], ParagraphStyle('feat_name', fontName=FONT_BOLD, fontSize=9,
                                                  textColor=C_ACCENT, leading=14)),
                Paragraph(row[1], ST['body']),
            ])
    feat_tbl = Table(feature_rows, colWidths=[42*mm, W-42*mm])
    feat_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('TEXTCOLOR',    (0,0), (-1,0), C_WHITE),
        ('FONTNAME',     (0,0), (-1,0), FONT_BOLD),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(feat_tbl)
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('アクセス方法', ST['h2']))
    story.append(Paragraph(
        'PCのブラウザ（Chrome / Edge / Safari）で以下のURLを開いてください。',
        ST['body']
    ))
    story.append(Spacer(1, 2*mm))
    url_tbl = Table([[
        Paragraph('URL', ParagraphStyle('url_l', fontName=FONT_BOLD, fontSize=9,
                                         textColor=C_WHITE, leading=14, alignment=TA_CENTER)),
        Paragraph('https://norihikokawabata-oss.github.io/mbti64/team.html',
                  ParagraphStyle('url_v', fontName=FONT_BOLD, fontSize=9,
                                 textColor=C_ACCENT, leading=14)),
    ]], colWidths=[16*mm, W-16*mm])
    url_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (0,0), C_ACCENT),
        ('BACKGROUND',   (1,0), (1,0), C_ACCENT_BG),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('TOPPADDING',   (0,0), (-1,-1), 7),
        ('BOTTOMPADDING',(0,0), (-1,-1), 7),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(url_tbl)
    story.append(Spacer(1, 2*mm))
    story.append(info_box('💡 推奨環境', [
        Paragraph('・ PCブラウザ推奨（スマートフォンでも動作しますが、横幅が狭いため見づらい場合があります）', ST['note']),
        Paragraph('・ インターネット接続が必要です（Chart.js などのライブラリをCDNから読み込みます）', ST['note']),
        Paragraph('・ データはブラウザのlocalStorageに保存されます（他の端末とは共有されません）', ST['note']),
    ], W))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 2: 画面構成
    # ════════════════════════════════════════
    story.append(section_header('2', '画面構成', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'ツールは3カラムのレイアウトで構成されています。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    layout_data = [
        ['エリア', '幅', '役割'],
        ['① 左サイドバー', '約210px', 'メンバーの追加・削除、サブタイプ凡例'],
        ['② メインエリア', '可変（中央）', '4つのタブ（レーダー/マトリクス/シミュレーター/アドバイス）'],
        ['③ 右パネル', '約212px', 'チーム総合スコア、特性分析、エクスポートボタン'],
    ]
    layout_rows = []
    for i, row in enumerate(layout_data):
        if i == 0:
            layout_rows.append([Paragraph(str(c), ST['label']) for c in row])
        else:
            layout_rows.append([Paragraph(str(c), ST['body']) for c in row])

    lay_tbl = Table(layout_rows, colWidths=[38*mm, 26*mm, W-64*mm])
    lay_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('TEXTCOLOR',    (0,0), (-1,0), C_WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(lay_tbl)
    story.append(Spacer(1, 4*mm))

    # 画面構成の図（テキストベース）
    diagram = Table([
        [Paragraph('┌─────────────────────────────────────────────────────────────┐', ST['note'])],
        [Paragraph('│  MBTI64 Team Builder    ◎ N MEMBERS                Workshop Tool │', ST['note'])],
        [Paragraph('├──────────┬─────────────────────────────────┬─────────────┤', ST['note'])],
        [Paragraph('│          │  レーダー比較 │ 相性マトリクス │ シミュレーター │ アドバイス │ │           │', ST['note'])],
        [Paragraph('│  ①左    ├────────────────────────────────────┤  ③右      │', ST['note'])],
        [Paragraph('│ サイド   │                                    │ パネル     │', ST['note'])],
        [Paragraph('│ バー     │        ② メインエリア              │（スコア    │', ST['note'])],
        [Paragraph('│          │                                    │ 分析）     │', ST['note'])],
        [Paragraph('└──────────┴─────────────────────────────────┴─────────────┘', ST['note'])],
    ], colWidths=[W])
    diagram.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), colors.HexColor('#0f172a')),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('TOPPADDING',   (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0), (-1,-1), 2),
        ('TEXTCOLOR',    (0,0), (-1,-1), colors.HexColor('#94a3b8')),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(diagram)

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 3: メンバーの追加・削除
    # ════════════════════════════════════════
    story.append(section_header('3', 'メンバーの追加・削除', W))
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('MBTI64コードとは', ST['h2']))
    story.append(Paragraph(
        'MBTI64コードは「MBTIの4文字ベースタイプ」＋「ハイフン」＋「サブタイプ（A/B/C/D）」の形式です。',
        ST['body']
    ))
    story.append(Spacer(1, 2*mm))
    code_tbl = Table([
        [Paragraph('例：', ST['label']),
         Paragraph('INTJ', ParagraphStyle('code_base', fontName=FONT_BOLD, fontSize=14,
                                           textColor=C_ACCENT, leading=18)),
         Paragraph('  ー  ', ST['body']),
         Paragraph('A', ParagraphStyle('code_sub', fontName=FONT_BOLD, fontSize=14,
                                        textColor=C_GREEN, leading=18)),
         Paragraph('   ← ベースタイプ(4文字) + サブタイプ(1文字)', ST['note'])],
    ], colWidths=[12*mm, 18*mm, 10*mm, 10*mm, W-50*mm])
    code_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), C_ACCENT_BG),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',   (0,0), (-1,-1), 8),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(code_tbl)
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('有効なベースタイプ一覧（16タイプ）', ST['h3']))
    types_16 = ['INTJ', 'INTP', 'ENTJ', 'ENTP',
                 'INFJ', 'INFP', 'ENFJ', 'ENFP',
                 'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ',
                 'ISTP', 'ISFP', 'ESTP', 'ESFP']
    types_rows = [types_16[i:i+4] for i in range(0, 16, 4)]
    type_data = [[Paragraph(t, ParagraphStyle('t16', fontName=FONT_BOLD, fontSize=10,
                                               textColor=C_ACCENT, leading=14, alignment=TA_CENTER))
                  for t in row] for row in types_rows]
    type_tbl = Table(type_data, colWidths=[W/4]*4)
    type_tbl.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [C_BG, C_WHITE]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('ROUNDEDCORNERS', [3]),
    ]))
    story.append(type_tbl)
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('メンバーの追加手順', ST['h2']))
    steps = [
        ('左サイドバー下部の「＋ メンバーを追加」ボタンをクリックする',
         '入力フォームが開きます。'),
        ('「名前」欄に名前を入力する（最大10文字）',
         '例：田中、山田さん など'),
        ('「MBTI64コード」欄にコードを入力する',
         '例：INTJ-A、ENFP-B など（自動的に大文字に変換されます）'),
        ('「追加」ボタンをクリックする',
         'コードが正しければメンバーカードがサイドバーに追加されます。\n'
         'コードの形式が間違っている場合はエラーメッセージが表示されます。'),
    ]
    story.append(step_table(steps, W))
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('メンバーの削除', ST['h3']))
    story.append(Paragraph(
        'サイドバーの各メンバーカード右端の「×」ボタンをクリックするとそのメンバーが削除されます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))
    story.append(info_box('⚠️ エラーが出る場合', [
        Paragraph('・ コードの形式を確認してください（例：INTJ-A）', ST['note']),
        Paragraph('・ ベースタイプは上記16種類のいずれかである必要があります', ST['note']),
        Paragraph('・ サブタイプは A / B / C / D のいずれかである必要があります', ST['note']),
        Paragraph('・ ハイフン（-）が必要です（スペースや全角は不可）', ST['note']),
    ], W, bg=C_YELLOW_BG, border=colors.HexColor('#fde68a')))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 4: サブタイプ
    # ════════════════════════════════════════
    story.append(section_header('4', 'サブタイプ（A/B/C/D）とは', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'MBTI64のサブタイプは「5軸目（主導 / 支援）」と「6軸目（挑戦 / 慎重）」の組み合わせで決まります。'
        'サブタイプによって相性スコアに±10点の修正が加わります。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    subtype_data = [
        ['サブタイプ', '名称', '特徴', '5軸目', '6軸目'],
        ['A（統率型）', '積極的リーダー', 'ぐいぐい引っ張り、新しいことに挑戦するタイプ', '主導', '挑戦'],
        ['B（調和型）', '慎重なリーダー', 'リードしつつ、全員の意見を大切にするタイプ', '主導', '慎重'],
        ['C（探求型）', '積極的サポーター', 'サポート役だけど新しいアイデアを出すタイプ', '支援', '挑戦'],
        ['D（慎重型）', '着実なサポーター', '確認を怠らず、着実にサポートするタイプ', '支援', '慎重'],
    ]
    sub_colors = [C_ACCENT, colors.HexColor('#059669'), colors.HexColor('#d97706'), colors.HexColor('#64748b')]
    sub_rows = []
    for i, row in enumerate(subtype_data):
        if i == 0:
            sub_rows.append([Paragraph(str(c), ParagraphStyle(
                'sub_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
            )) for c in row])
        else:
            sub_rows.append([
                Paragraph(row[0], ParagraphStyle(
                    f'sub_{i}', fontName=FONT_BOLD, fontSize=9,
                    textColor=sub_colors[i-1], leading=14
                )),
                Paragraph(row[1], ST['body']),
                Paragraph(row[2], ST['note']),
                Paragraph(row[3], ST['body']),
                Paragraph(row[4], ST['body']),
            ])
    sub_tbl = Table(sub_rows, colWidths=[24*mm, 24*mm, 60*mm, 18*mm, 18*mm])
    sub_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(sub_tbl)
    story.append(Spacer(1, 4*mm))

    story.append(Paragraph('サブタイプ間の相性修正値', ST['h2']))
    story.append(Paragraph(
        'ベーススコアにサブタイプの組み合わせによる修正値が加算されます（最終スコア = ベース + 修正値、0〜100に丸め）。',
        ST['body']
    ))
    story.append(Spacer(1, 2*mm))
    mod_data = [
        ['組み合わせ', '修正値', '理由'],
        ['A × D、D × A', '−10点', 'どちらが決める？でぶつかりやすい'],
        ['A × A',         '−5点',  '両者ともリーダー気質でぶつかりやすい'],
        ['B × C、C × B', '+8点',  '調和型とアイデア型の理想的補完関係'],
        ['B × B',         '+5点',  '両者ともバランス志向で協調しやすい'],
        ['C × C',         '+5点',  'アイデアを互いに引き出し合える'],
        ['D × D',         '+5点',  '確認を重視する姿勢が共鳴しやすい'],
        ['その他',         '0点',   '修正なし'],
    ]
    mod_rows = []
    for i, row in enumerate(mod_data):
        if i == 0:
            mod_rows.append([Paragraph(str(c), ParagraphStyle(
                'mod_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
            )) for c in row])
        else:
            val = row[1]
            val_color = C_RED if val.startswith('−') else (C_GREEN if val.startswith('+') else C_MUTED)
            mod_rows.append([
                Paragraph(row[0], ST['body']),
                Paragraph(val, ParagraphStyle('mod_val', fontName=FONT_BOLD, fontSize=9,
                                               textColor=val_color, leading=14, alignment=TA_CENTER)),
                Paragraph(row[2], ST['note']),
            ])
    mod_tbl = Table(mod_rows, colWidths=[36*mm, 20*mm, W-56*mm])
    mod_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(mod_tbl)

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 5: レーダーチャート
    # ════════════════════════════════════════
    story.append(section_header('5', 'タブ① レーダーチャート', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'メンバーの6軸特性をレーダーチャートで比較します。最大5人を同時に表示できます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('6軸の意味', ST['h2']))
    axis_data = [
        ['軸', '外寄り（1.0）', '内寄り（0.1〜0.2）'],
        ['E / I', 'E（外向き）に近い', 'I（内向き）に近い'],
        ['S / N', 'S（感覚）に近い',   'N（直感）に近い'],
        ['T / F', 'T（思考）に近い',   'F（感情）に近い'],
        ['J / P', 'J（計画）に近い',   'P（柔軟）に近い'],
        ['主導',  '主導的（A/B）',     '支援的（C/D）'],
        ['挑戦',  '挑戦的（A/C）',     '慎重（B/D）'],
    ]
    ax_rows = []
    for i, row in enumerate(axis_data):
        if i == 0:
            ax_rows.append([Paragraph(str(c), ParagraphStyle(
                'ax_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
            )) for c in row])
        else:
            ax_rows.append([Paragraph(str(c), ST['body']) for c in row])
    ax_tbl = Table(ax_rows, colWidths=[20*mm, 60*mm, 60*mm])
    ax_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(ax_tbl)
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('チャートの見方', ST['h2']))
    story.append(Paragraph(
        '・ 外側に広がるほどその特性が強いことを示します。\n'
        '・ 2人の形が重なっているほど、気持ちが通じやすいペアです。\n'
        '・ チェックボックスで表示/非表示を切り替えられます（最大5人）。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))
    story.append(info_box('💡 インサイトボックス', [
        Paragraph(
            'チャート右下に「最もスコアの低いペア」のインサイトが自動で表示されます。'
            '「→ アドバイスを確認する」リンクからタブ④に直接ジャンプできます。',
            ST['note']
        ),
    ], W))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 6: 相性マトリクス
    # ════════════════════════════════════════
    story.append(section_header('6', 'タブ② 相性マトリクス', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'チーム全員のペア相性スコアを一覧で確認できます。色のヒートマップで一目でわかります。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('スコアの色分け', ST['h2']))
    score_data = [
        ['スコア', '色', '意味'],
        ['90〜100', '紫', '最高の組み合わせ'],
        ['75〜89',  '緑', 'うまく連携できる'],
        ['60〜74',  '黄', '少し配慮が必要'],
        ['〜59',    '赤', '意識的なケアが必要'],
    ]
    score_colors_bg = [C_PURPLE_BG, C_GREEN_BG, C_YELLOW_BG, C_RED_BG]
    score_colors_fg = [C_PURPLE, C_GREEN, C_YELLOW, C_RED]
    sc_rows = [[ Paragraph(str(c), ParagraphStyle(
        'sc_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
    )) for c in score_data[0]]]
    for i, row in enumerate(score_data[1:]):
        sc_rows.append([
            Paragraph(row[0], ParagraphStyle('sc_score', fontName=FONT_BOLD, fontSize=10,
                                              textColor=score_colors_fg[i], leading=14, alignment=TA_CENTER)),
            Paragraph(row[1], ParagraphStyle('sc_color', fontName=FONT_BOLD, fontSize=9,
                                              textColor=score_colors_fg[i], leading=14, alignment=TA_CENTER)),
            Paragraph(row[2], ST['body']),
        ])

    sc_tbl = Table(sc_rows, colWidths=[26*mm, 20*mm, W-46*mm])
    sc_style = [
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]
    for i, bg in enumerate(score_colors_bg):
        sc_style.append(('BACKGROUND', (0, i+1), (1, i+1), bg))
    sc_tbl.setStyle(TableStyle(sc_style))
    story.append(sc_tbl)
    story.append(Spacer(1, 3*mm))
    story.append(info_box('💡 スコアの計算方法', [
        Paragraph('スコア = COMPATデータのベーススコア + サブタイプ修正値（0〜100に丸め）', ST['note']),
        Paragraph('・ best（最高相性）ペア → ベース 92点', ST['note']),
        Paragraph('・ good（良好）ペア    → ベース 78点', ST['note']),
        Paragraph('・ care（要注意）ペア  → ベース 58点', ST['note']),
        Paragraph('・ その他のペア        → ベース 70点', ST['note']),
    ], W))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 7: シミュレーター
    # ════════════════════════════════════════
    story.append(section_header('7', 'タブ③ シミュレーター', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        '新しいメンバーを実際に追加する前に、チームスコアへの影響を事前にシミュレートできます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph('使い方', ST['h2']))
    sim_steps = [
        ('入力欄にシミュレートしたいMBTI64コードを入力する',
         '例：ENFP-B'),
        ('「シミュレート」ボタンをクリックする', ''),
        ('結果を確認する',
         '現在のスコア → 追加後のスコアの変化（+/-）と、各メンバーとの個別相性が表示されます。'),
    ]
    story.append(step_table(sim_steps, W))
    story.append(Spacer(1, 3*mm))
    story.append(info_box('💡 活用のヒント', [
        Paragraph('採用候補者のMBTI64コードを入れると、既存チームへの影響を事前に確認できます。', ST['note']),
        Paragraph('スコアが大きく下がる場合は、その組み合わせの配慮点をタブ④で確認しましょう。', ST['note']),
    ], W))

    story.append(Spacer(1, 6*mm))

    # ════════════════════════════════════════
    # Section 8: アドバイス
    # ════════════════════════════════════════
    story.append(section_header('8', 'タブ④ アドバイス', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        '2カラム構成で「個人アドバイス」と「チームへのアドバイス」を表示します。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('個人アドバイス（左カラム）', ST['h2']))
    adv_data = [
        ['項目', '内容'],
        ['推奨役割（🎯）', 'サブタイプに応じた最適な役割（例：A→プロジェクトリーダー）'],
        ['強み（💪）', 'ベースタイプの得意なこと'],
        ['配慮点（⚠️）', 'チームで意識すべき注意点'],
        ['やる気の源（🔥）', 'そのタイプが力を発揮する動機・環境'],
        ['役割アドバイス', 'サブタイプに応じた具体的なTips'],
    ]
    adv_rows = [[Paragraph(str(c), ParagraphStyle(
        'adv_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
    )) for c in adv_data[0]]]
    for row in adv_data[1:]:
        adv_rows.append([Paragraph(str(c), ST['body']) for c in row])
    adv_tbl = Table(adv_rows, colWidths=[34*mm, W-34*mm])
    adv_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(adv_tbl)
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph('チームへのアドバイス（右カラム）', ST['h2']))
    team_adv = [
        ('📋 会議・ミーティングのコツ',
         'チームのサブタイプ構成に応じて動的に変化します。'
         '（例：Aタイプが多い場合「司会者を持ち回りに」などのアドバイスが表示されます）'),
        ('⚖️ 意思決定プロセスの最適化',
         'T/F比率に応じて「データ重視 / 感情配慮 / バランス型」のアドバイスが表示されます'),
        ('🤝 コンフリクト予防の3つの約束',
         '①意見と人格を分ける　②不満は早めに小さく伝える　③タイプを言い訳にしない'),
    ]
    for title, body in team_adv:
        story.append(KeepTogether([
            Paragraph(title, ST['h3']),
            Paragraph(body, ST['body']),
            Spacer(1, 2*mm),
        ]))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 9: 右パネル
    # ════════════════════════════════════════
    story.append(section_header('9', '右パネル — チーム分析', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'メンバーが2人以上になると右パネルに自動でチーム分析が表示されます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    panel_sections = [
        ('チーム総合スコア', '全メンバー間の相性スコアの平均値（0〜100点）。ワークショップの最初に共有するとアイスブレイクになります。'),
        ('チーム特性（4指標）',
         '心理的安定性（J比率×60 + D比率×40）、社会的多様性（E/Iバランス）、'
         '意思決定バランス（T/Fバランス）、創造性ポテンシャル（N比率×50 + C比率×50）をバーで表示。'),
        ('サブタイプの内訳', 'A/B/C/Dの人数を2×2グリッドで表示。バランスの偏りがひと目でわかります。'),
        ('⚠️ 警告ボックス',
         '・ Aタイプが2人以上 → リーダー権限の衝突に注意\n'
         '・ Dタイプが0人 → 品質確認役を明示的に決めることを推奨\n'
         '・ A/Bタイプが0人 → 意思決定役を決めることを推奨'),
        ('プロジェクトとの相性',
         '新規立ち上げ / 安定運用 / 品質改善のどのフェーズに強いかをバーで表示。'),
        ('要注意ペア', '65点未満のペアを最大2組表示。具体的なアドバイスも添えて表示されます。'),
    ]
    for title, body in panel_sections:
        story.append(KeepTogether([
            Paragraph(title, ST['h3']),
            Paragraph(body, ST['body']),
            Spacer(1, 2*mm),
        ]))

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 10: データ保存・セッション復元
    # ════════════════════════════════════════
    story.append(section_header('10', 'データ保存・セッション復元', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        'メンバーデータはブラウザのlocalStorageに自動保存されます。ページを閉じても次回アクセス時に復元できます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    save_steps = [
        ('自動保存', 'メンバーを追加・削除するたびに自動で保存されます。手動での操作は不要です。'),
        ('次回アクセス時', 'ページを開くと「前回のデータが見つかりました（N人）」というバナーが表示されます。'),
        ('「再開する」をクリック', '前回のメンバー構成が復元されます。'),
        ('「最初から」をクリック', 'データがリセットされ、空の状態で始められます。'),
    ]
    story.append(step_table(save_steps, W))
    story.append(Spacer(1, 3*mm))
    story.append(info_box('⚠️ 注意', [
        Paragraph('・ データはブラウザのlocalStorageに保存されるため、他の端末・ブラウザとは共有されません。', ST['note']),
        Paragraph('・ ブラウザのキャッシュをクリアするとデータが失われます。重要なデータはJSONでエクスポートしてください。', ST['note']),
    ], W, bg=C_YELLOW_BG, border=colors.HexColor('#fde68a')))

    story.append(Spacer(1, 6*mm))

    # ════════════════════════════════════════
    # Section 11: エクスポート
    # ════════════════════════════════════════
    story.append(section_header('11', 'PNG / JSON エクスポート', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        '右パネル下部の「エクスポート」セクションから、現在の分析結果を保存できます。',
        ST['body']
    ))
    story.append(Spacer(1, 3*mm))

    exp_data = [
        ['形式', 'ボタン', '内容', '用途'],
        ['PNG', '📷 PNG保存', '画面全体のスクリーンショット（高解像度2x）', 'ワークショップの記録・共有用'],
        ['JSON', '📄 JSON出力', 'メンバー情報・チームスコア・相性マトリクス・分析値', 'データのバックアップ・再利用'],
    ]
    exp_rows = []
    for i, row in enumerate(exp_data):
        if i == 0:
            exp_rows.append([Paragraph(str(c), ParagraphStyle(
                'exp_h', fontName=FONT_BOLD, fontSize=9, textColor=C_WHITE, leading=14
            )) for c in row])
        else:
            exp_rows.append([Paragraph(str(c), ST['body']) for c in row])
    exp_tbl = Table(exp_rows, colWidths=[14*mm, 26*mm, 70*mm, W-110*mm])
    exp_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), C_ACCENT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',          (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',    (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(exp_tbl)

    story.append(PageBreak())

    # ════════════════════════════════════════
    # Section 12: FAQ
    # ════════════════════════════════════════
    story.append(section_header('12', 'よくある質問（FAQ）', W))
    story.append(Spacer(1, 4*mm))

    faqs = [
        ('Q. MBTI64コードがわかりません。',
         'mbti64の診断ページ（ https://norihikokawabata-oss.github.io/mbti64/ ）で診断できます。'
         '結果画面に「INTJ-A」のような形式でコードが表示されます。'),
        ('Q. メンバーを何人まで追加できますか？',
         '上限はありませんが、レーダーチャートは最大5人まで同時表示できます。'
         '相性マトリクスとシミュレーターは全メンバーに対して機能します。'),
        ('Q. スコアが低くても一緒に働けませんか？',
         'スコアは「傾向」であり、必ずしも一緒に働けないことを意味しません。'
         'むしろ要注意ペアのアドバイスを参考に、コミュニケーション上の配慮を意識することで補えます。'),
        ('Q. データが消えてしまいました。',
         'ブラウザのキャッシュ・履歴の削除でlocalStorageも消える場合があります。'
         '定期的にJSONエクスポートでバックアップを取ることをお勧めします。'),
        ('Q. スマートフォンでも使えますか？',
         '動作はしますが、3カラムレイアウトのため横幅が狭くなります。'
         'ワークショップでの利用はPCブラウザを推奨します。'),
        ('Q. 複数チームのデータを同時に管理できますか？',
         '現在は1チーム分のデータのみ保存できます。'
         '複数チームを扱う場合は、チームごとにJSONエクスポートしてデータを保管してください。'),
        ('Q. MBTIとMBTI64の違いは何ですか？',
         'MBTIは16タイプですが、MBTI64は5軸目（主導/支援）と6軸目（挑戦/慎重）を追加した'
         '64分類です。サブタイプ（A/B/C/D）によってより細かい傾向を把握できます。'),
    ]
    for q, a in faqs:
        story.append(KeepTogether([
            Paragraph(q, ParagraphStyle('faq_q', fontName=FONT_BOLD, fontSize=9,
                                         textColor=C_ACCENT, leading=14, spaceBefore=6)),
            Paragraph(a, ParagraphStyle('faq_a', fontName=FONT_NORMAL, fontSize=9,
                                         textColor=C_TEXT, leading=14, leftIndent=8, spaceAfter=4)),
            HRFlowable(width=W, thickness=0.3, color=C_BORDER),
            Spacer(1, 2*mm),
        ]))

    # ════════════════════════════════════════
    # 奥付
    # ════════════════════════════════════════
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width=W, thickness=1, color=C_BORDER))
    story.append(Spacer(1, 4*mm))
    closing = Table([[
        Paragraph('MBTI64 Team Builder\n操作マニュアル', ParagraphStyle(
            'close_title', fontName=FONT_BOLD, fontSize=10,
            textColor=C_TEXT2, leading=16
        )),
        Paragraph(
            'URL: https://norihikokawabata-oss.github.io/mbti64/team.html\n'
            '作成: norihikokawabata-oss\n'
            '本ツールはワークショップ・チームビルディング用途を目的として作成されています。',
            ParagraphStyle('close_body', fontName=FONT_NORMAL, fontSize=8,
                           textColor=C_MUTED, leading=13)
        ),
    ]], colWidths=[W*0.4, W*0.6])
    closing.setStyle(TableStyle([
        ('VALIGN',       (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING',   (0,0), (-1,-1), 0),
        ('BOTTOMPADDING',(0,0), (-1,-1), 0),
    ]))
    story.append(closing)

    # ── ビルド ──────────────────────────────
    doc.build(story, onFirstPage=on_first_page, onLaterPages=on_page)
    print(f'PDF generated: {output_path}')

if __name__ == '__main__':
    out = r'C:\Users\norih\mbti64\MBTI64_TeamBuilder_Manual.pdf'
    build_pdf(out)
