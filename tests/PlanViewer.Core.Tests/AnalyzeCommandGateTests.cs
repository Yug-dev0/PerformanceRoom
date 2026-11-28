using System.CommandLine;
using PlanViewer.Cli;
using PlanViewer.Cli.Commands;
using PlanViewer.Core.Output;
using PlanViewer.Core.Services;

namespace PlanViewer.Core.Tests;

public class AnalyzeCommandGateTests
{
    [Fact]
    public void FailOnOption_RejectsInvalidSeverity()
    {
        var root = CliRoot.Create(new InMemoryCredentialService());
        var parse = root.Parse(new[] { "analyze", "test.sqlplan", "--fail-on", "invalid-severity" });

        Assert.NotEmpty(parse.Errors);
        Assert.Contains("invalid-severity", parse.Errors[0].Message);
        Assert.Contains("Must be one of: critical, warning, info", parse.Errors[0].Message);
    }

    [Fact]
    public void FailOnOption_AcceptsValidSeveritiesInAnyCase()
    {
        var root = CliRoot.Create(new InMemoryCredentialService());
        foreach (var sev in new[] { "critical", "warning", "info", "CRITICAL", "Warning", "INFO" })
        {
            var parse = root.Parse(new[] { "analyze", "test.sqlplan", "--fail-on", sev });
            var failOnError = parse.Errors.FirstOrDefault(e => e.Message.Contains("--fail-on"));
            Assert.Null(failOnError);
        }
    }

    [Fact]
    public void HasFindingsAtOrAboveSeverity_DetectsCriticalCorrectly()
    {
        var result = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 2", Severity = "Critical", Message = "Spill" }
                    }
                }
            }
        };

        Assert.True(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "critical"));
        Assert.True(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "warning"));
        Assert.True(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "info"));
    }

    [Fact]
    public void HasFindingsAtOrAboveSeverity_IgnoresSuppressedWarnings()
    {
        var result = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 2", Severity = "Critical", Message = "Spill", IsSuppressed = true }
                    }
                }
            }
        };

        Assert.False(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "critical"));
        Assert.False(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "warning"));
    }

    [Fact]
    public void HasFindingsAtOrAboveSeverity_WarningDoesNotTriggerCriticalGate()
    {
        var result = new AnalysisResult
        {
            Statements = new List<StatementResult>
            {
                new()
                {
                    Warnings = new List<WarningResult>
                    {
                        new() { Type = "Rule 40", Severity = "Warning", Message = "Cartesian product" }
                    }
                }
            }
        };

        Assert.False(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "critical"));
        Assert.True(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "warning"));
        Assert.True(AnalyzeCommand.HasFindingsAtOrAboveSeverity(result, "info"));
    }

    [Fact]
    public async Task AnalyzeWithFailOn_ExitsWithCode2_WhenFindingMeetsThreshold()
    {
        var plan = Path.Combine(AppContext.BaseDirectory, "Plans", "row_goal_plan.sqlplan");
        var directory = Directory.CreateTempSubdirectory("planview-gate-");
        try
        {
            var run = await CliProcess.RunAsync(
                directory.FullName, TestContext.Current.CancellationToken, "analyze", plan, "--fail-on", "warning");

            Assert.Equal(2, run.ExitCode);
            Assert.Contains("Analysis failed quality gate", run.StandardError);
        }
        finally
        {
            directory.Delete(recursive: true);
        }
    }
}
