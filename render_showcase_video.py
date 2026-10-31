#!/usr/bin/env python3
"""
Performance Room — Product Showcase Video Generator
Renders a 1080p 60fps / 30fps Full HD product showcase video highlighting
all features and capabilities of the Performance Room execution plan analyzer.
"""

import sys
import os
import time
import math
import subprocess
import numpy as np
import wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 30
CW, CH = 1271, 851  # Canvas inside window frame
WX, WY = 605, 100   # Window frame top-left position

# Fonts
FONT_HERO = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 50)
FONT_HERO_SUB = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
FONT_TITLE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 28)
FONT_SUB = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
FONT_CARD_TITLE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 15)
FONT_CARD_DESC = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
FONT_MONO = ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf', 13)
FONT_MONO_BOLD = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 13)
FONT_BADGE = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 11)

# Preload app icon
ICON_FAVICON = None
if os.path.exists('src/PlanViewer.Web/wwwroot/favicon.png'):
    ICON_FAVICON = Image.open('src/PlanViewer.Web/wwwroot/favicon.png').convert('RGBA')

# Preload and pre-scale screenshots
PRESCALED = {}
def prepare_prescaled():
    print("Pre-scaling screenshots for smooth video playback...")
    
    # 02 Query Editor
    qe = Image.open('screenshots/Query Editor.png').convert('RGB')
    PRESCALED['query_editor'] = qe.resize((1420, 851), Image.Resampling.LANCZOS)
    
    # 03 Actual Execution Plan
    aep = Image.open('screenshots/Actual Execution Plan.png').convert('RGB')
    PRESCALED['actual_plan'] = aep.resize((1450, 867), Image.Resampling.LANCZOS)
    
    # 04 Minimap (wide)
    mm = Image.open('screenshots/minimap_and_planviewer_colored_actual_plan.png').convert('RGB')
    PRESCALED['minimap'] = mm.resize((int(mm.width * CH / mm.height), CH), Image.Resampling.LANCZOS)
    
    # 05 Stored Procs
    sp = Image.open('screenshots/Navigate Stored Procedure Statements and Plans.png').convert('RGB')
    PRESCALED['stored_procs'] = sp.resize((1450, 867), Image.Resampling.LANCZOS)
    
    # 06 Tooltip & Operator Properties (Both exactly 1420x851)
    tt = Image.open('screenshots/Actual Execution Plan With Warning Tool Tip.png').convert('RGB')
    PRESCALED['operator_tooltip'] = tt.resize((1420, 851), Image.Resampling.LANCZOS)
    op = Image.open('screenshots/Operator Properties.png').convert('RGB')
    PRESCALED['operator_props'] = op.resize((1420, 851), Image.Resampling.LANCZOS)
    
    # 07 Advice For Humans (tall)
    afh = Image.open('screenshots/Advice For Humans.png').convert('RGB')
    PRESCALED['advice_for_humans'] = afh.resize((CW, int(afh.height * CW / afh.width)), Image.Resampling.LANCZOS)
    
    # 08 Plan Comparison (tall)
    pc = Image.open('screenshots/Plan Comparison.png').convert('RGB')
    PRESCALED['plan_comparison'] = pc.resize((CW, int(pc.height * CW / pc.width)), Image.Resampling.LANCZOS)
    
    # 09 Query Store (wide)
    qs = Image.open('screenshots/performance_studio_querystore_analysis_top_cpu_by_query_hash.png').convert('RGB')
    PRESCALED['query_store'] = qs.resize((int(qs.width * CH / qs.height), CH), Image.Resampling.LANCZOS)
    
    # 10 MCP Integration
    mcp = Image.open('screenshots/MCP Integration.png').convert('RGB')
    tw = 1350
    th = int(mcp.height * tw / mcp.width)
    mcp_scaled = mcp.resize((tw, th), Image.Resampling.LANCZOS)
    mcp_canvas = Image.new('RGB', (tw, CH), (13, 17, 23))
    mcp_canvas.paste(mcp_scaled, (0, int((CH - th)/2)))
    PRESCALED['mcp'] = mcp_canvas
    
    print("Pre-scaling complete!")

prepare_prescaled()

# Base canvas
BASE_CANVAS = Image.new('RGB', (W, H), (13, 17, 23))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([1400, -200, 2200, 600], fill=(56, 189, 248, 25))
gd.ellipse([-200, 700, 600, 1500], fill=(99, 102, 241, 20))
BASE_CANVAS = Image.alpha_composite(BASE_CANVAS.convert('RGBA'), glow).convert('RGB')

# Top bar static overlay
TOP_BAR = Image.new('RGBA', (W, 65), (15, 23, 42, 245))
tbd = ImageDraw.Draw(TOP_BAR)
tbd.line([0, 64, W, 64], fill=(30, 41, 59, 255), width=1)
if ICON_FAVICON:
    ico = ICON_FAVICON.resize((36, 36), Image.Resampling.LANCZOS)
    TOP_BAR.paste(ico, (32, 14), ico)
tbd.text((78, 21), "PERFORMANCE ROOM", font=FONT_CARD_TITLE, fill=(241, 245, 249))

# Window Chrome
WINDOW_CHROME = Image.new('RGBA', (CW + 4, CH + 44), (22, 27, 34, 255))
wcd = ImageDraw.Draw(WINDOW_CHROME)
wcd.rounded_rectangle([0, 0, CW + 3, CH + 43], radius=12, fill=(22, 27, 34, 255), outline=(48, 54, 61, 255), width=1)
wcd.rounded_rectangle([0, 0, CW + 3, 40], radius=12, fill=(30, 41, 59, 255))
wcd.ellipse([16, 14, 28, 26], fill=(239, 68, 68))
wcd.ellipse([36, 14, 48, 26], fill=(245, 158, 11))
wcd.ellipse([56, 14, 68, 26], fill=(16, 185, 129))

SCENES = [
    {
        'id': 'intro',
        'duration': 5.5,
        'type': 'hero_intro'
    },
    {
        'id': 'query_editor',
        'duration': 7.0,
        'type': 'split',
        'badge': '01 / QUERY STUDIO',
        'title': 'Query Editor & Live Plan Capture',
        'subtitle': 'Write T-SQL queries with syntax highlighting and capture Actual or Estimated execution plans directly.',
        'cards': [
            ("Syntax Highlighting & Autocomplete", "Full T-SQL editor with keyword suggestions and query formatting."),
            ("1-Click Plan Capture", "Capture live Actual plans or safe production Estimated plans."),
            ("Multi-Server Connection Manager", "Save connections with OS Keychain integration for secure credentials."),
            ("Zero SSMS Dependency", "Standalone cross-platform SQL query workspace for macOS & Linux.")
        ],
        'window_title': 'Performance Room — Query Editor [sql2022.AdventureWorks]',
        'prescaled_key': 'query_editor',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['query_editor'].width - CW
    },
    {
        'id': 'actual_plan',
        'duration': 7.5,
        'type': 'split',
        'badge': '02 / VISUAL EXECUTION PLAN',
        'title': 'Interactive Operator Tree & Insights',
        'subtitle': 'SSMS-standard operator icons, relative cost percentages, row counts, warning badges, and instant execution summary.',
        'cards': [
            ("SSMS-Compatible Operator Icons", "Familiar execution graph with exact operator subtree cost percentages."),
            ("Plan Insights Summary Panel", "Instant metrics for compile CPU, elapsed duration, and memory grant."),
            ("Wait Statistics Breakdown", "Top wait types identified with duration and wait count."),
            ("Visual Warning Badges", "Amber & red warning badges mark inefficient scans and spills.")
        ],
        'window_title': 'Performance Room — Actual Execution Plan [SalesOrderHeader.sqlplan]',
        'prescaled_key': 'actual_plan',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['actual_plan'].width - CW
    },
    {
        'id': 'minimap',
        'duration': 7.0,
        'type': 'split',
        'badge': '03 / MINIMAP & DIVERGENCE',
        'title': 'Plan Minimap & Estimate Divergence',
        'subtitle': 'Effortlessly navigate massive query trees with an interactive minimap and color-coded links highlighting estimate errors.',
        'cards': [
            ("High-Level Minimap", "Smooth pan & navigate through huge enterprise query plan trees."),
            ("Color-Coded Divergence Links", "Links colored by accuracy ratio highlight where estimates failed."),
            ("Spot 10x+ Estimate Mismatches", "Immediately isolate under-estimated row counts causing bad joins."),
            ("Fluid Drag & Zoom Canvas", "Responsive Avalonia canvas with smooth zooming controls.")
        ],
        'window_title': 'Performance Room — Minimap & Accuracy Ratio Divergence',
        'prescaled_key': 'minimap',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['minimap'].width - CW
    },
    {
        'id': 'stored_procs',
        'duration': 7.0,
        'type': 'split',
        'badge': '04 / STORED PROCEDURES & BATCHES',
        'title': 'Multi-Statement & Parameter Sniffing',
        'subtitle': 'Step through complex stored procedures and batches statement by statement with compiled vs. runtime parameter verification.',
        'cards': [
            ("Statement Grid Navigation", "Jump between individual statements in complex stored procedures."),
            ("Compiled vs. Runtime Values", "Compare parameter sniffing values causing suboptimal plan generation."),
            ("Per-Statement Subtree Cost %", "Identify the exact statement consuming 90%+ of batch duration."),
            ("Detailed Parameter Table", "Full data types and sniffed literal values displayed side-by-side.")
        ],
        'window_title': 'Performance Room — Multi-Statement Navigation [dbo.uspGetBillOfMaterials]',
        'prescaled_key': 'stored_procs',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['stored_procs'].width - CW
    },
    {
        'id': 'operator_properties',
        'duration': 7.5,
        'type': 'split',
        'badge': '05 / OPERATOR DEEP-DIVE',
        'title': 'Operator Tooltips & Folded Properties',
        'subtitle': 'Inspect deep operator metrics, execution counts, thread parallelism, and memory usage without noise.',
        'cards': [
            ("Grouped Hover Tooltips", "Clean summary of I/O costs, CPU time, rows, and thread distribution."),
            ("Folded Per-Thread Statistics", "Clean expander sections instead of scrolling hundreds of thread rows."),
            ("Instant Property Search Filter", "Find predicates, output columns, or object names immediately."),
            ("TempDB Spill Volume Scoring", "Identifies Hash Match, Sort, and Exchange TempDB spills.")
        ],
        'window_title': 'Performance Room — Operator Properties & Thread Breakdown',
        'motion': 'operator_cross'
    },
    {
        'id': 'advice_for_humans',
        'duration': 8.0,
        'type': 'split',
        'badge': '06 / AUTOMATED ADVICE ENGINE',
        'title': 'Advice For Humans — Actionable DBA Insights',
        'subtitle': 'Translates complex XML plans into plain-English diagnosis scored by severity (Info, Warning, Critical).',
        'cards': [
            ("Severity-Scored Diagnosis Cards", "Ranked warnings for memory grants, spills, scans, and thread skew."),
            ("Ready-to-Run Index Suggestions", "Extracts SQL Server index advice with instant CREATE INDEX DDL."),
            ("Memory Grant & Spill Diagnosis", "Detects queries hoarding memory or overflowing into TempDB."),
            ("1-Click Plain-Text Copy", "Copy formatted summary directly into Jira, GitHub, or Slack.")
        ],
        'window_title': 'Performance Room — Advice For Humans Diagnostic Report',
        'prescaled_key': 'advice_for_humans',
        'motion': 'scroll_y',
        'max_scroll_y': PRESCALED['advice_for_humans'].height - CH
    },
    {
        'id': 'plan_comparison',
        'duration': 7.5,
        'type': 'split',
        'badge': '07 / REGRESSION DETECTION',
        'title': 'Plan Comparison & Real Metric Diff',
        'subtitle': 'Compare two plans with intelligent delta chips scoring whether CPU, reads, duration, and memory improved or regressed.',
        'cards': [
            ("True Metric Diff Engine", "Compares logical reads, physical reads, CPU time, and duration."),
            ("Direction-Aware Delta Chips", "Identifies improvements vs. regressions with color-coded chips."),
            ("Statement-by-Statement Diff", "Scored statement comparison shows exactly what query changed."),
            ("Prevent Production Regressions", "Verify new indexes or query rewrites before deploying.")
        ],
        'window_title': 'Performance Room — Plan Comparison [Baseline vs Optimized]',
        'prescaled_key': 'plan_comparison',
        'motion': 'scroll_y',
        'max_scroll_y': PRESCALED['plan_comparison'].height - CH
    },
    {
        'id': 'query_store',
        'duration': 7.5,
        'type': 'split',
        'badge': '08 / QUERY STORE ANALYSIS',
        'title': 'SQL Server Query Store Ingestion',
        'subtitle': 'Harvest top queries directly from Query Store by CPU, duration, logical reads, or execution count.',
        'cards': [
            ("Top Resource Hogs by Hash", "Find the most expensive queries across your entire SQL Server."),
            ("Sort by CPU, Duration, or Reads", "Multi-metric analysis pinpointing production bottlenecks."),
            ("Direct Plan Ingestion", "Click any Query Store plan to load it directly into the visual analyzer."),
            ("SSMS-Free Diagnostics", "Query Store performance analysis natively on macOS and Linux.")
        ],
        'window_title': 'Performance Room — Query Store Top CPU Queries by Hash',
        'prescaled_key': 'query_store',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['query_store'].width - CW
    },
    {
        'id': 'mcp_integration',
        'duration': 7.5,
        'type': 'split',
        'badge': '09 / AI & MCP AGENTS',
        'title': 'Claude Code & Built-in MCP Server',
        'subtitle': 'Ask AI assistants to audit plans, suggest fixes, and explain query bottlenecks directly via built-in MCP.',
        'cards': [
            ("Native 'planview mcp serve'", "Standard Model Context Protocol server built directly into the CLI."),
            ("Autonomous Plan Diagnostics", "Ask Claude Code: 'What is making this query slow?'"),
            ("GCF Compact Wire Format", "Factors repeated schema tokens to save ~30% LLM input tokens."),
            ("Cursor & Claude Code Ready", "Seamless integration into your existing developer AI workflow.")
        ],
        'window_title': 'Performance Room — Claude Code MCP Analysis Terminal',
        'prescaled_key': 'mcp',
        'motion': 'pan_x',
        'max_pan_x': PRESCALED['mcp'].width - CW
    },
    {
        'id': 'cli_repl',
        'duration': 7.0,
        'type': 'terminal_scene',
        'badge': '10 / SCRIPTABLE CLI & REPL',
        'title': 'Cross-Platform CLI & Interactive REPL',
        'subtitle': 'Fast terminal workflow and scriptable automation for CI/CD pipelines, bash scripts, and DevOps.',
        'cards': [
            ("Command-Line Analysis", "'planview analyze' with JSON, text, and compact output options."),
            ("Interactive REPL Pilot", "Long-lived REPL exploration mode: open, inspect, and filter plans."),
            ("OS Keychain Integration", "Apple Keychain & Windows Credential Manager support."),
            ("Automated CI/CD Quality Gates", "Fail pull requests on execution plan spills or regressed reads.")
        ],
        'window_title': 'Terminal — planview cli & repl session (zsh)'
    },
    {
        'id': 'summary',
        'duration': 6.0,
        'type': 'hero_summary'
    }
]

# Precompute scene start and end times
cur_t = 0.0
for s in SCENES:
    s['start'] = cur_t
    s['end'] = cur_t + s['duration']
    cur_t += s['duration']
TOTAL_DURATION = cur_t
TOTAL_FRAMES = int(FPS * TOTAL_DURATION)

# Pre-render static split scene layouts
STATIC_SPLIT_BASES = {}
def prepare_static_split_bases():
    print("Pre-rendering static split scene layouts...")
    for idx, s in enumerate(SCENES):
        if s['type'] != 'split':
            continue
        c = BASE_CANVAS.copy()
        
        # Paste top bar
        c.paste(TOP_BAR, (0, 0), TOP_BAR)
        draw = ImageDraw.Draw(c)
        
        # Center Badge Pill
        badge_text = s['badge']
        bw = draw.textlength(badge_text, font=FONT_BADGE)
        bx = (W - bw) / 2
        draw.rounded_rectangle([bx - 16, 16, bx + bw + 16, 48], radius=16, fill=(30, 41, 59), outline=(56, 189, 248), width=1)
        draw.text((bx, 24), badge_text, font=FONT_BADGE, fill=(56, 189, 248))
        
        # Scene counter
        draw.text((W - 180, 24), f"FEATURE {idx+1:02d} / {len(SCENES):02d}", font=FONT_MONO, fill=(148, 163, 184))
        
        # Left titles
        draw.text((40, 105), s['title'], font=FONT_TITLE, fill=(255, 255, 255))
        draw.text((40, 155), s['subtitle'], font=FONT_SUB, fill=(148, 163, 184))
        
        # Left feature cards
        cy = 230
        colors = [(56, 189, 248), (16, 185, 129), (245, 158, 11), (139, 92, 246)]
        for i, (ct, cd) in enumerate(s['cards']):
            draw.rounded_rectangle([40, cy, 570, cy + 85], radius=10, fill=(22, 27, 34), outline=(48, 54, 61), width=1)
            acc = colors[i % len(colors)]
            draw.rounded_rectangle([40, cy, 46, cy + 85], radius=4, fill=acc)
            draw.rounded_rectangle([58, cy + 12, 82, cy + 34], radius=6, fill=(30, 41, 59))
            draw.text((64, cy + 15), f"0{i+1}", font=FONT_BADGE, fill=acc)
            draw.text((92, cy + 14), ct, font=FONT_CARD_TITLE, fill=(241, 245, 249))
            draw.text((58, cy + 42), cd, font=FONT_CARD_DESC, fill=(148, 163, 184))
            cy += 98
            
        # Quick Tip Box
        draw.rounded_rectangle([40, cy + 5, 570, cy + 65], radius=8, fill=(15, 23, 42), outline=(56, 189, 248, 100), width=1)
        draw.text((55, cy + 18), "💡 PERFORMANCE ROOM ARCHITECTURE", font=FONT_BADGE, fill=(56, 189, 248))
        draw.text((55, cy + 36), "Parses .sqlplan XML without SSMS • Cross-platform Avalonia UI", font=FONT_CARD_DESC, fill=(203, 213, 225))
        
        # Window Frame Chrome
        c.paste(WINDOW_CHROME, (WX, WY), WINDOW_CHROME)
        
        # Window Title
        wt = s.get('window_title', 'Performance Room')
        wtw = draw.textlength(wt, font=FONT_BADGE)
        draw.text((WX + (CW + 4 - wtw)/2, WY + 13), wt, font=FONT_BADGE, fill=(203, 213, 225))
        
        STATIC_SPLIT_BASES[s['id']] = c

prepare_static_split_bases()

# Terminal Scene Base
TERMINAL_BASE = BASE_CANVAS.copy()
TERMINAL_BASE.paste(TOP_BAR, (0, 0), TOP_BAR)
tb_draw = ImageDraw.Draw(TERMINAL_BASE)
tb_badge = "10 / SCRIPTABLE CLI & REPL"
tb_w = tb_draw.textlength(tb_badge, font=FONT_BADGE)
tb_x = (W - tb_w) / 2
tb_draw.rounded_rectangle([tb_x - 16, 16, tb_x + tb_w + 16, 48], radius=16, fill=(30, 41, 59), outline=(56, 189, 248), width=1)
tb_draw.text((tb_x, 24), tb_badge, font=FONT_BADGE, fill=(56, 189, 248))
tb_draw.text((W - 180, 24), f"FEATURE 11 / {len(SCENES):02d}", font=FONT_MONO, fill=(148, 163, 184))

cli_scene = SCENES[10]
tb_draw.text((40, 105), cli_scene['title'], font=FONT_TITLE, fill=(255, 255, 255))
tb_draw.text((40, 155), cli_scene['subtitle'], font=FONT_SUB, fill=(148, 163, 184))

cy = 230
colors = [(56, 189, 248), (16, 185, 129), (245, 158, 11), (139, 92, 246)]
for i, (ct, cd) in enumerate(cli_scene['cards']):
    tb_draw.rounded_rectangle([40, cy, 570, cy + 85], radius=10, fill=(22, 27, 34), outline=(48, 54, 61), width=1)
    acc = colors[i % len(colors)]
    tb_draw.rounded_rectangle([40, cy, 46, cy + 85], radius=4, fill=acc)
    tb_draw.rounded_rectangle([58, cy + 12, 82, cy + 34], radius=6, fill=(30, 41, 59))
    tb_draw.text((64, cy + 15), f"0{i+1}", font=FONT_BADGE, fill=acc)
    tb_draw.text((92, cy + 14), ct, font=FONT_CARD_TITLE, fill=(241, 245, 249))
    tb_draw.text((58, cy + 42), cd, font=FONT_CARD_DESC, fill=(148, 163, 184))
    cy += 98
    
tb_draw.rounded_rectangle([40, cy + 5, 570, cy + 65], radius=8, fill=(15, 23, 42), outline=(56, 189, 248, 100), width=1)
tb_draw.text((55, cy + 18), "⚡ CI/CD INTEGRATION COMMAND", font=FONT_BADGE, fill=(56, 189, 248))
tb_draw.text((55, cy + 36), "planview analyze query.sqlplan --compact --warnings-only", font=FONT_MONO, fill=(203, 213, 225))

# Terminal Window Frame
tb_draw.rounded_rectangle([WX, WY, WX + CW + 4, WY + CH + 44], radius=12, fill=(10, 14, 20), outline=(48, 54, 61), width=1)
tb_draw.rounded_rectangle([WX, WY, WX + CW + 4, WY + 40], radius=12, fill=(22, 27, 34))
tb_draw.ellipse([WX + 16, WY + 14, WX + 28, WY + 26], fill=(239, 68, 68))
tb_draw.ellipse([WX + 36, WY + 14, WX + 48, WY + 26], fill=(245, 158, 11))
tb_draw.ellipse([WX + 56, WY + 14, WX + 68, WY + 26], fill=(16, 185, 129))
t_title = "Terminal — planview cli & repl session (zsh)"
t_tw = tb_draw.textlength(t_title, font=FONT_BADGE)
tb_draw.text((WX + (CW + 4 - t_tw)/2, WY + 13), t_title, font=FONT_BADGE, fill=(203, 213, 225))

TERMINAL_SCRIPT = [
    (0.0, "$ dotnet tool install -g PerformanceRoom.Cli", (148, 163, 184)),
    (0.5, "You can invoke the tool using the following command: planview", (16, 185, 129)),
    (1.0, "$ planview analyze ./plans/heavy_batch.sqlplan --output text", (56, 189, 248)),
    (1.5, "┌─────────────────────────────────────────────────────────────┐", (100, 116, 139)),
    (1.7, "│ PERFORMANCE ROOM PLAN ANALYSIS REPORT                       │", (241, 245, 249)),
    (1.9, "│ Target: heavy_batch.sqlplan | Statements: 3 | Total Cost: 100%│", (148, 163, 184)),
    (2.1, "└─────────────────────────────────────────────────────────────┘", (100, 116, 139)),
    (2.4, "  [CRITICAL] TempDB Spill in Hash Match (Node 4): 18,430 pages spilled", (239, 68, 68)),
    (2.8, "  [WARNING]  Missing Index on Sales.SalesOrderDetail (SalesOrderID)", (245, 158, 11)),
    (3.1, "             CREATE NONCLUSTERED INDEX IX_SalesOrder_Covering", (56, 189, 248)),
    (3.3, "             ON Sales.SalesOrderDetail (SalesOrderID) INCLUDE (LineTotal);", (56, 189, 248)),
    (3.8, "$ planview repl", (56, 189, 248)),
    (4.2, "[Performance Room REPL v0.11.0 — Interactive Plan Session]", (139, 92, 246)),
    (4.6, "[plan heavy_batch]> open ./plans/heavy_batch.sqlplan", (241, 245, 249)),
    (5.0, "[plan heavy_batch]> warnings --severity critical", (241, 245, 249)),
    (5.3, "Found 1 Critical issue: Operator 4 (Hash Match) spilled 144 MB memory", (239, 68, 68)),
    (5.7, "$ planview mcp serve", (56, 189, 248)),
    (6.1, "✓ Model Context Protocol (MCP) server listening on stdio (GCF/JSON enabled)", (16, 185, 129))
]

def render_hero_intro(local_t, current_t):
    canvas = BASE_CANVAS.copy()
    draw = ImageDraw.Draw(canvas)
    
    canvas.paste(TOP_BAR, (0, 0), TOP_BAR)
    
    badge_text = "✦ OPEN SOURCE SQL SERVER PERFORMANCE TOOLING"
    bw = draw.textlength(badge_text, font=FONT_BADGE)
    bx = (W - bw) / 2
    draw.rounded_rectangle([bx - 16, 16, bx + bw + 16, 48], radius=16, fill=(30, 41, 59), outline=(56, 189, 248), width=1)
    draw.text((bx, 24), badge_text, font=FONT_BADGE, fill=(56, 189, 248))
    
    # Progress & Bottom bar
    draw.rectangle([0, 1030, W, H], fill=(15, 23, 42))
    draw.line([0, 1030, W, 1030], fill=(30, 41, 59), width=1)
    draw.rectangle([0, 1076, int(W * (current_t / TOTAL_DURATION)), 1080], fill=(56, 189, 248))
    draw.text((40, 1046), "• Overview & Architecture", font=FONT_BADGE, fill=(148, 163, 184))
    draw.text((W - 380, 1046), "github.com/Yug-dev0/PerformanceRoom", font=FONT_MONO, fill=(56, 189, 248))
    
    # Center App Icon
    if ICON_FAVICON:
        ico = ICON_FAVICON.resize((120, 120), Image.Resampling.LANCZOS)
        canvas.paste(ico, (int((W - 120)/2), 160), ico)
        
    title = "PERFORMANCE ROOM"
    tw = draw.textlength(title, font=FONT_HERO)
    draw.text(((W - tw)/2, 310), title, font=FONT_HERO, fill=(255, 255, 255))
    
    sub = "Cross-Platform SQL Server Execution Plan Analyzer & AI Optimizer"
    sw = draw.textlength(sub, font=FONT_HERO_SUB)
    draw.text(((W - sw)/2, 385), sub, font=FONT_HERO_SUB, fill=(56, 189, 248))
    
    sub2 = "Parses .sqlplan XML, identifies performance bottlenecks, suggests missing indexes, and enables AI-assisted tuning."
    s2w = draw.textlength(sub2, font=FONT_SUB)
    draw.text(((W - s2w)/2, 425), sub2, font=FONT_SUB, fill=(148, 163, 184))
    
    pillars = [
        ("⚡ Fast Plan Diagnostics", "Instant warnings for spills, large memory grants, skew & implicit conversions.", (56, 189, 248)),
        ("🧠 Built-In MCP AI Server", "Exposes .sqlplan tools directly to Claude Code & AI coding assistants.", (139, 92, 246)),
        ("⚖️ Direction-Aware Plan Diff", "Metric diff scoring whether CPU, reads, and duration improved or regressed.", (16, 185, 129)),
        ("🖥️ Native GUI, CLI & REPL", "Desktop app with interactive minimap, plus CLI automation for CI/CD.", (245, 158, 11))
    ]
    
    pw = 420
    gap = 25
    total_pw = len(pillars) * pw + (len(pillars) - 1) * gap
    start_px = int((W - total_pw) / 2)
    py = 520
    
    for i, (pt, pd, pcol) in enumerate(pillars):
        px = start_px + i * (pw + gap)
        draw.rounded_rectangle([px, py, px + pw, py + 240], radius=12, fill=(22, 27, 34), outline=(48, 54, 61), width=1)
        draw.rounded_rectangle([px, py, px + pw, py + 6], radius=4, fill=pcol)
        draw.text((px + 24, py + 35), pt, font=FONT_TITLE, fill=(255, 255, 255))
        draw.text((px + 24, py + 95), pd, font=FONT_SUB, fill=(148, 163, 184))
        
        tags = ["100% Offline XML Parsing", "JSON / GCF Output", "Delta Chips Metric Diff", "Win • macOS • Linux"]
        draw.rounded_rectangle([px + 24, py + 180, px + pw - 24, py + 215], radius=6, fill=(30, 41, 59))
        draw.text((px + 40, py + 190), tags[i], font=FONT_BADGE, fill=pcol)
        
    return canvas

def render_hero_summary(local_t, current_t):
    canvas = BASE_CANVAS.copy()
    draw = ImageDraw.Draw(canvas)
    
    canvas.paste(TOP_BAR, (0, 0), TOP_BAR)
    
    badge_text = "✦ SUMMARY & GETTING STARTED"
    bw = draw.textlength(badge_text, font=FONT_BADGE)
    bx = (W - bw) / 2
    draw.rounded_rectangle([bx - 16, 16, bx + bw + 16, 48], radius=16, fill=(30, 41, 59), outline=(56, 189, 248), width=1)
    draw.text((bx, 24), badge_text, font=FONT_BADGE, fill=(56, 189, 248))
    
    draw.rectangle([0, 1030, W, H], fill=(15, 23, 42))
    draw.line([0, 1030, W, 1030], fill=(30, 41, 59), width=1)
    draw.rectangle([0, 1076, int(W * (current_t / TOTAL_DURATION)), 1080], fill=(56, 189, 248))
    draw.text((40, 1046), "• Download & Availability", font=FONT_BADGE, fill=(148, 163, 184))
    draw.text((W - 380, 1046), "github.com/Yug-dev0/PerformanceRoom", font=FONT_MONO, fill=(56, 189, 248))
    
    if ICON_FAVICON:
        ico = ICON_FAVICON.resize((100, 100), Image.Resampling.LANCZOS)
        canvas.paste(ico, (int((W - 100)/2), 120), ico)
        
    title = "Experience Performance Room"
    tw = draw.textlength(title, font=FONT_HERO)
    draw.text(((W - tw)/2, 240), title, font=FONT_HERO, fill=(255, 255, 255))
    
    sub = "The Modern Cross-Platform SQL Server Execution Plan Analyzer"
    sw = draw.textlength(sub, font=FONT_HERO_SUB)
    draw.text(((W - sw)/2, 310), sub, font=FONT_HERO_SUB, fill=(56, 189, 248))
    
    platforms = [
        ("🪟 Windows (x64)", "PerformanceRoom-win-x64.zip\nSelf-contained executable.\nNo SDK required.", (56, 189, 248)),
        ("🍏 macOS (ARM64 & Intel)", "PerformanceRoom-osx-arm64.zip\nNative Apple Silicon & Intel.\nStandalone desktop app.", (16, 185, 129)),
        ("🐧 Linux (x64)", "PerformanceRoom-linux-x64.zip\nCross-platform GUI & CLI.\nReady for servers and DevOps.", (245, 158, 11))
    ]
    
    card_w = 420
    gap = 30
    total_w = 3 * card_w + 2 * gap
    start_x = int((W - total_w) / 2)
    card_y = 390
    
    for i, (pt, pd, pcol) in enumerate(platforms):
        cx = start_x + i * (card_w + gap)
        draw.rounded_rectangle([cx, card_y, cx + card_w, card_y + 190], radius=12, fill=(22, 27, 34), outline=(48, 54, 61), width=1)
        draw.rounded_rectangle([cx, card_y, cx + card_w, card_y + 6], radius=4, fill=pcol)
        draw.text((cx + 25, card_y + 30), pt, font=FONT_TITLE, fill=(255, 255, 255))
        draw.text((cx + 25, card_y + 80), pd, font=FONT_SUB, fill=(148, 163, 184), spacing=6)
        
    box_w = 1100
    box_x = int((W - box_w) / 2)
    box_y = 620
    draw.rounded_rectangle([box_x, box_y, box_x + box_w, box_y + 130], radius=12, fill=(15, 23, 42), outline=(56, 189, 248, 140), width=1)
    draw.text((box_x + 30, box_y + 20), "⚡ INSTALL VIA .NET TOOL (Cross-Platform):", font=FONT_BADGE, fill=(56, 189, 248))
    draw.text((box_x + 30, box_y + 50), "dotnet tool install -g PerformanceRoom.Cli", font=FONT_HERO_SUB, fill=(255, 255, 255))
    draw.text((box_x + 30, box_y + 88), "planview analyze my_plan.sqlplan --output text", font=FONT_SUB, fill=(148, 163, 184))
    
    footer_text = "100% Free & Open Source under MIT License • GitHub: github.com/Yug-dev0/PerformanceRoom"
    ftw = draw.textlength(footer_text, font=FONT_SUB)
    draw.text(((W - ftw)/2, 800), footer_text, font=FONT_SUB, fill=(203, 213, 225))
    
    return canvas

def render_frame_for_scene(s, local_t, current_t):
    prog = local_t / s['duration']
    
    if s['type'] == 'hero_intro':
        return render_hero_intro(local_t, current_t)
    elif s['type'] == 'hero_summary':
        return render_hero_summary(local_t, current_t)
    elif s['type'] == 'terminal_scene':
        c = TERMINAL_BASE.copy()
        draw = ImageDraw.Draw(c)
        
        # Bottom bar
        draw.rectangle([0, 1030, W, H], fill=(15, 23, 42))
        draw.line([0, 1030, W, 1030], fill=(30, 41, 59), width=1)
        draw.rectangle([0, 1076, int(W * (current_t / TOTAL_DURATION)), 1080], fill=(56, 189, 248))
        draw.text((40, 1046), f"• {s['title']}", font=FONT_BADGE, fill=(148, 163, 184))
        draw.text((W - 380, 1046), "github.com/Yug-dev0/PerformanceRoom", font=FONT_MONO, fill=(56, 189, 248))
        
        term_x = WX + 35
        term_y = WY + 65
        for (t_show, line, col) in TERMINAL_SCRIPT:
            if local_t >= t_show:
                draw.text((term_x, term_y), line, font=FONT_MONO, fill=col)
                term_y += 34
        if int(local_t * 3) % 2 == 0 and term_y < WY + CH - 40:
            draw.text((term_x, term_y), "❯ █", font=FONT_MONO, fill=(56, 189, 248))
        return c
    else: # split scene
        c = STATIC_SPLIT_BASES[s['id']].copy()
        
        if s['motion'] == 'operator_cross':
            if prog < 0.45:
                img_src = PRESCALED['operator_tooltip']
            elif prog >= 0.55:
                img_src = PRESCALED['operator_props']
            else:
                alpha = (prog - 0.45) / 0.10
                img_src = Image.blend(PRESCALED['operator_tooltip'], PRESCALED['operator_props'], alpha)
            pan_x = int(prog * 100)
            cropped = img_src.crop((pan_x, 0, pan_x + CW, CH))
        elif s['motion'] == 'scroll_y':
            img_src = PRESCALED[s['prescaled_key']]
            scroll_y = int(prog * s.get('max_scroll_y', 0))
            cropped = img_src.crop((0, scroll_y, CW, scroll_y + CH))
        else: # pan_x
            img_src = PRESCALED[s['prescaled_key']]
            pan_x = int(prog * s.get('max_pan_x', 0))
            cropped = img_src.crop((pan_x, 0, pan_x + CW, CH))
            
        c.paste(cropped, (WX + 2, WY + 42))
        
        draw = ImageDraw.Draw(c)
        draw.rectangle([0, 1030, W, H], fill=(15, 23, 42))
        draw.line([0, 1030, W, 1030], fill=(30, 41, 59), width=1)
        draw.rectangle([0, 1076, int(W * (current_t / TOTAL_DURATION)), 1080], fill=(56, 189, 248))
        draw.text((40, 1046), f"• {s['title']}", font=FONT_BADGE, fill=(148, 163, 184))
        draw.text((W - 380, 1046), "github.com/Yug-dev0/PerformanceRoom", font=FONT_MONO, fill=(56, 189, 248))
        return c

def main():
    print(f"==================================================")
    print(f"🎬 BUILDING PERFORMANCE ROOM SHOWCASE VIDEO")
    print(f"Resolution: {W}x{H} (1080p Full HD)")
    print(f"Framerate:  {FPS} fps")
    print(f"Duration:   {TOTAL_DURATION:.1f} seconds ({TOTAL_FRAMES} frames)")
    print(f"Scenes:     {len(SCENES)} distinct chapters")
    print(f"==================================================")

    soundtrack_wav = "/tmp/showcase_soundtrack.wav"
    if not os.path.exists(soundtrack_wav):
        print("Generating ambient soundtrack...")
        subprocess.run(["python3", "/tmp/generate_audio.py"], check=True)

    silent_mp4 = "/tmp/showcase_silent_raw.mp4"
    final_video_with_audio = "performance_room_showcase.mp4"
    final_video_silent = "performance_room_showcase_silent.mp4"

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
        '-crf', '19',
        silent_mp4
    ]

    print("\nStarting video frame rendering & FFmpeg pipe encoding...")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    t0 = time.time()
    FADE_FRAMES = 12

    for f_idx in range(TOTAL_FRAMES):
        current_t = f_idx / FPS
        
        # Identify active scene
        active_idx = 0
        for idx, s in enumerate(SCENES):
            if s['start'] <= current_t < s['end']:
                active_idx = idx
                break
            elif current_t >= SCENES[-1]['start']:
                active_idx = len(SCENES) - 1
                
        cur_scene = SCENES[active_idx]
        local_t = current_t - cur_scene['start']
        
        # Transition check
        frames_from_scene_end = int((cur_scene['end'] - current_t) * FPS)
        
        if frames_from_scene_end < FADE_FRAMES and active_idx < len(SCENES) - 1:
            next_scene = SCENES[active_idx + 1]
            alpha = 1.0 - (frames_from_scene_end / float(FADE_FRAMES))
            alpha = max(0.0, min(1.0, alpha))
            
            frame_a = render_frame_for_scene(cur_scene, local_t, current_t)
            frame_b = render_frame_for_scene(next_scene, 0.0, current_t)
            frame = Image.blend(frame_a, frame_b, alpha)
        else:
            frame = render_frame_for_scene(cur_scene, local_t, current_t)
            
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
        print("FFmpeg video encoding failed:", stderr)
        sys.exit(1)

    elapsed_video = time.time() - t0
    print(f"✓ Silent video rendered in {elapsed_video:.1f}s!")

    print("\nMultiplexing audio and finalizing files...")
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

    # Copy to brain artifact directory as well
    brain_dir = "/Users/yug/.gemini/antigravity/brain/d8feb5e7-5b11-48f1-a6d1-74f3d1fe3a44"
    if os.path.exists(brain_dir):
        subprocess.run(['cp', final_video_with_audio, os.path.join(brain_dir, final_video_with_audio)], check=True)
        subprocess.run(['cp', final_video_silent, os.path.join(brain_dir, final_video_silent)], check=True)

    print(f"\n==================================================")
    print(f"🎉 SUCCESS! Showcase videos created successfully:")
    print(f"1. {final_video_with_audio} (Voiceless, with ambient soundtrack)")
    print(f"2. {final_video_silent} (100% silent video)")
    print(f"==================================================")

if __name__ == '__main__':
    main()
