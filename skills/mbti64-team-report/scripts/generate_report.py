#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MBTI64 チーム分析レポート PDF 生成スクリプト
Usage:
  python generate_report.py --members "田中:INTJ-A,山田:ENFP-B" --output report.pdf
"""

import argparse
import sys
import os
import math
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# ── フォント ──────────────────────────────────────────
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))
FONT_B = 'HeiseiKakuGo-W5'
FONT_N = 'HeiseiMin-W3'

# ── カラー ─────────────────────────────────────────────
C_ACCENT    = colors.HexColor('#6d28d9')
C_ACCENT_BG = colors.HexColor('#ede9fe')
C_TEXT      = colors.HexColor('#1e293b')
C_TEXT2     = colors.HexColor('#334155')
C_SUB       = colors.HexColor('#475569')
C_MUTED     = colors.HexColor('#64748b')
C_BORDER    = colors.HexColor('#e2e8f0')
C_BORDER2   = colors.HexColor('#cbd5e1')
C_BG        = colors.HexColor('#f8fafc')
C_WHITE     = colors.white
C_GREEN     = colors.HexColor('#059669')
C_GREEN_BG  = colors.HexColor('#d1fae5')
C_YELLOW    = colors.HexColor('#d97706')
C_YELLOW_BG = colors.HexColor('#fef3c7')
C_RED       = colors.HexColor('#dc2626')
C_RED_BG    = colors.HexColor('#fee2e2')
C_PURPLE    = colors.HexColor('#5b21b6')
C_PURPLE_BG = colors.HexColor('#ede9fe')

MEMBER_COLORS = [
    ('#6d28d9', '#8b5cf6'), ('#0ea5e9', '#38bdf8'),
    ('#059669', '#34d399'), ('#d97706', '#fbbf24'),
    ('#dc2626', '#f87171'), ('#7c3aed', '#a78bfa'),
]

PAGE_W, PAGE_H = A4
MARGIN = 16 * mm

# ── MBTI64 相性データ ──────────────────────────────────
COMPAT = {
    'INTJ': {'best': ['ENFP','ENTP'], 'good': ['INFJ','ENTJ','INTP'], 'care': ['ESFP','ESFJ'],
             'note': '知的な刺激と深い理解を共有できる相手とベストマッチ。感情優先タイプとは価値観のズレが生じやすい。'},
    'INTP': {'best': ['ENTJ','ENFJ'], 'good': ['INTJ','ENTP','INFJ'], 'care': ['ESFJ','ESTJ'],
             'note': '論理を共に楽しめる相手が最高。組織や規律を重んじるタイプとは衝突しやすい。'},
    'ENTJ': {'best': ['INTP','INFP'], 'good': ['INTJ','ENTP','ENFJ'], 'care': ['ISFP','ISFJ'],
             'note': '対等に議論し補い合える相手に惹かれる。感情や調和を優先する相手には圧が強すぎることも。'},
    'ENTP': {'best': ['INFJ','INTJ'], 'good': ['ENTJ','ENFP','INTP'], 'care': ['ISFJ','ESTJ'],
             'note': '深みと洞察を持つ相手との化学反応が最高。ルールや慣習を重んじるタイプとは長期的に摩擦が生まれやすい。'},
    'INFJ': {'best': ['ENTP','ENFP'], 'good': ['INFP','INTJ','ENFJ'], 'care': ['ESTP','ESTJ'],
             'note': 'ビジョンと感受性を分かち合える相手に最も安らぐ。現実主義・行動最優先タイプとは疲れやすい。'},
    'INFP': {'best': ['ENFJ','ENTJ'], 'good': ['INFJ','ENFP','INTP'], 'care': ['ESTJ','ESTP'],
             'note': '成長を共に目指せる相手と深い絆が生まれる。管理・効率優先タイプとは価値観の差が大きい。'},
    'ENFJ': {'best': ['INFP','INTP'], 'good': ['INFJ','ENFP','ENTJ'], 'care': ['ISTP','ISTJ'],
             'note': '自分が成長させられる相手に情熱が燃える。独立を好みあまり関わりを求めないタイプとは欲求不満になりがち。'},
    'ENFP': {'best': ['INFJ','INTJ'], 'good': ['ENFJ','ENTP','INFP'], 'care': ['ISTJ','ISFJ'],
             'note': '奥深さと洞察を持つ相手との組み合わせが最高。慣例と安定を最優先するタイプとは自由度で衝突しやすい。'},
    'ISTJ': {'best': ['ESFP','ESTP'], 'good': ['ISFJ','ESTJ','ISTP'], 'care': ['ENFP','INFP'],
             'note': 'お互いの強みが補い合う相性。理想や変化を追い求めるタイプとは生活スタイルで摩擦が起きやすい。'},
    'ISFJ': {'best': ['ESFP','ESTP'], 'good': ['ISTJ','ESFJ','ISFP'], 'care': ['ENTP','ENFP'],
             'note': '安定と温かさを共有できる相手が最高。新奇性と議論を好むタイプとは心地よさの基準がかみ合いにくい。'},
    'ESTJ': {'best': ['ISFP','ISTP'], 'good': ['ISTJ','ESFJ','ESTP'], 'care': ['INFP','INFJ'],
             'note': '互いの異なる強みで補い合える相性。内面や感情を重んじる相手には態度が硬く映ることも。'},
    'ESFJ': {'best': ['ISFP','ISTP'], 'good': ['ISFJ','ESTJ','ESFP'], 'care': ['INTP','INTJ'],
             'note': '思いやりを互いに分かち合える相手とベスト。論理・分析を優先しすぎるタイプとは温度差を感じやすい。'},
    'ISTP': {'best': ['ESFJ','ESTJ'], 'good': ['ISTJ','ISFP','ESTP'], 'care': ['ENFJ','INFJ'],
             'note': '実践の場で互いに尊重できる相性が最高。感情や繋がりを強く求めるタイプとはペースが合いにくい。'},
    'ISFP': {'best': ['ENFJ','ENTJ'], 'good': ['ESFJ','ISTP','ESFP'], 'care': ['ESTJ','ENTJ'],
             'note': '自分を大切にし成長させてくれる相手に惹かれる。管理や批判が強いタイプとは傷つきやすい。'},
    'ESTP': {'best': ['ISFJ','ISTJ'], 'good': ['ISTP','ESFP','ESTJ'], 'care': ['INFJ','INTJ'],
             'note': '安定と行動力が合わさる組み合わせがベスト。深い内省や長期ビジョンを重んじるタイプとは即興力でかみ合いにくい。'},
    'ESFP': {'best': ['ISFJ','ISTJ'], 'good': ['ESFJ','ISTP','ESTP'], 'care': ['INTJ','INFJ'],
             'note': '誠実さと楽しさを分かち合える相手が最高。戦略的で感情表現の少ないタイプとは温度差を感じやすい。'},
}

WORK_STYLE = {
    'INTJ': {'strength': '長期戦略の構築・複雑な問題の構造化', 'caution': '感情表現が少なく冷たく見られやすい',     'motivation': '自律性・成果への裁量権・知的な挑戦'},
    'INTP': {'strength': '深い分析・理論の探求・問題の本質を見抜く', 'caution': '細かいルールや締め切りへの対応が苦手', 'motivation': '知的自由・正解を探す過程'},
    'ENTJ': {'strength': '組織のリード・決断力・目標達成への推進力', 'caution': '強引に映ることがあり、感情への配慮が必要', 'motivation': '権限・大きな目標・明確な成果'},
    'ENTP': {'strength': '創造的な問題解決・議論・新アイデアの提案', 'caution': '議論が目的化し実行が遅れることがある',   'motivation': '知的刺激・議論の機会・変化'},
    'INFJ': {'strength': '深い洞察・長期ビジョン・人の本質を見る力', 'caution': '完璧主義で自分を追い込みやすい',       'motivation': '意味のある仕事・深い人間関係'},
    'INFP': {'strength': '価値観に基づく行動・共感力・創造的な表現', 'caution': '批判に傷つきやすく、対立を避けすぎることも', 'motivation': '自分の価値観に沿った仕事・成長の実感'},
    'ENFJ': {'strength': '人を動かす力・チームの雰囲気づくり・教育', 'caution': '自分を後回しにしすぎて燃え尽きやすい',  'motivation': '誰かの成長に貢献できる実感'},
    'ENFP': {'strength': 'アイデア・人を巻き込む力・可能性の探求',   'caution': '飽きやすく詰めが甘くなることがある',   'motivation': '新しい挑戦・仲間との共感・自由な環境'},
    'ISTJ': {'strength': '正確性・計画の遵守・信頼性',               'caution': '変化への適応に時間がかかる',           'motivation': '明確なルールと確かな成果・責任ある役割'},
    'ISFJ': {'strength': 'チームへの気配り・着実な実行・記憶力',     'caution': '衝突を避けすぎて意見を言えないことも',   'motivation': '感謝される実感・調和・安定した環境'},
    'ESTJ': {'strength': '組織運営・ルール整備・効率化',             'caution': '態度が硬く映ることがある',             'motivation': '明確な役割・結果・秩序ある環境'},
    'ESFJ': {'strength': 'チームの雰囲気づくり・サポート・協調',     'caution': '批判を個人攻撃と受け取りやすい',         'motivation': '感謝・調和・チームへの貢献'},
    'ISTP': {'strength': '実践的な問題解決・冷静な判断・技術的スキル', 'caution': '感情表現が少なく連携が薄く見られることも', 'motivation': '実際に手を動かす仕事・自律性'},
    'ISFP': {'strength': '細やかな観察力・美的センス・サポート',     'caution': '批判に傷つきやすい・自己主張が苦手',     'motivation': '自分らしさを活かせる環境・穏やかな関係'},
    'ESTP': {'strength': '即断即決・状況への適応力・行動力',         'caution': '長期計画や抽象的な概念への対応が苦手',   'motivation': 'スピード感・即効性のある成果・現場'},
    'ESFP': {'strength': '場を盛り上げる力・人との連携・柔軟性',     'caution': '計画を立てて進めることが苦手',           'motivation': '楽しい雰囲気・みんなとの共同作業'},
}

ROLE_ADVICE = {
    'A': {'role': 'プロジェクトリーダー・意思決定役', 'tip': '方向性を決める場面で力を発揮します。決める前にDタイプに確認の時間を与えると◎'},
    'B': {'role': 'ファシリテーター・橋渡し役',       'tip': '異なる意見をまとめるのが得意です。会議の進行役として最適です'},
    'C': {'role': 'アイデア出し・新規提案担当',        'tip': '枠にとらわれないアイデアが強み。企画初期フェーズで真価を発揮します'},
    'D': {'role': '品質管理・レビュー担当',            'tip': '見落としを防ぐチェック役として最適。リリース前の最終確認を任せると安心です'},
}

SUBTYPE_MODS = {
    'A-D': -10, 'D-A': -10, 'A-A': -5,
    'B-C': +8,  'C-B': +8,
    'B-B': +5,  'C-C': +5,  'D-D': +5,
}

VALID_BASES = set(COMPAT.keys())

# ── スコア計算 ─────────────────────────────────────────
def calc_base_score(t1, t2):
    if t1 == t2:
        return 78
    c = COMPAT.get(t1, {})
    if t2 in c.get('best', []):
        return 92
    if t2 in c.get('good', []):
        return 78
    if t2 in c.get('care', []):
        return 58
    return 70

def calc_compat(code1, code2):
    b1, s1 = code1[:4], code1[5]
    b2, s2 = code2[:4], code2[5]
    base = calc_base_score(b1, b2)
    mod = SUBTYPE_MODS.get(f'{s1}-{s2}', 0)
    return min(100, max(0, base + mod))

def calc_team_score(members):
    if len(members) < 2:
        return 0
    scores = []
    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            scores.append(calc_compat(members[i]['code'], members[j]['code']))
    return round(sum(scores) / len(scores))

def calc_metrics(members):
    n = len(members)
    if n == 0:
        return {}
    bases = [m['code'][:4] for m in members]
    subs  = [m['code'][5]  for m in members]
    j_cnt = sum(1 for b in bases if b[3] == 'J')
    d_cnt = sum(1 for s in subs  if s == 'D')
    e_cnt = sum(1 for b in bases if b[0] == 'E')
    t_cnt = sum(1 for b in bases if b[2] == 'T')
    n_cnt = sum(1 for b in bases if b[1] == 'N')
    c_cnt = sum(1 for s in subs  if s == 'C')
    stability  = round(j_cnt / n * 60 + d_cnt / n * 40)
    diversity  = round(100 - abs(e_cnt / n - 0.5) * 200)
    dec_balance= round(100 - abs(t_cnt / n - 0.5) * 200)
    creative   = round(n_cnt / n * 50 + c_cnt / n * 50)
    return {
        'stability':   stability,
        'diversity':   diversity,
        'dec_balance': dec_balance,
        'creative':    creative,
    }

# ── パーサー ───────────────────────────────────────────
def parse_members(raw: str):
    """
    "田中:INTJ-A,山田:ENFP-B" 形式をパースして
    [{'name': '田中', 'code': 'INTJ-A'}, ...] を返す
    """
    members = []
    for chunk in raw.split(','):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ':' in chunk:
            name, code = chunk.split(':', 1)
        else:
            parts = chunk.split()
            if len(parts) < 2:
                raise ValueError(f'パース失敗: "{chunk}"')
            name, code = parts[0], parts[1]
        name = name.strip()
        code = code.strip().upper()
        # バリデーション
        if len(code) != 6 or code[4] != '-' or code[:4] not in VALID_BASES or code[5] not in 'ABCD':
            raise ValueError(f'不正なMBTI64コード: "{code}" (例: INTJ-A)')
        members.append({'name': name, 'code': code})
    return members

# ── PDF スタイル ────────────────────────────────────────
def make_styles():
    s = {}
    def ps(name, **kw):
        return ParagraphStyle(name, **kw)
    s['h1']   = ps('h1',   fontName=FONT_B, fontSize=15, textColor=C_WHITE,  leading=22)
    s['h2']   = ps('h2',   fontName=FONT_B, fontSize=11, textColor=C_ACCENT, leading=17, spaceBefore=10, spaceAfter=4)
    s['h3']   = ps('h3',   fontName=FONT_B, fontSize=9,  textColor=C_TEXT2,  leading=15, spaceBefore=6,  spaceAfter=2)
    s['body'] = ps('body', fontName=FONT_N, fontSize=9,  textColor=C_TEXT,   leading=15, spaceBefore=2,  spaceAfter=2)
    s['note'] = ps('note', fontName=FONT_N, fontSize=8,  textColor=C_SUB,    leading=13, spaceBefore=1,  spaceAfter=1)
    s['ctr']  = ps('ctr',  fontName=FONT_B, fontSize=9,  textColor=C_TEXT,   leading=14, alignment=TA_CENTER)
    s['small']= ps('small',fontName=FONT_N, fontSize=7.5,textColor=C_MUTED,  leading=12, alignment=TA_CENTER)
    s['cover_title'] = ps('ct', fontName=FONT_B, fontSize=24, textColor=C_WHITE,  leading=32, alignment=TA_CENTER)
    s['cover_sub']   = ps('cs', fontName=FONT_N, fontSize=11, textColor=colors.HexColor('#ddd6fe'), leading=18, alignment=TA_CENTER)
    s['footer'] = ps('ft', fontName=FONT_N, fontSize=7.5, textColor=C_MUTED, leading=12, alignment=TA_CENTER)
    return s

ST = make_styles()

def section_header(number, title, width):
    num_p = Paragraph(str(number), ParagraphStyle('shn', fontName=FONT_B, fontSize=12, textColor=colors.HexColor('#ddd6fe'), leading=18, alignment=TA_CENTER))
    ttl_p = Paragraph(title, ST['h1'])
    tbl = Table([[num_p, ttl_p]], colWidths=[10*mm, width - 10*mm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_ACCENT),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING',  (0,0), (0,0), 6),
        ('LEFTPADDING',  (1,0), (1,0), 6),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 6),
    ]))
    return tbl

def info_box(title, items, width, bg=None, border=None):
    bg = bg or C_ACCENT_BG
    border = border or C_BORDER2
    rows = [[Paragraph(title, ST['h3'])]]
    for p in items:
        rows.append([p])
    tbl = Table(rows, colWidths=[width])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX',        (0,0), (-1,-1), 0.5, border),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING',   (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0), (-1,-1), 4),
    ]))
    return KeepTogether(tbl)

def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(C_BORDER)
    canvas.rect(MARGIN, 9*mm, w - 2*MARGIN, 0.3, fill=1, stroke=0)
    canvas.setFillColor(C_MUTED)
    canvas.setFont(FONT_N, 7.5)
    canvas.drawCentredString(w/2, 6.5*mm, f'MBTI64 Team Analysis Report  |  p.{doc.page}')
    canvas.restoreState()

def on_first_page(canvas, doc):
    pass

# ── スコアの色 ─────────────────────────────────────────
def score_color(s):
    if s >= 90: return C_PURPLE, C_PURPLE_BG
    if s >= 75: return C_GREEN,  C_GREEN_BG
    if s >= 60: return C_YELLOW, C_YELLOW_BG
    return C_RED, C_RED_BG

# ── PDFビルド ──────────────────────────────────────────
def build_pdf(members, output_path, team_name=None):
    W = PAGE_W - 2 * MARGIN
    today = datetime.now().strftime('%Y年%m月%d日')
    team_label = team_name or 'チーム分析'
    n = len(members)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=18*mm,
        title=f'MBTI64 {team_label} レポート',
        author='MBTI64 Team Builder',
    )
    story = []

    # ════════════════════════
    # 表紙
    # ════════════════════════
    cover = Table([[Paragraph(f'MBTI64\n{team_label}', ST['cover_title'])]], colWidths=[W])
    cover.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_ACCENT),
        ('TOPPADDING',   (0,0), (-1,-1), 20),
        ('BOTTOMPADDING',(0,0), (-1,-1), 20),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
    ]))
    story.append(Spacer(1, 20*mm))
    story.append(cover)
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph('チーム分析レポート', ST['cover_sub']))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(today, ParagraphStyle('cdate', fontName=FONT_N, fontSize=10, textColor=C_MUTED, leading=16, alignment=TA_CENTER)))
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width=W, thickness=1, color=C_BORDER))
    story.append(Spacer(1, 4*mm))

    # メンバー一覧
    member_rows = [
        [Paragraph('No', ST['ctr']), Paragraph('名前', ST['ctr']),
         Paragraph('MBTI64コード', ST['ctr']), Paragraph('ベースタイプ', ST['ctr']), Paragraph('サブタイプ', ST['ctr'])]
    ]
    for i, m in enumerate(members, 1):
        bt, sub = m['code'][:4], m['code'][5]
        member_rows.append([
            Paragraph(str(i), ST['ctr']),
            Paragraph(m['name'], ParagraphStyle('mn', fontName=FONT_B, fontSize=9, textColor=C_TEXT, leading=14)),
            Paragraph(m['code'], ParagraphStyle('mc', fontName=FONT_B, fontSize=9, textColor=C_ACCENT, leading=14, alignment=TA_CENTER)),
            Paragraph(bt,  ST['ctr']),
            Paragraph(sub, ParagraphStyle('ms', fontName=FONT_B, fontSize=9, textColor=C_GREEN if sub in 'AB' else C_YELLOW, leading=14, alignment=TA_CENTER)),
        ])
    cw = [8*mm, 30*mm, 32*mm, 28*mm, W - 98*mm]
    mem_tbl = Table(member_rows, colWidths=cw)
    mem_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), C_ACCENT),
        ('TEXTCOLOR',     (0,0), (-1,0), C_WHITE),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',           (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',     (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
    ]))
    story.append(mem_tbl)
    story.append(PageBreak())

    # ════════════════════════
    # Section 1: チームスコア・特性
    # ════════════════════════
    story.append(section_header('1', 'チーム総合スコア・特性分析', W))
    story.append(Spacer(1, 4*mm))

    team_score = calc_team_score(members)
    metrics = calc_metrics(members)
    fg, bg = score_color(team_score)

    # 総合スコア
    score_tbl = Table([[
        Paragraph('チーム総合スコア', ParagraphStyle('sl', fontName=FONT_B, fontSize=10, textColor=C_TEXT2, leading=16)),
        Paragraph(str(team_score), ParagraphStyle('sv', fontName=FONT_B, fontSize=28, textColor=fg, leading=34, alignment=TA_CENTER)),
        Paragraph('/ 100', ParagraphStyle('su', fontName=FONT_N, fontSize=10, textColor=C_MUTED, leading=16)),
    ]], colWidths=[W*0.45, W*0.3, W*0.25])
    score_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX',        (0,0), (-1,-1), 0.5, C_BORDER2),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING',(0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
    ]))
    story.append(score_tbl)
    story.append(Spacer(1, 4*mm))

    # 4特性
    story.append(Paragraph('チーム特性（4指標）', ST['h2']))
    metric_data = [
        ('心理的安定性',     metrics['stability'],   'J軸比率×60 + Dサブタイプ比率×40'),
        ('社会的多様性',     metrics['diversity'],   'E/Iのバランスが均等なほど高い'),
        ('意思決定バランス', metrics['dec_balance'], 'T/Fのバランスが均等なほど高い'),
        ('創造性ポテンシャル',metrics['creative'],   'N軸比率×50 + Cサブタイプ比率×50'),
    ]
    met_rows = [['指標', 'スコア', 'バー', '算出根拠']]
    for label, val, desc in metric_data:
        mfg, mbg = score_color(val)
        bar_width = 40 * mm * val / 100
        bar_tbl = Table([['']], colWidths=[bar_width if bar_width > 0 else 1])
        bar_tbl.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), mfg), ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        met_rows.append([
            Paragraph(label, ST['note']),
            Paragraph(str(val), ParagraphStyle('mv', fontName=FONT_B, fontSize=9, textColor=mfg, leading=14, alignment=TA_CENTER)),
            bar_tbl,
            Paragraph(desc, ST['note']),
        ])
    met_tbl = Table(met_rows, colWidths=[34*mm, 14*mm, 42*mm, W - 90*mm])
    met_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), C_ACCENT),
        ('TEXTCOLOR',     (0,0), (-1,0), C_WHITE),
        ('FONTNAME',      (0,0), (-1,0), FONT_B),
        ('FONTSIZE',      (0,0), (-1,0), 9),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',           (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',     (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(met_tbl)
    story.append(PageBreak())

    # ════════════════════════
    # Section 2: 相性マトリクス
    # ════════════════════════
    story.append(section_header('2', '相性マトリクス', W))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        '全メンバー間の相性スコア一覧。90点以上:紫=最高 / 75〜89:緑=良好 / 60〜74:黄=要配慮 / 59以下:赤=要ケア',
        ST['note']
    ))
    story.append(Spacer(1, 3*mm))

    names = [m['name'] for m in members]
    col_w = W / (n + 1)
    mat_rows = []
    # ヘッダー行
    header = [Paragraph('', ST['ctr'])] + [Paragraph(nm, ParagraphStyle('mh', fontName=FONT_B, fontSize=8, textColor=C_WHITE, leading=12, alignment=TA_CENTER)) for nm in names]
    mat_rows.append(header)
    for i, m_row in enumerate(members):
        row = [Paragraph(m_row['name'], ParagraphStyle('mrn', fontName=FONT_B, fontSize=8, textColor=C_WHITE, leading=12))]
        for j, m_col in enumerate(members):
            if i == j:
                row.append(Paragraph('-', ST['small']))
            else:
                sc = calc_compat(m_row['code'], m_col['code'])
                fg2, _ = score_color(sc)
                row.append(Paragraph(str(sc), ParagraphStyle(f'mc{i}{j}', fontName=FONT_B, fontSize=9, textColor=fg2, leading=14, alignment=TA_CENTER)))
        mat_rows.append(row)

    mat_style = [
        ('BACKGROUND', (0,0), (n,0), C_ACCENT),
        ('BACKGROUND', (0,0), (0,n), C_ACCENT),
        ('BOX',        (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',  (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
    ]
    for i in range(1, n+1):
        for j in range(1, n+1):
            if i == j:
                mat_style.append(('BACKGROUND', (j, i), (j, i), C_BG))
            else:
                sc = calc_compat(members[i-1]['code'], members[j-1]['code'])
                _, bg2 = score_color(sc)
                mat_style.append(('BACKGROUND', (j, i), (j, i), bg2))

    mat_tbl = Table(mat_rows, colWidths=[col_w] * (n + 1))
    mat_tbl.setStyle(TableStyle(mat_style))
    story.append(mat_tbl)
    story.append(PageBreak())

    # ════════════════════════
    # Section 3: サブタイプ分布
    # ════════════════════════
    story.append(section_header('3', 'サブタイプ分布', W))
    story.append(Spacer(1, 4*mm))

    sub_counts = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
    for m in members:
        sub_counts[m['code'][5]] += 1

    sub_info = {
        'A': ('統率型', C_PURPLE, '主導・挑戦 — リーダーシップを発揮し、新しいことに積極的'),
        'B': ('調和型', C_GREEN,  '主導・慎重 — リードしつつ全員の意見を大切にする'),
        'C': ('探求型', C_YELLOW, '支援・挑戦 — サポート役ながら新アイデアを提案する'),
        'D': ('慎重型', C_MUTED,  '支援・慎重 — 確認を怠らず着実にサポートする'),
    }
    dist_rows = [['サブタイプ', '人数', '割合', '特徴']]
    for key in ['A', 'B', 'C', 'D']:
        label, col, desc = sub_info[key]
        cnt = sub_counts[key]
        pct = f'{round(cnt / n * 100)}%' if n > 0 else '0%'
        dist_rows.append([
            Paragraph(f'{key}（{label}）', ParagraphStyle(f'dk{key}', fontName=FONT_B, fontSize=9, textColor=col, leading=14)),
            Paragraph(f'{cnt}人', ST['ctr']),
            Paragraph(pct, ST['ctr']),
            Paragraph(desc, ST['note']),
        ])
    dist_tbl = Table(dist_rows, colWidths=[28*mm, 16*mm, 14*mm, W - 58*mm])
    dist_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), C_ACCENT),
        ('TEXTCOLOR',     (0,0), (-1,0), C_WHITE),
        ('FONTNAME',      (0,0), (-1,0), FONT_B),
        ('FONTSIZE',      (0,0), (-1,0), 9),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_WHITE, C_BG]),
        ('BOX',           (0,0), (-1,-1), 0.5, C_BORDER2),
        ('INNERGRID',     (0,0), (-1,-1), 0.3, C_BORDER),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(dist_tbl)
    story.append(Spacer(1, 4*mm))

    # 警告
    warnings = []
    a_cnt = sub_counts['A']
    b_cnt = sub_counts['B']
    d_cnt = sub_counts['D']
    if a_cnt >= 2:
        warnings.append(f'Aタイプが {a_cnt} 人います。リーダー役の権限や決定権を明確にしておくと衝突を防げます。')
    if d_cnt == 0:
        warnings.append('Dタイプ（品質管理）が0人です。リリース前のレビュー担当を明示的に決めることを推奨します。')
    if a_cnt == 0 and b_cnt == 0:
        warnings.append('A/Bタイプ（意思決定役）が0人です。決断を担うメンバーを明確にしておくと良いでしょう。')
    if warnings:
        story.append(info_box('注意事項', [Paragraph(f'・ {w}', ST['note']) for w in warnings], W, bg=C_YELLOW_BG, border=colors.HexColor('#fde68a')))

    story.append(PageBreak())

    # ════════════════════════
    # Section 4: 個別メンバー分析
    # ════════════════════════
    story.append(section_header('4', '個別メンバー分析', W))
    story.append(Spacer(1, 4*mm))

    for idx, m in enumerate(members):
        bt = m['code'][:4]
        sub = m['code'][5]
        ws = WORK_STYLE.get(bt, {})
        ra = ROLE_ADVICE.get(sub, {})

        # 他メンバーとの相性
        pair_scores = []
        for other in members:
            if other['name'] != m['name']:
                sc = calc_compat(m['code'], other['code'])
                pair_scores.append((other['name'], sc))
        avg = round(sum(s for _, s in pair_scores) / len(pair_scores)) if pair_scores else 0
        fg3, bg3 = score_color(avg)

        card_rows = [
            # ヘッダー
            [Paragraph(f'{m["name"]}　{m["code"]}', ParagraphStyle('mn2', fontName=FONT_B, fontSize=11, textColor=C_WHITE, leading=16)),
             Paragraph(f'平均相性: {avg}点', ParagraphStyle('mas', fontName=FONT_B, fontSize=10, textColor=C_WHITE, leading=16, alignment=TA_RIGHT))],
            # 推奨役割
            [Paragraph('推奨役割', ST['note']), Paragraph(ra.get('role', '-'), ST['body'])],
            [Paragraph('強み', ST['note']),     Paragraph(ws.get('strength', '-'), ST['body'])],
            [Paragraph('配慮点', ST['note']),   Paragraph(ws.get('caution', '-'), ST['body'])],
            [Paragraph('やる気の源', ST['note']),Paragraph(ws.get('motivation', '-'), ST['body'])],
            [Paragraph('役割Tips', ST['note']), Paragraph(ra.get('tip', '-'), ST['note'])],
        ]
        if pair_scores:
            pairs_text = '　'.join([f'{nm}: {sc}点' for nm, sc in sorted(pair_scores, key=lambda x: -x[1])])
            card_rows.append([Paragraph('ペア相性', ST['note']), Paragraph(pairs_text, ST['note'])])

        card_style = [
            ('BACKGROUND',  (0,0), (-1,0), C_ACCENT),
            ('SPAN',        (0,0), (0,0)),
            ('BACKGROUND',  (0,1), (-1,-1), C_BG if idx % 2 == 0 else C_WHITE),
            ('BOX',         (0,0), (-1,-1), 0.5, C_BORDER2),
            ('INNERGRID',   (1,1), (-1,-1), 0.3, C_BORDER),
            ('TOPPADDING',  (0,0), (-1,-1), 4),
            ('BOTTOMPADDING',(0,0),(-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('VALIGN',      (0,0), (-1,-1), 'TOP'),
        ]
        card_tbl = Table(card_rows, colWidths=[22*mm, W - 22*mm])
        card_tbl.setStyle(TableStyle(card_style))
        story.append(KeepTogether(card_tbl))
        story.append(Spacer(1, 3*mm))

    story.append(PageBreak())

    # ════════════════════════
    # Section 5: チームアドバイス
    # ════════════════════════
    story.append(section_header('5', 'チームアドバイス', W))
    story.append(Spacer(1, 4*mm))

    bases = [m['code'][:4] for m in members]
    subs  = [m['code'][5]  for m in members]
    t_ratio = sum(1 for b in bases if b[2] == 'T') / n if n > 0 else 0.5
    a_members = [m['name'] for m in members if m['code'][5] == 'A']
    d_members = [m['name'] for m in members if m['code'][5] == 'D']

    # 会議アドバイス
    mtg_tips = ['議題は事前に共有し、全員が準備できる状態で臨みましょう。']
    if len(a_members) >= 2:
        mtg_tips.append(f'{", ".join(a_members)} はリーダー気質が強いため、進行役を交代制にすると円滑に進みます。')
    if d_members:
        mtg_tips.append(f'{", ".join(d_members)} は確認に時間が必要なことがあります。決定を急がず、メモを残しましょう。')

    story.append(Paragraph('会議・ミーティングのコツ', ST['h2']))
    for tip in mtg_tips:
        story.append(Paragraph(f'・ {tip}', ST['body']))
    story.append(Spacer(1, 3*mm))

    # 意思決定
    story.append(Paragraph('意思決定プロセスの最適化', ST['h2']))
    if t_ratio > 0.7:
        dec_advice = 'T型が多いチームです。データ・根拠を明示した議論が得意です。感情的な側面への配慮も忘れずに。'
    elif t_ratio < 0.3:
        dec_advice = 'F型が多いチームです。人への影響や価値観を大切にする意思決定スタイルです。定量的な根拠も合わせて提示しましょう。'
    else:
        dec_advice = 'T型とF型のバランスが取れたチームです。論理と感情の両面から意思決定でき、多角的な判断が可能です。'
    story.append(Paragraph(dec_advice, ST['body']))
    story.append(Spacer(1, 3*mm))

    # コンフリクト予防
    story.append(info_box('コンフリクト予防の3つの約束', [
        Paragraph('① 意見と人格を分ける — 「その意見には反対」と「あなたを否定する」は別物', ST['note']),
        Paragraph('② 不満は早めに小さく伝える — 溜め込むほど爆発リスクが高まる', ST['note']),
        Paragraph('③ タイプを言い訳にしない — MBTIは「理解」のツール、「免罪符」ではない', ST['note']),
    ], W))

    story.append(PageBreak())

    # ════════════════════════
    # Section 6: 要注意ペア
    # ════════════════════════
    story.append(section_header('6', '要注意ペア', W))
    story.append(Spacer(1, 4*mm))

    attention_pairs = []
    for i in range(n):
        for j in range(i+1, n):
            sc = calc_compat(members[i]['code'], members[j]['code'])
            if sc < 65:
                attention_pairs.append((members[i], members[j], sc))
    attention_pairs.sort(key=lambda x: x[2])

    if attention_pairs:
        story.append(Paragraph(f'65点未満のペアが {len(attention_pairs)} 組あります。意識的なコミュニケーションを心がけましょう。', ST['body']))
        story.append(Spacer(1, 3*mm))
        for m1, m2, sc in attention_pairs[:4]:  # 最大4組
            fg4, bg4 = score_color(sc)
            b1 = m1['code'][:4]
            b2 = m2['code'][:4]
            note1 = COMPAT.get(b1, {}).get('note', '')
            ap_rows = [
                [Paragraph(f'{m1["name"]}（{m1["code"]}）× {m2["name"]}（{m2["code"]}）',
                           ParagraphStyle('apn', fontName=FONT_B, fontSize=10, textColor=C_WHITE, leading=16)),
                 Paragraph(f'{sc}点', ParagraphStyle('aps', fontName=FONT_B, fontSize=12, textColor=C_WHITE, leading=16, alignment=TA_RIGHT))],
                [Paragraph(f'相性傾向: {note1}', ST['note']), ''],
                [Paragraph(f'対処法: お互いの違いを「補完関係」と捉え、週1回以上の短い1on1を設けて認識のズレを早期解消しましょう。', ST['note']), ''],
            ]
            ap_style = [
                ('BACKGROUND',  (0,0), (-1,0), C_RED),
                ('SPAN',        (0,1), (-1,1)),
                ('SPAN',        (0,2), (-1,2)),
                ('BACKGROUND',  (0,1), (-1,-1), C_RED_BG),
                ('BOX',         (0,0), (-1,-1), 0.5, C_RED),
                ('TOPPADDING',  (0,0), (-1,-1), 4),
                ('BOTTOMPADDING',(0,0),(-1,-1), 4),
                ('LEFTPADDING', (0,0), (-1,-1), 8),
            ]
            ap_tbl = Table(ap_rows, colWidths=[W*0.8, W*0.2])
            ap_tbl.setStyle(TableStyle(ap_style))
            story.append(KeepTogether(ap_tbl))
            story.append(Spacer(1, 3*mm))
    else:
        story.append(info_box('すべてのペアが65点以上です', [
            Paragraph('要注意ペアはありません。チームの相性は全体的に良好です。', ST['body'])
        ], W, bg=C_GREEN_BG, border=C_GREEN))

    # 奥付
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width=W, thickness=0.5, color=C_BORDER))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph(
        f'Generated by MBTI64 Team Builder  |  {today}  |  https://norihikokawabata-oss.github.io/mbti64/team.html',
        ST['footer']
    ))

    doc.build(story, onFirstPage=on_first_page, onLaterPages=on_page)
    print(f'PDF generated: {output_path}')
    return output_path


# ── エントリーポイント ──────────────────────────────────
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='MBTI64 チーム分析レポート生成')
    parser.add_argument('--members', required=True,
                        help='メンバー情報 "名前:コード,名前:コード" 形式')
    parser.add_argument('--output', required=True,
                        help='出力PDFパス')
    parser.add_argument('--team-name', default='',
                        help='チーム名（省略可）')
    args = parser.parse_args()

    try:
        members = parse_members(args.members)
    except ValueError as e:
        print(f'エラー: {e}', file=sys.stderr)
        sys.exit(1)

    if len(members) < 2:
        print('エラー: 2人以上のメンバーが必要です。', file=sys.stderr)
        sys.exit(1)

    # 出力ディレクトリを作成
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    team_name = args.team_name or 'チーム分析'
    build_pdf(members, args.output, team_name=team_name)
