#!/usr/bin/env python3
"""
Performance Room — Full Screen Real App Demonstration
Renders a 1080p Full HD video showing only the real screen of the desktop app
with active, natural mouse cursor movements, clicks, typing, dynamic tooltips,
dragged minimap, delta chips, toast notifications, and section switching.
"""

import sys
import os
import time
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CW, CH = 1920, 904
CONTENT_Y = 142
FPS = 30
TOTAL_DURATION = 78.0
TOTAL_FRAMES = int(FPS * TOTAL_DURATION)

# Fonts
FONT_APP = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
FONT_APP_BOLD = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 13)
FONT_TITLE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 12)
FONT_CODE = ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf', 13)
FONT_CODE_BOLD = ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf', 13)
FONT_BADGE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 11)
FONT_TOOLTIP_TITLE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 13)
FONT_TOOLTIP_TEXT = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 12)

# Load and scale screenshots
SCREENSHOTS = {}
def load_and_scale(name, w=W, h=CH):
    p = os.path.join('screenshots', name)
    if os.path.exists(p):
        im = Image.open(p).convert('RGB')
        return im.resize((w, h), Image.Resampling.LANCZOS)
    return Image.new('RGB', (w, h), (20, 24, 30))

print("Loading screenshots...")
SC_QUERY_EDITOR = load_and_scale('Query Editor.png')
SC_ACTUAL_PLAN = load_and_scale('Actual Execution Plan.png')
SC_OPERATOR_PROPS = load_and_scale('Operator Properties.png')

# Tall screenshots for scrolling
SC_ADVICE_RAW = Image.open('screenshots/Advice For Humans.png').convert('RGB')
SC_ADVICE_SCALED = SC_ADVICE_RAW.resize((W, int(SC_ADVICE_RAW.height * W / SC_ADVICE_RAW.width)), Image.Resampling.LANCZOS)

SC_PLAN_COMPARE_RAW = Image.open('screenshots/Plan Comparison.png').convert('RGB')
SC_PLAN_COMPARE = SC_PLAN_COMPARE_RAW.resize((W, CH), Image.Resampling.LANCZOS)

# Wide screenshots
SC_MINIMAP_RAW = Image.open('screenshots/minimap_and_planviewer_colored_actual_plan.png').convert('RGB')
SC_MINIMAP_SCALED = SC_MINIMAP_RAW.resize((int(SC_MINIMAP_RAW.width * CH / SC_MINIMAP_RAW.height), CH), Image.Resampling.LANCZOS)

SC_STORED_PROCS = load_and_scale('Navigate Stored Procedure Statements and Plans.png')
SC_QUERY_STORE = load_and_scale('performance_studio_querystore_analysis_top_cpu_by_query_hash.png')
SC_MCP_RAW = Image.open('screenshots/MCP Integration.png').convert('RGB')
print("Screenshots ready.")

def get_bezier_point(p0, p1, p2, p3, t):
    t_smooth = t * t * (3 - 2 * t)
    return (
        (1 - t_smooth)**3 * np.array(p0) +
        3 * (1 - t_smooth)**2 * t_smooth * np.array(p1) +
        3 * (1 - t_smooth) * t_smooth**2 * np.array(p2) +
        t_smooth**3 * np.array(p3)
    )

def draw_app_chrome(canvas, active_tab_idx=1, active_subtab='plan', status_info=None, button_pressed=False):
    draw = ImageDraw.Draw(canvas)
    
    # 1. Window Title Bar (y: 0 to 36)
    draw.rectangle([0, 0, W, 36], fill=(30, 34, 42))
    draw.line([0, 36, W, 36], fill=(45, 52, 64), width=1)
    
    draw.ellipse([14, 12, 26, 24], fill=(239, 68, 68))
    draw.ellipse([34, 12, 46, 24], fill=(245, 158, 11))
    draw.ellipse([54, 12, 66, 24], fill=(16, 185, 129))
    
    title_str = "Performance Studio — SQL Server Execution Plan Analyzer [sql2022.AdventureWorks]"
    tw = draw.textlength(title_str, font=FONT_TITLE)
    draw.text(((W - tw)/2, 11), title_str, font=FONT_TITLE, fill=(180, 190, 205))
    
    draw.rounded_rectangle([W - 170, 7, W - 20, 29], radius=11, fill=(20, 24, 32), outline=(56, 189, 248), width=1)
    draw.ellipse([W - 158, 14, W - 150, 22], fill=(16, 185, 129))
    draw.text((W - 142, 11), "MCP Server: Active", font=FONT_BADGE, fill=(203, 213, 225))
    
    # 2. Menu Bar (y: 37 to 66)
    draw.rectangle([0, 37, W, 66], fill=(24, 27, 34))
    draw.line([0, 66, W, 66], fill=(40, 46, 58), width=1)
    
    menus = ["File", "Edit", "Query", "Plans", "Tools", "Settings", "Help"]
    mx = 16
    for m in menus:
        draw.text((mx, 45), m, font=FONT_APP, fill=(200, 210, 225))
        mx += draw.textlength(m, font=FONT_APP) + 24
        
    draw.text((W - 540, 45), "Connected: sql2022 (SQL Server 2022 CU10) | Database: AdventureWorks2022", font=FONT_APP, fill=(130, 145, 165))
    
    # 3. Tab Strip (y: 67 to 102)
    draw.rectangle([0, 67, W, 102], fill=(18, 21, 27))
    draw.line([0, 102, W, 102], fill=(40, 46, 58), width=1)
    
    tabs = [
        "📝 Query 1",
        "🌲 SalesOrderHeader.sqlplan",
        "📦 uspGetBillOfMaterials.sqlplan",
        "⚖️ Plan Comparison [Diff]",
        "📊 Query Store Top CPU"
    ]
    
    tx = 8
    for i, t in enumerate(tabs):
        tab_w = draw.textlength(t, font=FONT_APP) + 36
        is_active = (i == active_tab_idx)
        if is_active:
            draw.rectangle([tx, 68, tx + tab_w, 102], fill=(32, 37, 46))
            draw.line([tx, 68, tx + tab_w, 68], fill=(56, 189, 248), width=2)
            draw.text((tx + 12, 78), t, font=FONT_APP_BOLD, fill=(255, 255, 255))
            draw.text((tx + tab_w - 18, 77), "×", font=FONT_APP, fill=(150, 160, 175))
        else:
            draw.rectangle([tx, 70, tx + tab_w, 101], fill=(22, 26, 33))
            draw.text((tx + 12, 79), t, font=FONT_APP, fill=(140, 150, 165))
            draw.text((tx + tab_w - 18, 78), "×", font=FONT_APP, fill=(100, 110, 125))
        tx += tab_w + 4
        
    draw.rectangle([tx, 72, tx + 26, 98], fill=(24, 28, 36))
    draw.text((tx + 8, 77), "+", font=FONT_APP, fill=(140, 150, 165))
    
    # 4. Sub-Navigation Ribbon (y: 103 to 142)
    draw.rectangle([0, 103, W, 142], fill=(26, 30, 38))
    draw.line([0, 142, W, 142], fill=(45, 52, 64), width=1)
    
    subtabs = [
        ("query", "Query Editor"),
        ("plan", "Execution Plan"),
        ("advice", "Advice for Humans (3)"),
        ("compare", "Plan Comparison"),
        ("querystore", "Query Store"),
        ("mcp", "Claude Code MCP")
    ]
    
    stx = 16
    for sid, slabel in subtabs:
        sw = draw.textlength(slabel, font=FONT_APP) + 24
        is_sel = (sid == active_subtab)
        if is_sel:
            draw.rounded_rectangle([stx, 108, stx + sw, 137], radius=4, fill=(37, 99, 235))
            draw.text((stx + 12, 116), slabel, font=FONT_APP_BOLD, fill=(255, 255, 255))
        else:
            draw.rounded_rectangle([stx, 108, stx + sw, 137], radius=4, fill=(32, 37, 46))
            draw.text((stx + 12, 116), slabel, font=FONT_APP, fill=(160, 175, 195))
        stx += sw + 8
        
    # Right action buttons
    btn_color = (20, 140, 95) if button_pressed else (16, 185, 129)
    draw.rounded_rectangle([W - 240, 108, W - 130, 137], radius=4, fill=btn_color)
    draw.text((W - 225, 116), "▶ Actual Plan", font=FONT_APP_BOLD, fill=(255, 255, 255))
    
    draw.rounded_rectangle([W - 120, 108, W - 20, 137], radius=4, fill=(40, 46, 58))
    draw.text((W - 105, 116), "Estimated", font=FONT_APP, fill=(200, 210, 225))
    
    # 5. Bottom Status Bar (y: 1046 to 1080)
    draw.rectangle([0, 1046, W, H], fill=(16, 19, 24))
    draw.line([0, 1046, W, 1046], fill=(35, 42, 54), width=1)
    
    draw.ellipse([16, 1059, 24, 1067], fill=(16, 185, 129))
    status_msg = status_info or "Ready • sql2022 (sa) • AdventureWorks2022 | Query Cost: 0.842 | CPU: 3,410 ms | Rows: 1,240,500"
    draw.text((32, 1055), status_msg, font=FONT_APP, fill=(160, 175, 195))
    draw.text((W - 280, 1055), "Zoom: 100% | UTF-8 | ⚡ MCP: Active", font=FONT_APP, fill=(56, 189, 248))

def draw_cursor(draw, x, y, click_anim=0.0):
    if click_anim > 0.0:
        cr = int(click_anim * 32)
        draw.ellipse([x - cr, y - cr, x + cr, y + cr], outline=(56, 189, 248), width=2)
        if cr > 6:
            draw.ellipse([x - int(cr*0.5), y - int(cr*0.5), x + int(cr*0.5), y + int(cr*0.5)], fill=(56, 189, 248))
            
    pts = [
        (x, y),
        (x, y + 22),
        (x + 5, y + 17),
        (x + 10, y + 26),
        (x + 13, y + 24),
        (x + 8, y + 15),
        (x + 15, y + 15)
    ]
    shadow_pts = [(px + 2, py + 2) for px, py in pts]
    draw.polygon(shadow_pts, fill=(0, 0, 0))
    draw.polygon(pts, fill=(0, 0, 0), outline=(0, 0, 0))
    inset_pts = [
        (x + 1, y + 2),
        (x + 1, y + 19),
        (x + 5, y + 15),
        (x + 10, y + 24),
        (x + 11, y + 23),
        (x + 7, y + 14),
        (x + 13, y + 14)
    ]
    draw.polygon(inset_pts, fill=(255, 255, 255))

def draw_toast(draw, text, subtext=""):
    tw = 500
    th = 75 if subtext else 52
    tx = W - tw - 24
    ty = 155
    draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=8, fill=(22, 27, 34), outline=(56, 189, 248), width=2)
    draw.rounded_rectangle([tx, ty, tx + 6, ty + th], radius=3, fill=(16, 185, 129))
    draw.text((tx + 20, ty + 12), text, font=FONT_APP_BOLD, fill=(241, 245, 249))
    if subtext:
        draw.text((tx + 20, ty + 36), subtext, font=FONT_APP, fill=(148, 163, 184))

def render_frame_at_time(t):
    canvas = Image.new('RGB', (W, H), (20, 24, 30))
    draw = ImageDraw.Draw(canvas)
    
    # -------------------------------------------------------------------------
    # SCENE 1 (0.0s - 8.0s): Query Editor & Live Execution
    # -------------------------------------------------------------------------
    if t < 8.0:
        local_t = t
        canvas.paste(SC_QUERY_EDITOR, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=0, active_subtab='query', status_info="Query 1 • Connected to sql2022 • Ready")
        draw = ImageDraw.Draw(canvas)
        
        # Fake query typing in editor
        full_sql = (
            "-- Investigate checkout performance\n"
            "SELECT o.SalesOrderID, o.OrderDate, o.TotalDue, d.LineTotal\n"
            "FROM Sales.SalesOrderHeader o\n"
            "JOIN Sales.SalesOrderDetail d ON o.SalesOrderID = d.SalesOrderID\n"
            "WHERE o.OrderDate >= '2024-01-01'\n"
            "ORDER BY d.LineTotal DESC;"
        )
        if local_t >= 2.5 and local_t < 6.5:
            type_prog = min(1.0, (local_t - 2.5) / 3.0)
            chars_show = int(type_prog * len(full_sql))
            sql_typed = full_sql[:chars_show]
            
            # draw code overlay
            draw.rectangle([340, 210, 1100, 360], fill=(30, 30, 30))
            lines = sql_typed.split('\n')
            ly = 215
            for line in lines:
                draw.text((345, ly), line, font=FONT_CODE, fill=(220, 225, 235))
                ly += 22
            # blinking cursor
            if int(local_t * 4) % 2 == 0 and type_prog < 1.0:
                cw_line = draw.textlength(lines[-1] if lines else "", font=FONT_CODE)
                draw.rectangle([345 + cw_line, ly - 22, 347 + cw_line, ly - 4], fill=(56, 189, 248))
                
        elif local_t >= 6.5:
            # Show modal executing query
            draw.rounded_rectangle([700, 480, 1220, 580], radius=10, fill=(18, 22, 30), outline=(56, 189, 248), width=2)
            draw.text((740, 505), "⚡ Executing query on sql2022...", font=FONT_APP_BOLD, fill=(255, 255, 255))
            draw.text((740, 535), "Capturing Actual Execution Plan (.sqlplan XML)...", font=FONT_APP, fill=(148, 163, 184))
            
        # Cursor path
        if local_t < 1.8:
            # Moving to server dropdown
            p = get_bezier_point((960, 540), (700, 350), (450, 150), (320, 122), local_t / 1.8)
            cx, cy = p[0], p[1]
            draw_cursor(draw, cx, cy)
        elif local_t < 2.5:
            # Click server dropdown
            cx, cy = 320, 122
            click_anim = max(0.0, 1.0 - (local_t - 1.8) / 0.5) if local_t < 2.3 else 0.0
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 3.2:
            # Move to editor
            p = get_bezier_point((320, 122), (340, 180), (360, 240), (420, 260), (local_t - 2.5) / 0.7)
            cx, cy = p[0], p[1]
            draw_cursor(draw, cx, cy)
        elif local_t < 5.8:
            # Idle near editor
            cx, cy = 420, 260
            draw_cursor(draw, cx, cy)
        elif local_t < 6.8:
            # Move to Actual Plan button
            p = get_bezier_point((420, 260), (900, 180), (1400, 140), (1740, 122), (local_t - 5.8) / 1.0)
            cx, cy = p[0], p[1]
            draw_cursor(draw, cx, cy)
        else:
            # Click Actual Plan button
            cx, cy = 1740, 122
            click_anim = max(0.0, 1.0 - (local_t - 6.8) / 0.5) if local_t < 7.3 else 0.0
            draw_app_chrome(canvas, active_tab_idx=0, active_subtab='query', status_info="Executing query on sql2022...", button_pressed=True)
            draw = ImageDraw.Draw(canvas)
            draw.rounded_rectangle([700, 480, 1220, 580], radius=10, fill=(18, 22, 30), outline=(56, 189, 248), width=2)
            draw.text((740, 505), "⚡ Executing query on sql2022...", font=FONT_APP_BOLD, fill=(255, 255, 255))
            draw.text((740, 535), "Capturing Actual Execution Plan (.sqlplan XML)...", font=FONT_APP, fill=(148, 163, 184))
            draw_cursor(draw, cx, cy, click_anim)

    # -------------------------------------------------------------------------
    # SCENE 2 (8.0s - 16.0s): Actual Execution Plan & Hover Tooltip
    # -------------------------------------------------------------------------
    elif t < 16.0:
        local_t = t - 8.0
        canvas.paste(SC_ACTUAL_PLAN, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='plan', status_info="SalesOrderHeader.sqlplan • Subtree Cost: 100% • CPU: 3,410 ms • Duration: 1,842 ms")
        draw = ImageDraw.Draw(canvas)
        
        # Tooltip appears after 2.5s
        if local_t >= 2.5:
            tt_x, tt_y = 920, 420
            draw.rounded_rectangle([tt_x, tt_y, tt_x + 430, tt_y + 130], radius=8, fill=(18, 22, 30), outline=(245, 158, 11), width=2)
            draw.rounded_rectangle([tt_x, tt_y, tt_x + 6, tt_y + 130], radius=3, fill=(245, 158, 11))
            draw.text((tt_x + 18, tt_y + 12), "Hash Match (Inner Join) — Node 4", font=FONT_TOOLTIP_TITLE, fill=(255, 255, 255))
            draw.text((tt_x + 18, tt_y + 36), "Subtree Cost: 48.2% | Operator Cost: 32.1%", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            draw.text((tt_x + 18, tt_y + 58), "Actual: 1,240,500 rows | Estimated: 82,100 (15.1x mismatch)", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            draw.text((tt_x + 18, tt_y + 84), "⚠️ TempDB Spill: Level 2 Spill, 14,820 pages spilled", font=FONT_TOOLTIP_TITLE, fill=(239, 68, 68))
            draw.text((tt_x + 18, tt_y + 106), "Parallelism: 8 Threads (Thread 1 processed 90.3% of rows)", font=FONT_TOOLTIP_TEXT, fill=(245, 158, 11))
            
        # Cursor path: enters from top, moves to Hash Match operator at (880, 500)
        if local_t < 2.5:
            p = get_bezier_point((1740, 122), (1300, 300), (1050, 420), (880, 500), local_t / 2.5)
            draw_cursor(draw, p[0], p[1])
        else:
            # Hovering near operator
            draw_cursor(draw, 880, 500)

    # -------------------------------------------------------------------------
    # SCENE 3 (16.0s - 24.0s): Operator Properties & Thread Breakdown
    # -------------------------------------------------------------------------
    elif t < 24.0:
        local_t = t - 16.0
        canvas.paste(SC_OPERATOR_PROPS, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='plan', status_info="Operator Properties: Hash Match (Node 4) • 8 Threads Parallelism")
        draw = ImageDraw.Draw(canvas)
        
        # Search filter typing "Thread"
        if local_t >= 2.0:
            type_txt = "Thread"[:int(min(1.0, (local_t - 2.0) / 1.5) * 6)]
            draw.rectangle([1620, 185, 1780, 215], fill=(35, 40, 50))
            draw.text((1625, 192), type_txt, font=FONT_CODE, fill=(255, 255, 255))
            
        # Expanded thread stats highlight box
        if local_t >= 4.5:
            draw.rounded_rectangle([1500, 320, 1900, 460], radius=6, fill=(18, 22, 30), outline=(239, 68, 68), width=2)
            draw.text((1515, 330), "Thread Statistics (8 Threads) — Skew Detected", font=FONT_TOOLTIP_TITLE, fill=(239, 68, 68))
            draw.text((1515, 355), "Thread 1: 1,120,400 rows (90.3% skew)", font=FONT_TOOLTIP_TEXT, fill=(255, 255, 255))
            draw.text((1515, 375), "Thread 2: 12,040 rows | Thread 3: 15,200 rows", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            draw.text((1515, 395), "Thread 4 - 8: Idle (0 rows processed)", font=FONT_TOOLTIP_TEXT, fill=(148, 163, 184))
            draw.text((1515, 425), "⚠️ Uneven parallel thread distribution", font=FONT_TOOLTIP_TITLE, fill=(245, 158, 11))
            
        # Cursor path
        if local_t < 1.0:
            cx, cy = 880, 500
            click_anim = max(0.0, 1.0 - local_t / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 2.5:
            p = get_bezier_point((880, 500), (1200, 350), (1450, 240), (1650, 200), (local_t - 1.0) / 1.5)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 4.5:
            # Click and move to expander
            p = get_bezier_point((1650, 200), (1600, 260), (1550, 290), (1520, 325), (local_t - 2.5) / 2.0)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 1520, 325
            click_anim = max(0.0, 1.0 - (local_t - 4.5) / 0.5) if local_t < 5.0 else 0.0
            draw_cursor(draw, cx, cy, click_anim)

    # -------------------------------------------------------------------------
    # SCENE 4 (24.0s - 32.0s): Plan Minimap & Estimate Divergence Links
    # -------------------------------------------------------------------------
    elif t < 32.0:
        local_t = t - 24.0
        # Smooth pan of minimap image
        pan_prog = min(1.0, max(0.0, (local_t - 2.0) / 4.0)) if local_t >= 2.0 else 0.0
        max_pan = SC_MINIMAP_SCALED.width - W
        pan_x = int(pan_prog * max_pan)
        cropped_mm = SC_MINIMAP_SCALED.crop((pan_x, 0, pan_x + W, CH))
        canvas.paste(cropped_mm, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='plan', status_info="Minimap Navigation • Colored Links by Cardinality Divergence Ratio")
        draw = ImageDraw.Draw(canvas)
        
        # Divergence annotation banner
        if local_t >= 3.0:
            draw.rounded_rectangle([1350, 160, 1890, 240], radius=8, fill=(18, 22, 30), outline=(239, 68, 68), width=2)
            draw.text((1370, 175), "Accuracy Divergence: 15.1x Mismatch", font=FONT_TOOLTIP_TITLE, fill=(239, 68, 68))
            draw.text((1370, 200), "Red links highlight operators with catastrophic estimate errors", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            
        # Cursor path
        if local_t < 2.0:
            p = get_bezier_point((1520, 325), (1000, 500), (450, 750), (200, 880), local_t / 2.0)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 6.0:
            # Dragging minimap
            drag_t = (local_t - 2.0) / 4.0
            cx = 200 + int(drag_t * 240)
            cy = 880 - int(math.sin(drag_t * math.pi) * 20)
            draw_cursor(draw, cx, cy)
        else:
            cx, cy = 440, 880
            draw_cursor(draw, cx, cy)

    # -------------------------------------------------------------------------
    # SCENE 5 (32.0s - 40.0s): Stored Procedures & Parameter Sniffing
    # -------------------------------------------------------------------------
    elif t < 40.0:
        local_t = t - 32.0
        canvas.paste(SC_STORED_PROCS, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=2, active_subtab='plan', status_info="uspGetBillOfMaterials • Statement 2 of 3 (Cost: 94%) • Parameter Sniffing Checked")
        draw = ImageDraw.Draw(canvas)
        
        # Parameter Sniffing callout card
        if local_t >= 3.5:
            px, py = 1380, 460
            draw.rounded_rectangle([px, py, px + 500, py + 140], radius=8, fill=(18, 22, 30), outline=(245, 158, 11), width=2)
            draw.rounded_rectangle([px, py, px + 6, py + 140], radius=3, fill=(245, 158, 11))
            draw.text((px + 18, py + 14), "⚠️ Parameter Sniffing Detected: @CustomerID", font=FONT_TOOLTIP_TITLE, fill=(245, 158, 11))
            draw.text((px + 18, py + 40), "Compiled Value: 1042  (Estimated: 12 rows)", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            draw.text((px + 18, py + 62), "Runtime Value:  99481 (Actual: 482,100 rows)", font=FONT_TOOLTIP_TEXT, fill=(239, 68, 68))
            draw.text((px + 18, py + 88), "Plan compiled for atypical key, starving query memory grant.", font=FONT_TOOLTIP_TEXT, fill=(148, 163, 184))
            draw.text((px + 18, py + 110), "Suggested fix: OPTIMIZE FOR (@CustomerID = UNKNOWN) or recompile.", font=FONT_TOOLTIP_TEXT, fill=(56, 189, 248))
            
        # Cursor path
        if local_t < 1.5:
            p = get_bezier_point((440, 880), (450, 500), (460, 300), (480, 210), local_t / 1.5)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 2.2:
            cx, cy = 480, 210
            click_anim = max(0.0, 1.0 - (local_t - 1.5) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 4.0:
            p = get_bezier_point((480, 210), (900, 350), (1350, 450), (1620, 520), (local_t - 2.2) / 1.8)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 1620, 520
            draw_cursor(draw, cx, cy)

    # -------------------------------------------------------------------------
    # SCENE 6 (40.0s - 48.0s): Advice For Humans & Copy CREATE INDEX
    # -------------------------------------------------------------------------
    elif t < 48.0:
        local_t = t - 40.0
        # Scroll Advice For Humans
        scroll_prog = min(1.0, max(0.0, (local_t - 1.0) / 3.0)) if local_t >= 1.0 else 0.0
        max_scroll = SC_ADVICE_SCALED.height - CH
        scroll_y = int(scroll_prog * max_scroll)
        cropped_afh = SC_ADVICE_SCALED.crop((0, scroll_y, W, scroll_y + CH))
        canvas.paste(cropped_afh, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='advice', status_info="Advice For Humans • 3 Ranked Warnings • 1 Missing Index Recommendation")
        draw = ImageDraw.Draw(canvas)
        
        # Toast notification after clicking copy
        if local_t >= 5.5:
            draw_toast(draw, "✓ Copied CREATE INDEX statement to clipboard!", "Ready to execute in SSMS or Query Editor")
            
        # Cursor path
        if local_t < 1.0:
            p = get_bezier_point((1620, 520), (1100, 300), (600, 180), (320, 122), local_t / 1.0)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 1.5:
            cx, cy = 320, 122
            click_anim = max(0.0, 1.0 - (local_t - 1.0) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 5.0:
            p = get_bezier_point((320, 122), (600, 350), (1000, 550), (1420, 680), (local_t - 1.5) / 3.5)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 1420, 680
            click_anim = max(0.0, 1.0 - (local_t - 5.0) / 0.5) if local_t < 5.5 else 0.0
            draw_cursor(draw, cx, cy, click_anim)

    # -------------------------------------------------------------------------
    # SCENE 7 (48.0s - 56.0s): Side-by-Side Plan Comparison
    # -------------------------------------------------------------------------
    elif t < 56.0:
        local_t = t - 48.0
        canvas.paste(SC_PLAN_COMPARE, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=3, active_subtab='compare', status_info="Plan Comparison • Baseline vs Index-Optimized • 4 Metrics Improved")
        draw = ImageDraw.Draw(canvas)
        
        # Highlight banner for delta chips
        if local_t >= 2.0:
            draw.rounded_rectangle([40, 160, 720, 230], radius=8, fill=(18, 22, 30), outline=(16, 185, 129), width=2)
            draw.text((55, 175), "🟢 Significant Performance Improvement Confirmed", font=FONT_TOOLTIP_TITLE, fill=(16, 185, 129))
            draw.text((55, 198), "Reads down 84.2%, CPU down 76.5%, and TempDB spills eliminated", font=FONT_TOOLTIP_TEXT, fill=(203, 213, 225))
            
        # Cursor path
        if local_t < 1.0:
            p = get_bezier_point((1420, 680), (1100, 350), (700, 180), (480, 122), local_t / 1.0)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 1.6:
            cx, cy = 480, 122
            click_anim = max(0.0, 1.0 - (local_t - 1.0) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 4.0:
            p = get_bezier_point((480, 122), (400, 220), (320, 280), (350, 340), (local_t - 1.6) / 2.4)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 6.0:
            p = get_bezier_point((350, 340), (550, 340), (750, 340), (950, 340), (local_t - 4.0) / 2.0)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 950, 340
            draw_cursor(draw, cx, cy)

    # -------------------------------------------------------------------------
    # SCENE 8 (56.0s - 64.0s): Query Store Deep Analysis
    # -------------------------------------------------------------------------
    elif t < 64.0:
        local_t = t - 56.0
        canvas.paste(SC_QUERY_STORE, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=4, active_subtab='querystore', status_info="Query Store Analysis • Top Resource Hogs by Hash & Duration")
        draw = ImageDraw.Draw(canvas)
        
        # Toast on double click
        if local_t >= 5.5:
            draw_toast(draw, "Loading Execution Plan for Query 0x7B92A41C...", "Ingesting from SQL Server Query Store DMV")
            
        # Cursor path
        if local_t < 1.0:
            p = get_bezier_point((950, 340), (850, 220), (750, 160), (640, 122), local_t / 1.0)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 1.5:
            cx, cy = 640, 122
            click_anim = max(0.0, 1.0 - (local_t - 1.0) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 3.2:
            p = get_bezier_point((640, 122), (750, 180), (880, 210), (980, 240), (local_t - 1.5) / 1.7)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 4.0:
            cx, cy = 980, 240
            click_anim = max(0.0, 1.0 - (local_t - 3.2) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 5.2:
            p = get_bezier_point((980, 240), (750, 280), (550, 320), (450, 350), (local_t - 4.0) / 1.2)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 450, 350
            click_anim = max(0.0, 1.0 - (local_t - 5.2) / 0.5) if local_t < 5.7 else 0.0
            draw_cursor(draw, cx, cy, click_anim)

    # -------------------------------------------------------------------------
    # SCENE 9 (64.0s - 72.0s): Claude Code AI Assistant & Built-in MCP Server
    # -------------------------------------------------------------------------
    elif t < 72.0:
        local_t = t - 64.0
        
        # Split terminal view for Claude Code
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='mcp', status_info="Claude Code MCP Session • stdio pipe active • Token format: GCF (-34%)")
        draw = ImageDraw.Draw(canvas)
        
        # Terminal canvas inside content area
        draw.rectangle([0, CONTENT_Y, W, 1046], fill=(13, 17, 23))
        
        # Terminal header bar
        draw.rectangle([40, CONTENT_Y + 20, W - 40, CONTENT_Y + 56], fill=(22, 27, 34))
        draw.text((60, CONTENT_Y + 30), "Terminal — Claude Code via planview MCP server (stdio)", font=FONT_APP_BOLD, fill=(241, 245, 249))
        
        # Terminal body
        draw.rectangle([40, CONTENT_Y + 56, W - 40, CONTENT_Y + 850], fill=(10, 14, 20), outline=(48, 54, 61), width=1)
        
        term_lines = [
            (0.5, "$ claude \"Analyze loaded plan SalesOrderHeader.sqlplan: why did operator 4 spill?\"", (56, 189, 248)),
            (1.5, "● Claude Code (via planview MCP server):", (139, 92, 246)),
            (2.2, "  I analyzed the operator tree and runtime execution metrics for SalesOrderHeader.sqlplan:", (203, 213, 225)),
            (2.9, "  1. Root Cause: Operator 4 (Hash Match) spilled 14,820 pages to TempDB.", (239, 68, 68)),
            (3.6, "     The cardinality estimator predicted 82,100 rows, but 1,240,500 rows arrived at runtime (15.1x divergence).", (245, 158, 11)),
            (4.3, "  2. Memory Grant Starvation: The 14 MB memory grant was exhausted immediately, forcing multi-pass disk spills.", (203, 213, 225)),
            (5.0, "  3. Recommended Remediation: Create the covering index:", (16, 185, 129)),
            (5.5, "     CREATE NONCLUSTERED INDEX IX_SalesOrderHeader_Covering", (56, 189, 248)),
            (6.0, "     ON Sales.SalesOrderHeader (OrderDate, CustomerID) INCLUDE (TotalDue);", (56, 189, 248)),
            (6.5, "  ✓ Result: Converts Clustered Index Scan to Index Seek, eliminates all spills, saves 84% I/O.", (16, 185, 129)),
            (6.8, "  [GCF Wire Format Efficiency: 34% fewer input tokens spent across session]", (148, 163, 184))
        ]
        
        ty = CONTENT_Y + 80
        for (t_show, line, col) in term_lines:
            if local_t >= t_show:
                draw.text((65, ty), line, font=FONT_CODE, fill=col)
                ty += 28
                
        # Cursor path
        if local_t < 1.0:
            p = get_bezier_point((450, 350), (600, 220), (700, 160), (780, 122), local_t / 1.0)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 1.5:
            cx, cy = 780, 122
            click_anim = max(0.0, 1.0 - (local_t - 1.0) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 3.0:
            p = get_bezier_point((780, 122), (600, 180), (350, 220), (220, CONTENT_Y + 90), (local_t - 1.5) / 1.5)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 220, CONTENT_Y + 90
            draw_cursor(draw, cx, cy)

    # -------------------------------------------------------------------------
    # SCENE 10 (72.0s - 78.0s): Save Report & Summary Completion
    # -------------------------------------------------------------------------
    else:
        local_t = t - 72.0
        canvas.paste(SC_ACTUAL_PLAN, (0, CONTENT_Y))
        draw_app_chrome(canvas, active_tab_idx=1, active_subtab='plan', status_info="● Comprehensive Plan Analysis Complete • 0 Regressions • Saved to ./reports/")
        draw = ImageDraw.Draw(canvas)
        
        # Save Report Toast
        draw_toast(draw, "✓ Analysis Report Saved Successfully", "Exported to ./reports/SalesOrderHeader.analysis.json & .txt")
        
        # Cursor path
        if local_t < 1.5:
            p = get_bezier_point((220, CONTENT_Y + 90), (150, 120), (80, 80), (35, 45), local_t / 1.5)
            draw_cursor(draw, p[0], p[1])
        elif local_t < 2.2:
            cx, cy = 35, 45
            click_anim = max(0.0, 1.0 - (local_t - 1.5) / 0.5)
            draw_cursor(draw, cx, cy, click_anim)
        elif local_t < 4.0:
            p = get_bezier_point((35, 45), (400, 250), (700, 450), (960, 540), (local_t - 2.2) / 1.8)
            draw_cursor(draw, p[0], p[1])
        else:
            cx, cy = 960, 540
            draw_cursor(draw, cx, cy)

    return canvas

def main():
    print("==================================================")
    print("🎬 RENDERING FULL-SCREEN REAL APP DEMONSTRATION")
    print(f"Resolution: {W}x{H} (1080p Screen Only)")
    print(f"Framerate:  {FPS} fps")
    print(f"Duration:   {TOTAL_DURATION:.1f} seconds ({TOTAL_FRAMES} frames)")
    print("==================================================")

    soundtrack_wav = "/tmp/showcase_audio_78.wav"
    if not os.path.exists(soundtrack_wav):
        print("Generating 78s soundtrack...")
        subprocess.run(["python3", "/tmp/generate_audio_78.py"], check=True)

    silent_mp4 = "/tmp/fullscreen_silent_raw.mp4"
    final_video_with_audio = "performance_room_fullscreen.mp4"
    final_video_silent = "performance_room_fullscreen_silent.mp4"

    ffmpeg_cmd = [
        'ffmpeg', '-y',
        '-f', 'rawvideo',
        '-vcodec', 'rawvideo',
        '-s', f'{W}x{H}',
        '-pix_fmt', 'rgb24',
        '-r', str(FPS),
        '-i', '-',
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-preset', 'fast',
        '-crf', '18',
        silent_mp4
    ]

    print("\nStarting video frame rendering & FFmpeg pipe encoding...")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    t0 = time.time()

    for f_idx in range(TOTAL_FRAMES):
        current_t = f_idx / FPS
        frame = render_frame_at_time(current_t)
        proc.stdin.write(frame.tobytes())
        
        if (f_idx + 1) % 300 == 0 or (f_idx + 1) == TOTAL_FRAMES:
            elapsed = time.time() - t0
            pct = (f_idx + 1) / TOTAL_FRAMES * 100.0
            fps_render = (f_idx + 1) / elapsed
            eta = (TOTAL_FRAMES - (f_idx + 1)) / fps_render
            print(f"  Frame {f_idx+1:04d}/{TOTAL_FRAMES} ({pct:5.1f}%) | Speed: {fps_render:5.1f} fps | ETA: {eta:4.1f}s")

    proc.stdin.close()
    proc.wait()

    if proc.returncode != 0:
        stderr = proc.stderr.read().decode('utf-8')
        print("FFmpeg encoding failed:", stderr)
        sys.exit(1)

    print("\nMultiplexing audio...")
    subprocess.run(['cp', silent_mp4, final_video_silent], check=True)

    merge_cmd = [
        'ffmpeg', '-y',
        '-i', silent_mp4,
        '-i', soundtrack_wav,
        '-c:v', 'copy',
        '-c:a', 'aac',
        '-b:a', '192k',
        '-shortest',
        final_video_with_audio
    ]
    res = subprocess.run(merge_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        print("Audio merge failed:", res.stderr.decode('utf-8'))
        sys.exit(1)

    # Copy to brain artifact directory
    brain_dir = "/Users/yug/.gemini/antigravity/brain/d8feb5e7-5b11-48f1-a6d1-74f3d1fe3a44"
    if os.path.exists(brain_dir):
        subprocess.run(['cp', final_video_with_audio, os.path.join(brain_dir, final_video_with_audio)], check=True)
        subprocess.run(['cp', final_video_silent, os.path.join(brain_dir, final_video_silent)], check=True)

    print("\n==================================================")
    print("🎉 SUCCESS! Full-screen interactive videos created:")
    print(f"1. {final_video_with_audio} (Voiceless, with ambient soundtrack)")
    print(f"2. {final_video_silent} (100% silent screen recording)")
    print("==================================================")

if __name__ == '__main__':
    main()
