#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gazeta ko'rinishidagi (ikki ustunli) PDF generatori — reportlab."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, FrameBreak, HRFlowable, KeepTogether,
                                NextPageTemplate)

D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-Serif", D + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DV-SerifB", D + "DejaVuSerif-Bold.ttf"))

OUT = "texnologiya-gazeta-2026.pdf"
PAGE_W, PAGE_H = A4
M = 13 * mm
GUT = 7 * mm
MAST_H = 46 * mm           # birinchi sahifada shapka balandligi
RUN_H = 10 * mm            # keyingi sahifalarda yuqori kolontitul
col_w = (PAGE_W - 2 * M - GUT) / 2

INK = HexColor("#111111")
ACC = HexColor("#7a0c0c")   # gazetaga xos to'q qizil
GREY = HexColor("#555555")

# ---- uslublar ----
kicker = ParagraphStyle("kicker", fontName="DV-B", fontSize=8, leading=10,
                        textColor=ACC, spaceAfter=1, alignment=TA_LEFT)
head = ParagraphStyle("head", fontName="DV-SerifB", fontSize=15, leading=17,
                      textColor=INK, spaceBefore=2, spaceAfter=3, alignment=TA_LEFT)
subhead = ParagraphStyle("subhead", fontName="DV-I", fontSize=9.5, leading=12,
                         textColor=GREY, spaceAfter=4, alignment=TA_LEFT)
body = ParagraphStyle("body", fontName="DV-Serif", fontSize=9.3, leading=13.2,
                      textColor=INK, alignment=TA_JUSTIFY, firstLineIndent=10,
                      spaceAfter=2)
body0 = ParagraphStyle("body0", parent=body, firstLineIndent=0)
boxh = ParagraphStyle("boxh", fontName="DV-B", fontSize=9.5, leading=12,
                      textColor=ACC, spaceAfter=2)
boxt = ParagraphStyle("boxt", fontName="DV", fontSize=8.6, leading=11.5,
                      textColor=INK, alignment=TA_LEFT, spaceAfter=1)
lead_head = ParagraphStyle("lead_head", fontName="DV-SerifB", fontSize=20, leading=22,
                           textColor=INK, alignment=TA_LEFT, spaceAfter=4)
lead_body = ParagraphStyle("lead_body", parent=body, fontSize=10, leading=14.5)
secbar = ParagraphStyle("secbar", fontName="DV-B", fontSize=11, leading=13,
                        textColor=HexColor("#ffffff"), alignment=TA_LEFT)


def H(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rule(th=0.8, c=INK, sb=2, sa=3):
    return HRFlowable(width="100%", thickness=th, color=c, spaceBefore=sb, spaceAfter=sa)


def article(kick, title, sub, paras, drop=False):
    el = []
    if kick:
        el.append(Paragraph(H(kick).upper(), kicker))
    el.append(Paragraph(H(title), head))
    if sub:
        el.append(Paragraph(H(sub), subhead))
    for n, p in enumerate(paras):
        st = body0 if (n == 0) else body
        el.append(Paragraph(H(p), st))
    el.append(Spacer(1, 3))
    el.append(rule(0.4, HexColor("#bbbbbb"), 1, 5))
    return el


def factbox(title, items):
    el = [rule(1.2, INK, 2, 2), Paragraph(H(title).upper(), boxh), rule(0.4, HexColor("#bbbbbb"), 1, 3)]
    for it in items:
        el.append(Paragraph("▪ " + H(it), boxt))
    el.append(rule(1.2, INK, 3, 6))
    return KeepTogether(el)


# ====================== MASTHEAD / KOLONTITUL ======================
def draw_masthead(c, doc):
    c.saveState()
    top = PAGE_H - M
    # yuqori ingichka chiziq
    c.setStrokeColor(INK)
    c.setLineWidth(0.6)
    c.line(M, top, PAGE_W - M, top)
    # chap/o'ng kichik ma'lumot
    c.setFont("DV", 7.5)
    c.setFillColor(GREY)
    c.drawString(M, top - 9, "№ 1 (001) • Mustaqil texnologiya nashri")
    c.drawRightString(PAGE_W - M, top - 9, "Narxi: bepul • Onlayn nashr")
    # nashr nomi
    c.setFont("DV-SerifB", 38)
    c.setFillColor(INK)
    c.drawCentredString(PAGE_W / 2, top - 34, "TEXNOLOGIYA XABARLARI")
    # shior
    c.setFont("DV-I", 9)
    c.setFillColor(ACC)
    c.drawCentredString(PAGE_W / 2, top - 45, "“Kelajak — bugundan boshlanadi”  •  AI · Gadjetlar · IT")
    # qalin ikki chiziq
    c.setStrokeColor(INK)
    c.setLineWidth(1.6)
    c.line(M, top - 50, PAGE_W - M, top - 50)
    c.setLineWidth(0.6)
    c.line(M, top - 52, PAGE_W - M, top - 52)
    # sana qatori
    c.setFont("DV-B", 8)
    c.setFillColor(INK)
    c.drawString(M, top - 60, "TOSHKENT  •  30-MAY, 2026-YIL  •  SHANBA")
    c.drawRightString(PAGE_W - M, top - 60, "Maxsus son: 2026 texnologiyalari")
    c.setStrokeColor(INK)
    c.setLineWidth(0.6)
    c.line(M, top - 63, PAGE_W - M, top - 63)
    c.restoreState()
    draw_footer(c, doc)


def draw_running(c, doc):
    c.saveState()
    top = PAGE_H - M
    c.setFont("DV-SerifB", 11)
    c.setFillColor(INK)
    c.drawString(M, top - 6, "TEXNOLOGIYA XABARLARI")
    c.setFont("DV", 8)
    c.setFillColor(GREY)
    c.drawCentredString(PAGE_W / 2, top - 6, "Maxsus son • 2026 texnologiyalari")
    c.drawRightString(PAGE_W - M, top - 6, "30-may, 2026")
    c.setStrokeColor(INK)
    c.setLineWidth(0.6)
    c.line(M, top - 9, PAGE_W - M, top - 9)
    c.restoreState()
    draw_footer(c, doc)


def draw_footer(c, doc):
    c.saveState()
    c.setStrokeColor(INK)
    c.setLineWidth(0.6)
    c.line(M, M + 6, PAGE_W - M, M + 6)
    c.setFont("DV", 7.5)
    c.setFillColor(GREY)
    c.drawString(M, M, "© 2026 Texnologiya Xabarlari — axborot dayjesti")
    c.drawCentredString(PAGE_W / 2, M, "Ochiq manbalar asosida tayyorlangan")
    c.drawRightString(PAGE_W - M, M, "Sahifa %d" % doc.page)
    c.restoreState()


# ====================== FRAME GEOMETRIYASI ======================
body_top_first = PAGE_H - M - MAST_H
body_top_later = PAGE_H - M - RUN_H
body_bottom = M + 9 * mm

f1L = Frame(M, body_bottom, col_w, body_top_first - body_bottom, id="L1",
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
f1R = Frame(M + col_w + GUT, body_bottom, col_w, body_top_first - body_bottom, id="R1",
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
f2L = Frame(M, body_bottom, col_w, body_top_later - body_bottom, id="L2",
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
f2R = Frame(M + col_w + GUT, body_bottom, col_w, body_top_later - body_bottom, id="R2",
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

doc = BaseDocTemplate(OUT, pagesize=A4)
doc.addPageTemplates([
    PageTemplate(id="first", frames=[f1L, f1R], onPage=draw_masthead),
    PageTemplate(id="later", frames=[f2L, f2R], onPage=draw_running),
])

story = []
story.append(NextPageTemplate("later"))

# ---------- BOSH MAQOLA (lead) ----------
story.append(Paragraph("BOSH MAVZU", kicker))
story.append(Paragraph("2026: sun’iy intellekt “agent”ga aylandi — texnologiya yangi davrga qadam qo‘ydi", lead_head))
story.append(Paragraph("Endi mashina shunchaki javob bermaydi — u o‘ylaydi, reja tuzadi va ish bajaradi. Mutaxassislar buni “raqamli inqilobning ikkinchi to‘lqini” deb atashmoqda.", subhead))
for p in [
 "2026-yil texnologiya tarixiga sun’iy intellekt (AI) inson nazoratisiz murakkab vazifalarni bajara oladigan “agent”ga aylangan yil sifatida kiradi. Agar o‘tgan yillarda AI savolga javob beruvchi suhbatdosh bo‘lsa, bugun u o‘zi reja tuzadi, kerakli asboblardan foydalanadi va xato qilsa — o‘zini tuzatadi.",
 "OpenAI rahbari Greg Brokman buni shunday ta’riflaydi: “Siz unga chalkash, ko‘p qismli muammoni berasiz — u yechim yo‘lini o‘zi topadi”. Bu — texnologiya falsafasidagi tub burilish: insondan “qanday qilish”ni emas, balki “nima kerakligi”ni so‘rash davri keldi.",
 "Bahor oylarida deyarli barcha yirik kompaniyalar yangi modellarini taqdim etdi: OpenAI’ning GPT-5.5, Anthropic’ning Claude Opus 4.7, Google’ning Gemini 3.5 Flash va Alibaba’ning Qwen 3.7 Max. Ularning har biri muayyan sohada — suhbat, dasturlash, tezlik yoki narx — yetakchilik qilmoqda.",
 "Mutaxassislar ogohlantiradi: agentlik AI qulaylik bilan birga mas’uliyat ham keltiradi. Mashina mustaqil qaror qabul qila boshlagach, xavfsizlik, axloq va nazorat masalalari birinchi o‘ringa chiqadi.",
]:
    story.append(Paragraph(H(p), lead_body))
story.append(Spacer(1, 2))
story.append(rule(1.4, INK, 2, 6))

# ---------- RUBRIKA: SUN'IY INTELLEKT ----------
for el in article("Sun’iy intellekt", "Yangi modellar jangi: kim nimasi bilan kuchli?",
    "GPT-5.5, Claude Opus 4.7, Gemini 3.5 Flash va Qwen 3.7 Max bozorni qaytadan bo‘lib oldi.",
    [
     "2026-yil bahori sun’iy intellekt bozorida haqiqiy raqobat fasli bo‘ldi. OpenAI’ning GPT-5.5 modeli kundalik suhbat va bilim ishlari uchun eng kuchli vosita deb tan olindi — uning “Intelligence Index” ko‘rsatkichi 59–60 atrofida.",
     "Dasturlash va uzoq muddatli agentlik vazifalarida esa Anthropic’ning Claude Opus 4.7 modeli yetakchilikni qo‘lga oldi. Google’ning Gemini 3.5 Flash modeli frontier darajadagi aqlni to‘rt baravar yuqori tezlik bilan birlashtirdi va narxi ham hamyonbop.",
     "Alibaba’ning Qwen 3.7 Max modeli arzon narx evaziga kuchli koding ko‘rsatkichlarini taqdim etib (SWE-Verified — 80.4), Xitoy texnologiyalarining jahon sahnasidagi mavqeyini mustahkamladi.",
     "Umumiy tendentsiya aniq: modellar tezlikni aniqlik evaziga “fido” qilmoqda, multimodallik — matn, rasm, ovoz va videoni bir vaqtda tushunish — esa endi standart talabga aylandi.",
    ]):
    story.append(el)

for el in article("Tahlil", "“Agentic AI” nima va nega bu shu qadar muhim?",
    "Mashina endi maslahatchi emas, balki ijrochi.",
    [
     "Agentlik AI (Agentic AI) — bu mustaqil harakat qila oladigan tizim. U vazifani bosqichlarga ajratadi, brauzer, kod muharriri yoki fayllar kabi asboblardan foydalanadi va natijani tekshirib, kerak bo‘lsa qaytadan urinadi.",
     "Amalda bu shuni anglatadiki, foydalanuvchi “menga shu hisobotni tayyorla” deyishi kifoya — qolganini tizim o‘zi uddalaydi. Eng diqqatga sazovor ikki agent — Google’ning Gemini Spark va Anthropic’ning Claude Cowork — aynan shu yo‘nalishda ishlaydi.",
     "Biroq erkinlik mas’uliyat talab qiladi: agent noto‘g‘ri qadam tashlasa, oqibati ham real bo‘ladi. Shu bois kompaniyalar “inson nazorati” (human-in-the-loop) mexanizmlarini saqlab qolmoqda.",
    ]):
    story.append(el)

story.append(factbox("Raqamlarda 2026", [
    "GPT-5.5 — kundalik ish uchun №1 (Index 59–60).",
    "Claude Opus 4.7 — dasturlash uchun yetakchi.",
    "Gemini 3.5 Flash — 4x tezlik, 1M kontekst.",
    "Nvidia Vera Rubin — token narxi 10x arzon.",
    "Kvant bozori — 15 yilda $450–850 mlrd prognoz.",
]))

# ---------- RUBRIKA: GADJETLAR ----------
for el in article("Gadjetlar", "Telefonlar “aqlli”dan “intellektual”ga o‘tdi",
    "Galaxy S26 va Honor “Robot Phone” — yangi avlod boshlandi.",
    [
     "2026-yilda smartfon ishlab chiqaruvchilar sun’iy intellektni qurilmaning eng chuqur qatlamiga — dizaynning o‘zagiga — joyladi. Samsung Galaxy S26 va Galaxy AI ekotizimi bunga yorqin misol: qurilma vaziyatni tushunadi, ehtiyojni oldindan sezadi va foydalanuvchi nomidan ish bajaradi.",
     "Honor kompaniyasining “Robot Phone” modeli esa haqiqiy sensatsiya bo‘ldi: gimbalga o‘rnatilgan kamera tizimi foydalanuvchini jismonan kuzatib boradi, harakatga ergashadi va deyarli insoniy tarzda muloqot qiladi. Smartfon bilan shaxsiy yordamchi orasidagi chegara yo‘qolmoqda.",
     "Xiaomi 17 Ultra mobil fotografiyada yangi standart o‘rnatdi, CES 2026 ko‘rgazmasida esa uch buklanadigan (trifold) telefon ham namoyish etildi.",
    ]):
    story.append(el)

for el in article("Apparat", "Chiplar poygasi: Nvidia va AMD yangi cho‘qqida",
    "Vera Rubin platformasi o‘tkazuvchanlikni o‘n baravar oshirdi.",
    [
     "Sun’iy intellektning “yuragi” — chiplar. Nvidia o‘zining Vera Rubin platformasini taqdim etdi: olti yangi chip, o‘tkazuvchanlik o‘n baravar oshdi, token narxi esa o‘n baravar arzonlashdi. Bu AIni ommaviy mahsulotlarga olib kirishni tezlashtiradi.",
     "AMD ham bo‘sh kelmadi: Ryzen AI 400 seriyasi protsessorlari ko‘p vazifalilikda raqobatchilardan 1,3 baravar, kontent yaratishda esa 1,7 baravar tezroq ishlaydi.",
    ]):
    story.append(el)

for el in article("Robototexnika", "Robotlar uy ostonasidan ichkariga kirdi",
    "LG CLOiD kir yuvadi, idish joylaydi va ovqat uzatadi.",
    [
     "CES 2026 va MWC 2026 ko‘rgazmalarida robotlar markaziy o‘rinni egalladi. LG kompaniyasining CLOiD roboti uy yumushlariga yordam beradi: kir yuvish tsiklini boshlaydi, kiyim taxlaydi, idish-tovoqni joyiga qo‘yadi va ovqat uzatadi.",
     "Nvidia gumanoid robotlar va jarrohlik amaliyotini simulyatsiya qiluvchi tizimlarni namoyish etdi. Sony va Honda hamkorligidagi Afeela 1 elektromobili esa “hands-off” haydash yordami bilan chiqdi va kelajakda OTA yangilanishlar orqali to‘rtinchi daraja avtonomlikka erishishni rejalashtirmoqda.",
    ]):
    story.append(el)

# ---------- RUBRIKA: IT / DASTURLASH ----------
for el in article("IT va dasturlash", "Dasturchining yangi hamkasbi — sun’iy intellekt",
    "“Code janitor” — kasblar ro‘yxatidagi eng yangi nom.",
    [
     "AI koding asboblari oddiy yordamchidan intellektual hamkasb-dasturchiga aylandi. Ular tizim arxitekturasini loyihalaydi, hujjatlar yaratadi va unumdorlikni oshirish bo‘yicha takliflar beradi.",
     "Shu bilan birga yangi kasb paydo bo‘ldi — “code janitor” (kod tozalovchi): sun’iy intellekt yozgan kodni tekshirib, tozalab va takomillashtirib boruvchi mutaxassis. Bu — inson va mashina mehnati uyg‘unligining yorqin namunasi.",
    ]):
    story.append(el)

for el in article("Xavfsizlik", "Kiberxavfsizlik endi “loyihaning o‘zagida”",
    "“Security by design” — 2026-yil bosh tamoyili.",
    [
     "Kiberhujumlar soni tez o‘sayotgani sababli xavfsizlik 2026-yilning bosh ustuvorligiga aylandi. Tashkilotlar tahdidlarni real vaqtda aniqlab, bloklaydigan AI-quvvatli avtomatlashtirishga tayanmoqda.",
     "Yangi yondashuv — “security & privacy by design”: xavfsizlik dastur ishlab chiqishning oxirgi bosqichida emas, balki har bir bosqichida (SDLC) hisobga olinadi.",
    ]):
    story.append(el)

for el in article("Kelajak", "Kvant kompyuterlar amaliyotga yaqinlashdi",
    "Kriptografiya, materialshunoslik va AI optimizatsiyasi — birinchi qadamlar.",
    [
     "Yillar davomida nazariya bo‘lib kelgan kvant hisoblash 2026-yilda amaliy qo‘llanishga o‘ta boshladi. Mutaxassislar kvant texnologiyalari kriptografiya, materialshunoslik va sun’iy intellekt optimizatsiyasida ilk natijalar berishini kutmoqda.",
     "Bozor hajmi keyingi 15 yil ichida 450 dan 850 milliard dollargacha yetishi prognoz qilinmoqda. Bu — investorlar uchun ham, olimlar uchun ham ulkan imkoniyat.",
     "Bulutli texnologiyalarda esa cloud-native arxitektura — mikroservislar, serverless va konteynerlar — hukmronligicha qolmoqda. Tashkilotlarning qariyb uchdan biri public cloud xizmatlariga yiliga 12 million dollardan ortiq mablag‘ sarflamoqda.",
    ]):
    story.append(el)

# ---------- KICHIK XABARLAR ----------
story.append(factbox("Qisqa xabarlar", [
    "Google I/O 2026: Gemini 3.5 Flash va Gemini Spark taqdim etildi.",
    "OpenAI ChatGPT ichida shaxsiy moliya xizmatini ishga tushirdi.",
    "Klarna ChatGPT’da 100 mln mahsulotli xarid qidiruvini joriy qildi.",
    "Lego “Smart Play” — ulanadigan aqlli g‘ishtlarni chiqardi.",
    "AR/VR ko‘zoynaklar AI yordamchilar bilan birlashmoqda.",
]))

# ---------- MUHARRIR XULOSASI ----------
for el in article("Muharrir ustuni", "Texnologiya tez, biz tayyormizmi?",
    "Inson omili — eng muhim “texnologiya” bo‘lib qolmoqda.",
    [
     "Har bir yangi model, har bir robot bizga vaqt va kuch tejaydi. Ammo asosiy savol o‘zgarmaydi: bu imkoniyatlardan qanday foydalanamiz? Texnologiya — vosita, maqsad emas.",
     "2026-yil bizga shuni o‘rgatdi: mashinaga ko‘proq ishonch bildirgan sari, o‘z bilimimiz, tanqidiy fikrlashimiz va mas’uliyatimiz qadri yanada oshadi. Kelajak — bugundan boshlanadi.",
    ]):
    story.append(el)

doc.build(story)
print("Saved:", OUT)
