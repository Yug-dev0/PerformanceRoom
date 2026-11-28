using PlanViewer.Core.Output;

namespace PlanViewer.Core.Tests;

public class PlanDiffEngineTests
{
    [Fact]
    public void Evaluate_ThrowsArgumentNullException_WhenArgumentsAreNull()
    {
        Assert.Throws<ArgumentNullException>(() => PlanDiffEngine.Evaluate(null!, new AnalysisResult()));
        Assert.Throws<ArgumentNullException>(() => PlanDiffEngine.Evaluate(new AnalysisResult(), null!));
    }

    [Fact]
    public void Evaluate_DetectsRegression_WhenElapsedTimeBreachesThreshold()
    {
        var baseline = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 1000, CpuTimeMs = 800 }
                }
            }
        };

        var candidate = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 1500, CpuTimeMs = 1200 }
                }
            }
        };

        var report = PlanDiffEngine.Evaluate(baseline, candidate, maxAllowedRegressionPct: 15.0);

        Assert.True(report.HasRegressed);
        Assert.Equal(50.0, report.ElapsedTimeDeltaPct);
        Assert.Equal(50.0, report.CpuTimeDeltaPct);
        Assert.Contains("Elapsed time regressed", report.Verdict);
    }

    [Fact]
    public void Evaluate_DetectsImprovement_WhenElapsedTimeDrops()
    {
        var baseline = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 1000, CpuTimeMs = 800 }
                }
            }
        };

        var candidate = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 500, CpuTimeMs = 400 }
                }
            }
        };

        var report = PlanDiffEngine.Evaluate(baseline, candidate, maxAllowedRegressionPct: 10.0);

        Assert.False(report.HasRegressed);
        Assert.Equal(-50.0, report.ElapsedTimeDeltaPct);
        Assert.Contains("IMPROVED", report.Verdict);
    }

    [Fact]
    public void Evaluate_DetectsAddedAndResolvedWarnings()
    {
        var baseline = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 2", Severity = "Critical", Message = "Sort Spill" }
                    }
                }
            }
        };

        var candidate = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 40", Severity = "Warning", Message = "Cartesian Join" }
                    }
                }
            }
        };

        var report = PlanDiffEngine.Evaluate(baseline, candidate);

        Assert.Single(report.AddedWarnings);
        Assert.Equal("Rule 40", report.AddedWarnings[0].Type);
        Assert.Single(report.ResolvedWarnings);
        Assert.Equal("Rule 2", report.ResolvedWarnings[0].Type);
    }

    [Fact]
    public void ExportMarkdownDiff_ProducesFormattedTableAndCallout()
    {
        var baseline = new AnalysisResult
        {
            Summary = new AnalysisSummary { MaxEstimatedCost = 100, TotalWarnings = 2 },
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 200, CpuTimeMs = 150 },
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 2", Severity = "Critical", Message = "Spill" }
                    }
                }
            }
        };

        var candidate = new AnalysisResult
        {
            Summary = new AnalysisSummary { MaxEstimatedCost = 50, TotalWarnings = 0 },
            Statements = new List<StatementResult>
            {
                new()
                {
                    QueryTime = new QueryTimeResult { ElapsedTimeMs = 80, CpuTimeMs = 60 }
                }
            }
        };

        var md = PlanDiffEngine.ExportMarkdownDiff(baseline, candidate, "Old Plan", "New Plan");

        Assert.Contains("# Plan Diff: Old Plan vs New Plan", md);
        Assert.Contains("> [!NOTE]", md);
        Assert.Contains("IMPROVED", md);
        Assert.Contains("| Metric | Baseline | Candidate | Delta | Status |", md);
        Assert.Contains("| Elapsed Time | 200 ms | 80 ms | -60.0% | 🟢 Improved |", md);
        Assert.Contains("### ✅ Resolved Warnings", md);
        Assert.Contains("Rule 2", md);
    }
}
