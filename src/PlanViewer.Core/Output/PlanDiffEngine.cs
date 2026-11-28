using System.Globalization;
using System.Text;

namespace PlanViewer.Core.Output;

/// <summary>
/// High-performance execution plan diff and regression analysis engine.
/// Evaluates performance deltas between baseline and candidate execution plans
/// for automated CI/CD gating and PR review annotations.
/// </summary>
public static class PlanDiffEngine
{
    public sealed class RegressionReport
    {
        public bool HasRegressed { get; set; }
        public string Verdict { get; set; } = "";
        public double? ElapsedTimeDeltaPct { get; set; }
        public double? CpuTimeDeltaPct { get; set; }
        public double? CostDeltaPct { get; set; }
        public List<WarningResult> AddedWarnings { get; set; } = new();
        public List<WarningResult> ResolvedWarnings { get; set; } = new();
        public List<string> RegressionReasons { get; set; } = new();
    }

    /// <summary>
    /// Evaluates whether candidate plan regressed compared to baseline plan.
    /// </summary>
    public static RegressionReport Evaluate(
        AnalysisResult baseline,
        AnalysisResult candidate,
        double maxAllowedRegressionPct = 10.0)
    {
        ArgumentNullException.ThrowIfNull(baseline);
        ArgumentNullException.ThrowIfNull(candidate);

        var report = new RegressionReport();

        var baselineWarnings = baseline.GetAllWarnings().ToList();
        var candidateWarnings = candidate.GetAllWarnings().ToList();

        // Calculate added and resolved warnings
        var baselineSig = new HashSet<string>(baselineWarnings.Select(w => $"{w.Type}:{w.Severity}:{w.Message}"));
        var candidateSig = new HashSet<string>(candidateWarnings.Select(w => $"{w.Type}:{w.Severity}:{w.Message}"));

        report.AddedWarnings = candidateWarnings
            .Where(w => !baselineSig.Contains($"{w.Type}:{w.Severity}:{w.Message}"))
            .ToList();

        report.ResolvedWarnings = baselineWarnings
            .Where(w => !candidateSig.Contains($"{w.Type}:{w.Severity}:{w.Message}"))
            .ToList();

        // Check for new critical warnings
        var newCriticalCount = report.AddedWarnings.Count(w => string.Equals(w.Severity, "Critical", StringComparison.OrdinalIgnoreCase));
        if (newCriticalCount > 0)
        {
            report.RegressionReasons.Add(
                FormattableString.Invariant($"{newCriticalCount} new Critical warning(s) introduced: {string.Join(", ", report.AddedWarnings.Where(w => string.Equals(w.Severity, "Critical", StringComparison.OrdinalIgnoreCase)).Select(w => w.Type).Distinct())}"));
        }

        // Check Elapsed Time regression
        var baseElapsed = baseline.Statements.FirstOrDefault()?.QueryTime?.ElapsedTimeMs;
        var candElapsed = candidate.Statements.FirstOrDefault()?.QueryTime?.ElapsedTimeMs;
        if (baseElapsed.HasValue && candElapsed.HasValue && baseElapsed.Value > 0)
        {
            var delta = ((double)(candElapsed.Value - baseElapsed.Value) / baseElapsed.Value) * 100.0;
            report.ElapsedTimeDeltaPct = delta;
            if (delta > maxAllowedRegressionPct)
            {
                report.RegressionReasons.Add(
                    FormattableString.Invariant($"Elapsed time regressed by {delta:F1}% ({baseElapsed.Value:N0}ms -> {candElapsed.Value:N0}ms, threshold: {maxAllowedRegressionPct:F1}%)"));
            }
        }

        // Check CPU Time regression
        var baseCpu = baseline.Statements.FirstOrDefault()?.QueryTime?.CpuTimeMs;
        var candCpu = candidate.Statements.FirstOrDefault()?.QueryTime?.CpuTimeMs;
        if (baseCpu.HasValue && candCpu.HasValue && baseCpu.Value > 0)
        {
            var delta = ((double)(candCpu.Value - baseCpu.Value) / baseCpu.Value) * 100.0;
            report.CpuTimeDeltaPct = delta;
            if (delta > maxAllowedRegressionPct)
            {
                report.RegressionReasons.Add(
                    FormattableString.Invariant($"CPU time regressed by {delta:F1}% ({baseCpu.Value:N0}ms -> {candCpu.Value:N0}ms, threshold: {maxAllowedRegressionPct:F1}%)"));
            }
        }

        // Check Estimated Cost regression
        var baseCost = baseline.Summary.MaxEstimatedCost;
        var candCost = candidate.Summary.MaxEstimatedCost;
        if (baseCost > 0 && candCost > 0)
        {
            var delta = ((candCost - baseCost) / baseCost) * 100.0;
            report.CostDeltaPct = delta;
            if (!baseElapsed.HasValue && delta > maxAllowedRegressionPct)
            {
                report.RegressionReasons.Add(
                    FormattableString.Invariant($"Estimated cost regressed by {delta:F1}% ({baseCost:F2} -> {candCost:F2}, threshold: {maxAllowedRegressionPct:F1}%)"));
            }
        }

        report.HasRegressed = report.RegressionReasons.Count > 0;

        if (report.HasRegressed)
        {
            report.Verdict = $"REGRESSION: {string.Join("; ", report.RegressionReasons)}";
        }
        else if (report.ResolvedWarnings.Count > 0 || (report.ElapsedTimeDeltaPct.HasValue && report.ElapsedTimeDeltaPct.Value < -5.0))
        {
            var parts = new List<string>();
            if (report.ElapsedTimeDeltaPct.HasValue && report.ElapsedTimeDeltaPct.Value < -5.0)
                parts.Add(FormattableString.Invariant($"elapsed time improved by {Math.Abs(report.ElapsedTimeDeltaPct.Value):F1}%"));
            if (report.ResolvedWarnings.Count > 0)
                parts.Add(FormattableString.Invariant($"{report.ResolvedWarnings.Count} warning(s) resolved"));
            report.Verdict = $"IMPROVED: {string.Join(", ", parts)}";
        }
        else
        {
            report.Verdict = "NEUTRAL: No significant performance drift or warnings detected.";
        }

        return report;
    }

    /// <summary>
    /// Exports a GitHub-Flavored Markdown diff comparison report.
    /// </summary>
    public static string ExportMarkdownDiff(
        AnalysisResult baseline,
        AnalysisResult candidate,
        string baselineLabel = "Baseline",
        string candidateLabel = "Candidate",
        double maxAllowedRegressionPct = 10.0)
    {
        var eval = Evaluate(baseline, candidate, maxAllowedRegressionPct);
        var sb = new StringBuilder();

        sb.AppendLine(CultureInfo.InvariantCulture, $"# Plan Diff: {baselineLabel} vs {candidateLabel}");
        sb.AppendLine();

        if (eval.HasRegressed)
        {
            sb.AppendLine("> [!WARNING]");
            sb.AppendLine(CultureInfo.InvariantCulture, $"> **{eval.Verdict}**");
        }
        else
        {
            sb.AppendLine("> [!NOTE]");
            sb.AppendLine(CultureInfo.InvariantCulture, $"> **{eval.Verdict}**");
        }
        sb.AppendLine();

        sb.AppendLine("## Metric Comparison");
        sb.AppendLine();
        sb.AppendLine("| Metric | Baseline | Candidate | Delta | Status |");
        sb.AppendLine("| :--- | :--- | :--- | :--- | :--- |");

        // Elapsed Time
        var baseElapsed = baseline.Statements.FirstOrDefault()?.QueryTime?.ElapsedTimeMs;
        var candElapsed = candidate.Statements.FirstOrDefault()?.QueryTime?.ElapsedTimeMs;
        AppendMetricRow(sb, "Elapsed Time",
            baseElapsed.HasValue ? $"{baseElapsed.Value:N0} ms" : "N/A",
            candElapsed.HasValue ? $"{candElapsed.Value:N0} ms" : "N/A",
            eval.ElapsedTimeDeltaPct);

        // CPU Time
        var baseCpu = baseline.Statements.FirstOrDefault()?.QueryTime?.CpuTimeMs;
        var candCpu = candidate.Statements.FirstOrDefault()?.QueryTime?.CpuTimeMs;
        AppendMetricRow(sb, "CPU Time",
            baseCpu.HasValue ? $"{baseCpu.Value:N0} ms" : "N/A",
            candCpu.HasValue ? $"{candCpu.Value:N0} ms" : "N/A",
            eval.CpuTimeDeltaPct);

        // Estimated Cost
        AppendMetricRow(sb, "Estimated Cost",
            $"{baseline.Summary.MaxEstimatedCost:F2}",
            $"{candidate.Summary.MaxEstimatedCost:F2}",
            eval.CostDeltaPct);

        // Warnings count
        var baseWarnCount = baseline.Summary.TotalWarnings;
        var candWarnCount = candidate.Summary.TotalWarnings;
        var warnDeltaPct = baseWarnCount > 0
            ? (double)(candWarnCount - baseWarnCount) / baseWarnCount * 100.0
            : (candWarnCount > 0 ? 100.0 : 0.0);
        AppendMetricRow(sb, "Total Warnings",
            baseWarnCount.ToString(CultureInfo.InvariantCulture),
            candWarnCount.ToString(CultureInfo.InvariantCulture),
            warnDeltaPct);

        sb.AppendLine();

        if (eval.AddedWarnings.Count > 0)
        {
            sb.AppendLine("### ⚠️ Added Warnings");
            sb.AppendLine();
            foreach (var w in eval.AddedWarnings)
            {
                sb.AppendLine(CultureInfo.InvariantCulture, $"- **[{w.Severity}] {w.Type}**: {w.Message}");
            }
            sb.AppendLine();
        }

        if (eval.ResolvedWarnings.Count > 0)
        {
            sb.AppendLine("### ✅ Resolved Warnings");
            sb.AppendLine();
            foreach (var w in eval.ResolvedWarnings)
            {
                sb.AppendLine(CultureInfo.InvariantCulture, $"- **[{w.Severity}] {w.Type}**: {w.Message}");
            }
            sb.AppendLine();
        }

        return sb.ToString().TrimEnd();
    }

    private static void AppendMetricRow(StringBuilder sb, string metric, string baseVal, string candVal, double? deltaPct)
    {
        string deltaStr;
        string status;

        if (!deltaPct.HasValue)
        {
            deltaStr = "-";
            status = "⚪ Neutral";
        }
        else if (Math.Abs(deltaPct.Value) < 0.1)
        {
            deltaStr = "0.0%";
            status = "⚪ Unchanged";
        }
        else if (deltaPct.Value < 0)
        {
            deltaStr = FormattableString.Invariant($"{deltaPct.Value:F1}%");
            status = "🟢 Improved";
        }
        else
        {
            deltaStr = FormattableString.Invariant($"+{deltaPct.Value:F1}%");
            status = "🔴 Regressed";
        }

        sb.AppendLine(CultureInfo.InvariantCulture, $"| {metric} | {baseVal} | {candVal} | {deltaStr} | {status} |");
    }
}
