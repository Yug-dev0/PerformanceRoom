# Performance Room

<p align="center">
  <a href="https://github.com/Yug-dev0/PerformanceRoom/stargazers"><img src="https://img.shields.io/github/stars/Yug-dev0/PerformanceRoom?style=for-the-badge&logo=github&color=gold&logoColor=black" alt="GitHub Stars"></a>
  <a href="https://github.com/Yug-dev0/PerformanceRoom/network/members"><img src="https://img.shields.io/github/forks/Yug-dev0/PerformanceRoom?style=for-the-badge&logo=github" alt="GitHub Forks"></a>
  <a href="https://github.com/Yug-dev0/PerformanceRoom/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Yug-dev0/PerformanceRoom?style=for-the-badge" alt="License: MIT"></a>
  <a href="https://github.com/Yug-dev0/PerformanceRoom/releases/latest"><img src="https://img.shields.io/github/v/release/Yug-dev0/PerformanceRoom?style=for-the-badge&color=blue" alt="Latest Release"></a>
  <a href="https://github.com/Yug-dev0/PerformanceRoom/issues"><img src="https://img.shields.io/github/issues/Yug-dev0/PerformanceRoom?style=for-the-badge" alt="Open Issues"></a>
  <a href="https://github.com/Yug-dev0/PerformanceRoom/commits/main"><img src="https://img.shields.io/github/last-commit/Yug-dev0/PerformanceRoom?style=for-the-badge" alt="Last Commit"></a>
  <a href="https://img.shields.io/badge/.NET-10.0-purple?style=for-the-badge&logo=dotnet"><img src="https://img.shields.io/badge/.NET-10.0-purple?style=for-the-badge&logo=dotnet" alt=".NET 10"></a>
  <a href="https://img.shields.io/badge/MCP-Ready-00ADD8?style=for-the-badge"><img src="https://img.shields.io/badge/MCP-Ready-00ADD8?style=for-the-badge" alt="Model Context Protocol"></a>
</p>

**Performance Room** is a cross-platform SQL Server execution plan analyzer, query optimization engine, and AI MCP server. It parses `.sqlplan` XML, automatically identifies performance bottlenecks across 40+ optimization rules, suggests missing indexes with executable DDL, and delivers actionable, severity-graded advice — available as a cross-platform desktop GUI (Avalonia), interactive terminal REPL / CLI tool, SSMS extension, and Blazor Web viewer.

Built for developers, DBAs, and SREs who want automated, deep-dive plan analysis without clicking through SSMS.

---

## 🎬 Fully Guided Video Walkthrough

Watch a comprehensive walkthrough demonstrating the complete feature set, visual inspection tree, and AI integrations in action:

▶️ **[Watch the Guided Video Walkthrough](https://drive.google.com/file/d/1MKB_rwrtErzSzLnSkb0c3hcAQ22eMxTo/view?usp=drive_link)**

---

## 📐 Architecture & System Design

Performance Room is engineered with a modular, decoupled architecture centered around a shared high-performance parsing and rule analysis engine (`PlanViewer.Core`).

```mermaid
flowchart TD
    subgraph InputSources["Input & Data Sources"]
        SQLPlanFile[".sqlplan Files / XML"]
        LiveSQL["Live SQL Server Instances"]
        QStore["SQL Server Query Store"]
        SSMSContext["SSMS Context Menu"]
    end

    subgraph CoreEngine["PlanViewer.Core (Analysis Engine)"]
        ShowPlanParser["ShowPlanParser\n(Streaming XML & Operator Topology)"]
        RuleEngine["30-Rule Optimization Engine\n(Memory, Spills, Estimates, Skew, Lookups)"]
        LayoutEngine["PlanLayoutEngine\n(Canvas Geometry & Divergence Colors)"]
        Attribution["Time & CPU Attribution Engine\n(Per-Thread & Self-Time Calculation)"]
        ResultMapper["ResultMapper & Exporters\n(JSON, GCF, Text, HTML)"]
    end

    subgraph Frontends["Execution Frontends"]
        DesktopApp["PlanViewer.App\n(Avalonia 12 Desktop GUI)"]
        CLITool["PlanViewer.Cli / planview\n(Terminal CLI & Interactive REPL)"]
        WebViewer["PlanViewer.Web\n(Blazor WebAssembly)"]
        SSMSExt["PlanViewer.Ssms\n(SSMS 21/22 VSIX Extension)"]
    end

    subgraph AIIntegrations["AI & Model Context Protocol"]
        MCPServer["Embedded MCP Server\n(HTTP & stdio Transport)"]
        AIAssistants["AI Agents & Tools\n(Claude Code, Cursor, Copilot)"]
    end

    InputSources --> CoreEngine
    CoreEngine --> Frontends
    DesktopApp <--> MCPServer
    CLITool <--> MCPServer
    MCPServer <--> AIAssistants
```

---

## 🖼️ Visual Showcase

### 1. Query Editor & One-Click Plan Capture
Write queries with syntax highlighting and SQL keyword completion, connect to any SQL Server instance, and capture estimated or actual execution plans with a single click.

![Query Editor](screenshots/Query%20Editor.png)

---

### 2. Actual Execution Plan with Plan Insights
Full graphical operator tree with SSMS-style operator icons, cost percentages, actual vs. estimate row counters, and color-coded warning badges. The **Plan Insights** panel displays runtime telemetry, missing index recommendations, parameter sniffing flags, and wait stats in real time.

![Actual Execution Plan](screenshots/Actual%20Execution%20Plan.png)

---

### 3. Minimap & Accuracy Ratio Divergence
The integrated minimap allows immediate panning across massive, complex plans. Color-coded links visually highlight operators where cardinality estimates diverge by orders of magnitude from actual runtime counts.

![Minimap and Colored Links](screenshots/minimap_and_planviewer_colored_actual_plan.png)

---

### 4. Multi-Statement Batch & Stored Procedure Navigation
Navigate complex stored procedures and multi-statement batches with ease. Click any statement in the statement grid to jump to its plan tree. Plan Insights inspects compiled vs. runtime parameter values to flag parameter sniffing.

![Navigate Stored Procedure Statements and Plans](screenshots/Navigate%20Stored%20Procedure%20Statements%20and%20Plans.png)

---

### 5. Operator Tooltip & Deep Properties Explorer
Hover over any operator for an aggregated metrics tooltip showing self-time, CPU, row counts, and parallelism details. Click to open the 30-section searchable properties panel with collapsible per-thread execution stats.

![Operator Tooltip](screenshots/Actual%20Execution%20Plan%20With%20Warning%20Tool%20Tip.png)

![Operator Properties](screenshots/Operator%20Properties.png)

---

### 6. "Advice for Humans" & "Advice for Robots"
Instant severity-scored analysis cards detailing fired rules, root-cause explanations, memory grant allocations, TempDB spills, and copyable index creation scripts. Includes plain-text copy for ticketing systems and JSON/GCF exports for automated pipelines.

![Advice for Humans](screenshots/Advice%20For%20Humans.png)

---

### 7. Side-by-Side Execution Plan Comparison
Direct metric-by-metric comparison between two execution plans. Statements are automatically scored as regressed or improved with delta chips across CPU, duration, logical reads, memory grants, and wait stats.

![Plan Comparison](screenshots/Plan%20Comparison.png)

---

### 8. Query Store Telemetry & Top Resource Consumers
Directly query SQL Server's Query Store to identify the top resource-consuming queries by CPU, duration, logical reads, physical reads, writes, memory, or execution count, and immediately analyze their plans.

![Query Store Integration](screenshots/performance_studio_querystore_analysis_top_cpu_by_query_hash.png)

![Query Store Metrics](screenshots/Query%20Store%20Integration.png)

---

### 9. Embedded MCP Server (AI-Assisted Query Tuning)
Interact with your execution plans natively through AI agents like Claude Code, Cursor, and Copilot. Ask conversational questions, request missing index evaluations, and receive optimization guidance through the built-in Model Context Protocol server.

![MCP Integration](screenshots/MCP%20Integration.png)

---

## ⚡ What It Detects: The 40+ Optimization Rules

Performance Room executes 40+ battle-tested optimization rules against every plan:

| Category | Optimization Rules & Detections |
| :--- | :--- |
| **Memory & Spills** | Large memory grants (>100MB), low grant usage ratio (<50%), Memory Grant Feedback oscillation (Rule 44), multi-level recursive TempDB spills (Rule 41), TempDB hash spills, sort spills, exchange spills |
| **Cardinality Estimates** | Severe estimate mismatches (>10x divergence), zero-row actuals on high-cost operators, row goal distortion |
| **Indexes & Lookups** | High-impact missing indexes with ready-to-run DDL (supports ONLINE, MAXDOP, DATA_COMPRESSION, SORT_IN_TEMPDB), Key Lookups, RID Lookups (heaps), scan residual predicates |
| **Parallelism** | Parallel thread skew (single thread doing >80% work), high-discard bitmap filter probe pushdown (Rule 46), ineffective parallelism, serial plan inhibit reasons, DOP tracking |
| **Joins & Filters** | Cartesian product & unconditional joins with combinatorial row explosion (Rule 40), oversized hash build input (Rule 43), high-execution nested loops, many-to-many merge join worktables, late filter placement |
| **Functions & UDFs** | T-SQL scalar UDF execution in query paths, CLR scalar functions, multi-statement TVF cardinality underestimation & loop thrashing (Rule 47), UDF CPU and elapsed time attribution |
| **Parameter Sniffing** | Compiled vs runtime parameter mismatch, OPTIMIZE FOR UNKNOWN, atypical parameter distribution |
| **Anti-Patterns** | Distinct Sort deduplication masking bad joins (Rule 42), leading wildcards (`LIKE '%val'`), non-SARGable predicates, implicit conversions preventing seek plans, NOT IN with nullable columns |
| **Compilation** | High compile CPU time, disproportionate compile-to-execution time ratio (Rule 45), compile memory limits exceeded, optimizer early aborts (TimeOut) |
| **Objects & Spools** | Table variable cardinality assumptions, CTE multiple evaluations, eager index spools, lazy spools, row count spools |
| **Attribution** | Operator self-time and CPU calculation with per-thread attribution across parallel execution zones |

---

## 📥 Download Pre-built Binaries

Pre-compiled, self-contained releases requiring **no .NET SDK** are available directly on the [Releases](https://github.com/Yug-dev0/PerformanceRoom/releases/latest) page:

| Operating System | Architecture | Package Archive |
| :--- | :--- | :--- |
| **Windows** | x64 | [PerformanceRoom-win-x64.zip](https://github.com/Yug-dev0/PerformanceRoom/releases/latest/download/PerformanceRoom-win-x64.zip) |
| **macOS** | Apple Silicon (arm64) | [PerformanceRoom-osx-arm64.zip](https://github.com/Yug-dev0/PerformanceRoom/releases/latest/download/PerformanceRoom-osx-arm64.zip) |
| **macOS** | Intel (x64) | [PerformanceRoom-osx-x64.zip](https://github.com/Yug-dev0/PerformanceRoom/releases/latest/download/PerformanceRoom-osx-x64.zip) |
| **Linux** | x64 | [PerformanceRoom-linux-x64.zip](https://github.com/Yug-dev0/PerformanceRoom/releases/latest/download/PerformanceRoom-linux-x64.zip) |

### macOS Gatekeeper Note
On macOS, clear the quarantine attribute after extracting:
```bash
xattr -cr PerformanceRoom.app
```
Then double-click `PerformanceRoom.app` to launch.

---

## 💻 CLI & Interactive REPL

### Install the .NET Global Tool
The `planview` command-line tool can be installed globally via .NET:

```bash
dotnet tool install -g PerformanceRoom.Cli
planview analyze --help
```

### Analyze Existing Plan Files
```bash
# JSON output (structured for automation and CI)
planview analyze slow_query.sqlplan

# Clean, formatted text report
planview analyze slow_query.sqlplan --output text

# GitHub-Flavored Markdown summary table (ideal for PR comments & issue reports)
planview analyze slow_query.sqlplan --output markdown

# Interactive Mermaid flowchart diagram (GitHub-native visual execution plan)
planview analyze slow_query.sqlplan --output mermaid

# Tabular CSV export for spreadsheet analysis (operators, missing indexes, waits)
planview analyze slow_query.sqlplan --output csv

# OASIS standard SARIF v2.1.0 (for GitHub Code Scanning and CI/CD security/code quality annotations)
planview analyze slow_query.sqlplan --output sarif

# Self-contained HTML interactive report
planview analyze slow_query.sqlplan --output html

# Focused summary: warnings and missing indexes only
planview analyze slow_query.sqlplan --output text --warnings-only

# CI/CD Quality Gate: exit with code 2 if any Critical or Warning findings occur
planview analyze slow_query.sqlplan --output sarif --fail-on warning
```

### Interactive REPL Mode
Launch a long-lived plan exploration session with rich shell commands:

```bash
planview repl
> open slow_query.sqlplan
[plan slow_query]> summary
[plan slow_query]> warnings --severity critical
[plan slow_query]> operators --top 10
[plan slow_query]> missing-indexes --json
[plan slow_query]> markdown
[plan slow_query]> mermaid
[plan slow_query]> diff fast_query
[plan slow_query]> close
> plan compare slow_query fast_query
```

### Live Server Plan Capture
Connect to live SQL Server instances, execute queries, and capture plans:

```bash
# Capture an actual execution plan (runs query)
planview analyze --server sql2022 --database AdventureWorks \
    --login sa --password YourPassword \
    --query "SELECT * FROM Sales.SalesOrderHeader WHERE OrderDate > '2024-01-01'" \
    --trust-cert --output-dir ./results/

# Capture estimated plan safely (does NOT execute query)
planview analyze --server sql2022 --database AdventureWorks \
    --login sa --password YourPassword \
    --query "SELECT * FROM Sales.SalesOrderHeader" \
    --estimated --trust-cert --output-dir ./results/
```

### Credential Store (OS Keychain)
Store credentials securely in Apple Keychain (macOS) or Windows Credential Manager (Windows):

```bash
planview credential add sql2022 --user sa
# Prompts for password securely — credentials never hit disk unencrypted
planview analyze --server sql2022 --database AdventureWorks --query "SELECT @@VERSION" --trust-cert
```

---

## 🤖 Model Context Protocol (MCP) Integration

Performance Room includes a built-in [Model Context Protocol](https://modelcontextprotocol.io) server, giving AI coding assistants direct, secure inspection of execution plans and Query Store metrics.

### 1. Enable MCP
In `~/.planview/settings.json`:
```json
{
  "mcp_enabled": true,
  "mcp_port": 5152
}
```

### 2. Connect Claude Code or Cursor
```bash
# Claude Code (HTTP transport)
claude mcp add --transport http --scope user performance-room http://localhost:5152/

# Or launch as stdio server directly from CLI
planview mcp serve
```

### 3. Available MCP Tools

| Tool Name | Scope | Description |
| :--- | :--- | :--- |
| `list_plans` | Discovery | Lists all execution plans currently loaded in memory |
| `get_connections` | Discovery | Lists active and saved database connections |
| `analyze_plan` | Analysis | Complete 30-rule optimization analysis with severity scores |
| `get_plan_summary` | Analysis | High-level summary of costs, DOP, runtime, and warning counts |
| `get_plan_warnings` | Analysis | Filtered warnings by severity (Critical / Warning / Info) |
| `get_missing_indexes` | Analysis | SQL Server missing index recommendations with DDL scripts |
| `get_plan_parameters` | Analysis | Parameter lists with compiled vs. runtime values |
| `get_expensive_operators` | Analysis | Top operators sorted by cost percentage, self-CPU, or elapsed time |
| `get_plan_xml` | Analysis | Raw `.sqlplan` XML of loaded statements |
| `compare_plans` | Comparison | Side-by-side regression and improvement scoring between plans |
| `plan_diff_engine` | Comparison | Automated regression gating and GFM Markdown diff summaries via `PlanDiffEngine` |
| `get_repro_script` | Diagnostics | Generates runnable `sp_executesql` reproduction script |
| `check_query_store` | Query Store | Verifies Query Store state and retention metrics |
| `get_query_store_top` | Query Store | Retrieves top resource-consuming queries via read-only DMVs |

### Compact Wire Format (GCF)
Set `PLANVIEWER_OUTPUT_FORMAT=gcf` to return MCP tool responses in [GCF (Graph Compact Format)](https://gcformat.com). GCF consolidates repeated field names into a unified header, reducing model token consumption by **30–40%** without information loss.

---

## 🔌 SSMS Extension

A native VSIX extension that injects **"Open in Performance Room"** directly into SQL Server Management Studio's execution plan right-click context menu (SSMS 18 through 22).

### Installation
1. Download `PlanViewer.Ssms.vsix` and `InstallSsmsExtension.exe` from the latest release.
2. Run `InstallSsmsExtension.exe` as Administrator.
3. The installer automatically discovers all installed SSMS versions (SSMS 21 & 22) and installs the package.
4. Restart SSMS.

---

## ⚙️ Configuration & Suppressions (`.planview.json`)

Configure rule behavior and suppress known false-positives via `.planview.json` in your project root or home directory. Add `"$schema"` for full IDE autocomplete and hover documentation:

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/Yug-dev0/PerformanceRoom/main/schema/planview.schema.json",
  "rules": {
    "disabled": [3],
    "severity_overrides": {
      "10": "Info"
    }
  },
  "suppressions": [
    {
      "query_hash": "0x00E1987CD1C28B4C",
      "rule": 10,
      "operator": "eventuous.Messages",
      "reason": "Managed library procedure. Clustered index owned by third-party vendor."
    },
    {
      "query_hash": "00e1987cd1c28b4c",
      "type": "Implicit Conversion",
      "reason": "Known type mismatch scheduled for sprint Q4 refactoring."
    }
  ]
}
```

---

## 🛠️ Build from Source

### Prerequisites
- [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0)
- Git

### Build & Test
```bash
git clone https://github.com/Yug-dev0/PerformanceRoom.git
cd PerformanceRoom

# Restore and compile solution
dotnet build PlanViewer.sln

# Run test suite (37 unit & regression suites)
dotnet test PlanViewer.sln

# Run Desktop GUI
dotnet run --project src/PlanViewer.App

# Run CLI Tool
dotnet run --project src/PlanViewer.Cli -- analyze --help
```

---

## 📄 License

This project is open-source under the [MIT License](LICENSE).  
Copyright (c) 2026 **Yug Patel**.
