using System.Globalization;
using System.Text;
using PlanViewer.Core.Models;

namespace PlanViewer.Core.Output;

/// <summary>
/// Exports execution plan analysis data to RFC 4180 compliant CSV format for spreadsheet inspection.
/// </summary>
public static class CsvExporter
{
    public static string ExportOperators(AnalysisResult result)
    {
        ArgumentNullException.ThrowIfNull(result);

        var sb = new StringBuilder();
        sb.AppendLine("StatementIndex,NodeId,PhysicalOp,LogicalOp,CostPercent,EstimatedCost,EstimatedRows,ActualRows,ActualElapsedMs,ActualCpuMs,Object,Index,Warnings");

        for (int i = 0; i < result.Statements.Count; i++)
        {
            var stmt = result.Statements[i];
            if (stmt.OperatorTree != null)
                TraverseOperator(stmt.OperatorTree, i + 1, sb);
        }

        return sb.ToString();
    }

    public static string ExportMissingIndexes(AnalysisResult result)
    {
        ArgumentNullException.ThrowIfNull(result);

        var sb = new StringBuilder();
        sb.AppendLine("StatementIndex,ImpactPercent,Database,Schema,Table,EqualityColumns,InequalityColumns,IncludeColumns,CreateStatement");

        for (int i = 0; i < result.Statements.Count; i++)
        {
            var stmt = result.Statements[i];
            foreach (var idx in stmt.MissingIndexes)
            {
                sb.Append(i + 1).Append(',');
                sb.Append(idx.Impact.ToString("F1", CultureInfo.InvariantCulture)).Append(',');
                sb.Append(Escape(idx.Database)).Append(',');
                sb.Append(Escape(idx.SchemaName)).Append(',');
                sb.Append(Escape(idx.Table)).Append(',');
                sb.Append(Escape(string.Join(", ", idx.EqualityColumns))).Append(',');
                sb.Append(Escape(string.Join(", ", idx.InequalityColumns))).Append(',');
                sb.Append(Escape(string.Join(", ", idx.IncludeColumns))).Append(',');
                sb.AppendLine(Escape(idx.CreateStatement));
            }
        }

        return sb.ToString();
    }

    public static string ExportWaitStats(AnalysisResult result)
    {
        ArgumentNullException.ThrowIfNull(result);

        var sb = new StringBuilder();
        sb.AppendLine("StatementIndex,WaitType,WaitTimeMs,WaitCount");

        for (int i = 0; i < result.Statements.Count; i++)
        {
            var stmt = result.Statements[i];
            foreach (var wait in stmt.WaitStats)
            {
                sb.Append(i + 1).Append(',');
                sb.Append(Escape(wait.WaitType)).Append(',');
                sb.Append(wait.WaitTimeMs.ToString(CultureInfo.InvariantCulture)).Append(',');
                sb.AppendLine(wait.WaitCount.ToString(CultureInfo.InvariantCulture));
            }
        }

        return sb.ToString();
    }

    private static void TraverseOperator(OperatorResult node, int statementIndex, StringBuilder sb)
    {
        sb.Append(statementIndex).Append(',');
        sb.Append(node.NodeId).Append(',');
        sb.Append(Escape(node.PhysicalOp)).Append(',');
        sb.Append(Escape(node.LogicalOp)).Append(',');
        sb.Append(node.CostPercent).Append(',');
        sb.Append(node.EstimatedCost.ToString("F4", CultureInfo.InvariantCulture)).Append(',');
        sb.Append(node.EstimatedRows.ToString("F0", CultureInfo.InvariantCulture)).Append(',');
        sb.Append(node.ActualRows?.ToString(CultureInfo.InvariantCulture) ?? "").Append(',');
        sb.Append(node.ActualElapsedMs?.ToString(CultureInfo.InvariantCulture) ?? "").Append(',');
        sb.Append(node.ActualCpuMs?.ToString(CultureInfo.InvariantCulture) ?? "").Append(',');
        sb.Append(Escape(node.ObjectName ?? "")).Append(',');
        sb.Append(Escape(node.IndexName ?? "")).Append(',');
        var warnings = string.Join("; ", node.Warnings.Select(w => $"[{w.Severity}] {w.Type}: {w.Message.Replace('\n', ' ')}"));
        sb.AppendLine(Escape(warnings));

        foreach (var child in node.Children)
            TraverseOperator(child, statementIndex, sb);
    }

    private static string Escape(string? value)
    {
        if (string.IsNullOrEmpty(value))
            return "";

        if (value.Contains(',') || value.Contains('"') || value.Contains('\n') || value.Contains('\r'))
            return $"\"{value.Replace("\"", "\"\"")}\"";

        return value;
    }
}
