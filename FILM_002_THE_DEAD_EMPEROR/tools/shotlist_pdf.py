"""Render a scene shot list (07_Shots/Sxx/shotlist.py) to a landscape PDF.
usage: python3 tools/shotlist_pdf.py S01 OUT.pdf"""
import sys, importlib.util
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
scene, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("sl", f"07_Shots/{scene}/shotlist.py")
sl = importlib.util.module_from_spec(spec); spec.loader.exec_module(sl)
ss = getSampleStyleSheet(); p = ParagraphStyle("c", parent=ss["BodyText"], fontSize=7, leading=8.4)
hd = ParagraphStyle("h", parent=p, textColor=colors.white, fontName="Helvetica-Bold")
rows = [[Paragraph(h, hd) for h in ["#", "Time", "Len", "Framing", "mm", "Camera", "Action", "Expression", "Dialogue", "Sound"]]]
t = 0.0
for sid, d, fr, mm, cam, act, ex, line, snd in sl.SHOTS:
    rows.append([Paragraph(x, p) for x in [sid, f"{int(t//60)}:{t%60:04.1f}", f"{d:.1f}s", fr, str(mm), cam, act, ex,
                 f"<b>{line}</b>" if line else "", snd]])
    t += d
doc = SimpleDocTemplate(out, pagesize=landscape(A4), leftMargin=18, rightMargin=18, topMargin=20, bottomMargin=18)
title = ParagraphStyle("t", parent=ss["Title"], fontSize=14)
story = [Paragraph(f"THE DEAD EMPEROR — Scene {scene[1:]} shot list", title),
         Paragraph(f"{len(sl.SHOTS)} shots · {int(t//60)}:{t%60:04.1f} · avg {t/len(sl.SHOTS):.1f} s per shot · "
                   "planning only, timings get re-cut to the voice takes", p), Spacer(1, 6)]
tb = Table(rows, colWidths=[22, 36, 26, 62, 22, 108, 162, 95, 160, 87], repeatRows=1)
tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3a1f22")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2eee8")]),
    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbbbbb")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
story.append(tb); doc.build(story); print(out)
