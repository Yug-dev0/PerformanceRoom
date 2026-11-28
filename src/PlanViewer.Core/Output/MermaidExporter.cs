using System.Globalization;
using System.Text;
using PlanViewer.Core.Models;

namespace PlanViewer.Core.Output;

/// <summary>
/// Exports a SQL Server execution plan operator tree to GitHub-Flavored Markdown Mermaid diagrams.
/// </summary>
public static class MermaidExporter
{
    public static string Export(PlanStatement statement, bool rightToLeft = true)
    {
        ArgumentNullException.ThrowIfNull(statement);
        if (statement.RootNode == null)
            return "```mermaid\nflowchart LR\n    empty[\"Empty Plan Tree\"]\n```";

        return Export(statement.RootNode, rightToLeft);
    }

    public static string Export(AnalysisResult result, bool rightToLeft = true)
    {
        ArgumentNullException.ThrowIfNull(result);
        var sb = new StringBuilder();
        for (int i = 0; i < result.Statements.Count; i++)
        {
            var stmt = result.Statements[i];
            if (stmt.OperatorTree != null)
            {
                if (result.Statements.Count > 1)
                {
                    sb.AppendLine($"### Statement {i + 1}: {stmt.StatementType}");
                    sb.AppendLine();
                }
                sb.AppendLine(Export(stmt.OperatorTree, rightToLeft));
                sb.AppendLine();
            }
        }
        return sb.Length > 0 ? sb.ToString().TrimEnd() : "```mermaid\nflowchart LR\n    empty[\"Empty Plan Tree\"]\n```";
    }

    public static string Export(OperatorResult rootNode, bool rightToLeft = true)
    {
        ArgumentNullException.ThrowIfNull(rootNode);

        var sb = new StringBuilder();
        var direction = rightToLeft ? "RL" : "TD";
        sb.AppendLine("```mermaid");
        sb.AppendLine($"flowchart {direction}");

        var criticalNodes = new HashSet<int>();
        var warningNodes = new HashSet<int>();

        TraverseOperatorNodes(rootNode, sb, criticalNodes, warningNodes);

        sb.AppendLine();
        sb.AppendLine("    classDef critical fill:#ffcdd2,stroke:#b71c1c,stroke-width:2px;");
        sb.AppendLine("    classDef warning fill:#fff9c4,stroke:#f57f17,stroke-width:2px;");
        sb.AppendLine("    classDef normal fill:#f5f5f5,stroke:#757575,stroke-width:1px;");

        if (criticalNodes.Count > 0)
            sb.AppendLine($"    class {string.Join(",", criticalNodes.Select(id => $"n{id}"))} critical;");
        if (warningNodes.Count > 0)
            sb.AppendLine($"    class {string.Join(",", warningNodes.Select(id => $"n{id}"))} warning;");

        sb.AppendLine("```");
        return sb.ToString();
    }

    private static void TraverseOperatorNodes(
        OperatorResult node,
        StringBuilder sb,
        HashSet<int> criticalNodes,
        HashSet<int> warningNodes)
    {
        var nodeId = $"n{node.NodeId}";
        var badge = "";
        if (node.Warnings.Any(w => string.Equals(w.Severity, "Critical", StringComparison.OrdinalIgnoreCase)))
        {
            badge = "🚨 ";
            criticalNodes.Add(node.NodeId);
        }
        else if (node.Warnings.Any(w => string.Equals(w.Severity, "Warning", StringComparison.OrdinalIgnoreCase)))
        {
            badge = "⚠️ ";
            warningNodes.Add(node.NodeId);
        }

        var opName = Escape(node.PhysicalOp ?? "Operator");
        var details = new StringBuilder();
        details.Append(badge).Append("<b>").Append(opName).Append("</b>");

        if (!string.IsNullOrEmpty(node.LogicalOp) && node.LogicalOp != node.PhysicalOp)
            details.Append("<br/><i>").Append(Escape(node.LogicalOp)).Append("</i>");

        if (node.ActualRows.HasValue && node.ActualRows.Value > 0)
        {
            details.Append("<br/>Rows: ").Append(node.ActualRows.Value.ToString("N0", CultureInfo.InvariantCulture));
            if (node.ActualElapsedMs.HasValue && node.ActualElapsedMs.Value > 0)
                details.Append(" · ").Append(node.ActualElapsedMs.Value.ToString("N0", CultureInfo.InvariantCulture)).Append("ms");
        }
        else if (node.EstimatedRows > 0)
        {
            details.Append("<br/>Est: ").Append(((long)node.EstimatedRows).ToString("N0", CultureInfo.InvariantCulture)).Append(" rows");
        }

        sb.AppendLine($"    {nodeId}[\"{details}\"]");

        foreach (var child in node.Children)
        {
            var childId = $"n{child.NodeId}";
            var edgeLabel = "";
            if (child.ActualRows.HasValue && child.ActualRows.Value > 0)
                edgeLabel = $"|{child.ActualRows.Value.ToString("N0", CultureInfo.InvariantCulture)} rows|";
            else if (child.EstimatedRows > 0)
                edgeLabel = $"|{((long)child.EstimatedRows).ToString("N0", CultureInfo.InvariantCulture)} rows|";

            sb.AppendLine($"    {childId} -->{edgeLabel} {nodeId}");
            TraverseOperatorNodes(child, sb, criticalNodes, warningNodes);
        }
    }

    public static string Export(PlanNode rootNode, bool rightToLeft = true)
    {
        ArgumentNullException.ThrowIfNull(rootNode);

        var sb = new StringBuilder();
        var direction = rightToLeft ? "RL" : "TD";
        sb.AppendLine("```mermaid");
        sb.AppendLine($"flowchart {direction}");

        var criticalNodes = new HashSet<int>();
        var warningNodes = new HashSet<int>();

        TraverseNodes(rootNode, sb, criticalNodes, warningNodes);

        sb.AppendLine();
        sb.AppendLine("    classDef critical fill:#ffcdd2,stroke:#b71c1c,stroke-width:2px;");
        sb.AppendLine("    classDef warning fill:#fff9c4,stroke:#f57f17,stroke-width:2px;");
        sb.AppendLine("    classDef normal fill:#f5f5f5,stroke:#757575,stroke-width:1px;");

        if (criticalNodes.Count > 0)
            sb.AppendLine($"    class {string.Join(",", criticalNodes.Select(id => $"n{id}"))} critical;");
        if (warningNodes.Count > 0)
            sb.AppendLine($"    class {string.Join(",", warningNodes.Select(id => $"n{id}"))} warning;");

        sb.AppendLine("```");
        return sb.ToString();
    }

    private static void TraverseNodes(
        PlanNode node,
        StringBuilder sb,
        HashSet<int> criticalNodes,
        HashSet<int> warningNodes)
    {
        var nodeId = $"n{node.NodeId}";
        var badge = "";
        if (node.Warnings.Any(w => w.Severity == PlanWarningSeverity.Critical))
        {
            badge = "🚨 ";
            criticalNodes.Add(node.NodeId);
        }
        else if (node.Warnings.Any(w => w.Severity == PlanWarningSeverity.Warning))
        {
            badge = "⚠️ ";
            warningNodes.Add(node.NodeId);
        }

        var opName = Escape(node.PhysicalOp ?? "Operator");
        var details = new StringBuilder();
        details.Append(badge).Append("<b>").Append(opName).Append("</b>");

        if (!string.IsNullOrEmpty(node.LogicalOp) && node.LogicalOp != node.PhysicalOp)
            details.Append("<br/><i>").Append(Escape(node.LogicalOp)).Append("</i>");

        if (node.HasActualStats && node.ActualRows > 0)
        {
            details.Append("<br/>Rows: ").Append(node.ActualRows.ToString("N0", CultureInfo.InvariantCulture));
            if (node.ActualElapsedMs > 0)
                details.Append(" · ").Append(node.ActualElapsedMs.ToString("N0", CultureInfo.InvariantCulture)).Append("ms");
        }
        else if (node.EstimateRows > 0)
        {
            details.Append("<br/>Est: ").Append(((long)node.EstimateRows).ToString("N0", CultureInfo.InvariantCulture)).Append(" rows");
        }

        sb.AppendLine($"    {nodeId}[\"{details}\"]");

        foreach (var child in node.Children)
        {
            var childId = $"n{child.NodeId}";
            var edgeLabel = "";
            if (child.HasActualStats && child.ActualRows > 0)
                edgeLabel = $"|{child.ActualRows.ToString("N0", CultureInfo.InvariantCulture)} rows|";
            else if (child.EstimateRows > 0)
                edgeLabel = $"|{((long)child.EstimateRows).ToString("N0", CultureInfo.InvariantCulture)} rows|";

            sb.AppendLine($"    {childId} -->{edgeLabel} {nodeId}");
            TraverseNodes(child, sb, criticalNodes, warningNodes);
        }
    }

    private static string Escape(string text) =>
        text.Replace("\"", "'").Replace("<", "&lt;").Replace(">", "&gt;");
}
