using PlanViewer.Cli.ReplSurface;
using PlanViewer.Core.Output;
using PlanViewer.Core.Services;
using Repl.Testing;

namespace PlanViewer.Core.Tests;

public sealed class PlanReplTests
{
    [Fact]
    public async Task InteractiveSession_OpenNavigatesAndReusesTypedHandlers()
    {
        var catalog = new InMemoryPlanCatalog();
        await using var host = ReplTestHost.Create(() => PlanReplApp.Create(catalog));
        var cancellationToken = TestContext.Current.CancellationToken;
        await using var session = await host.OpenSessionAsync(cancellationToken: cancellationToken);
        var path = Path.GetFullPath(Path.Combine("Plans", "top_above_scan_plan.sqlplan"));

        var command = $"plan open \"{path}\" --no-logo";
        var opened = await session.RunCommandAsync(command, cancellationToken);
        var id = Assert.Single(catalog.GetAllSessions()).SessionId;
        var summary = await session.RunCommandAsync($"plan {id} summary --json --no-logo", cancellationToken);
        var warnings = await session.RunCommandAsync($"plan {id} warnings --json --no-logo", cancellationToken);
        var operators = await session.RunCommandAsync($"plan {id} operators --top 1 --json --no-logo", cancellationToken);
        var indexes = await session.RunCommandAsync($"plan {id} missing-indexes --json --no-logo", cancellationToken);
        var markdown = await session.RunCommandAsync($"plan {id} markdown --no-logo", cancellationToken);
        var mermaid = await session.RunCommandAsync($"plan {id} mermaid --no-logo", cancellationToken);
        var diff = await session.RunCommandAsync($"plan {id} diff {id} --no-logo", cancellationToken);
        var compare = await session.RunCommandAsync($"plan compare {id} {id} --no-logo", cancellationToken);

        Assert.Equal(0, opened.ExitCode);
        Assert.True(summary.ExitCode == 0, $"Summary failed: {summary.OutputText}");
        Assert.True(warnings.ExitCode == 0, $"Warnings failed: {warnings.OutputText}");
        Assert.True(operators.ExitCode == 0, $"Operators failed: {operators.OutputText}");
        Assert.True(indexes.ExitCode == 0, $"Indexes failed: {indexes.OutputText}");
        Assert.True(markdown.ExitCode == 0, $"Markdown failed: {markdown.OutputText}");
        Assert.True(mermaid.ExitCode == 0, $"Mermaid failed: {mermaid.OutputText}");
        Assert.True(diff.ExitCode == 0, $"Diff failed: {diff.OutputText}");
        Assert.True(compare.ExitCode == 0, $"Compare failed: {compare.OutputText}");
        Assert.Contains("# SQL Execution Plan Analysis", markdown.OutputText);
        Assert.Contains("flowchart RL", mermaid.OutputText);
        Assert.Contains("# Plan Diff", diff.OutputText);
        Assert.Contains("# Plan Diff", compare.OutputText);
        Assert.Equal(1, summary.GetResult<PlanSummaryResult>().TotalStatements);
        Assert.NotEmpty(warnings.GetResult<PlanWarningsResult>().Warnings);
        Assert.Single(operators.GetResult<ExpensiveOperatorsResult>().Operators);
        Assert.Single(indexes.GetResult<MissingIndexesResult>().Indexes);
    }

    [Fact]
    public async Task OneShotList_UsesJsonStructuredOutput()
    {
        await using var host = ReplTestHost.Create(PlanReplApp.Create);
        var cancellationToken = TestContext.Current.CancellationToken;
        await using var session = await host.OpenSessionAsync(cancellationToken: cancellationToken);

        var execution = await session.RunCommandAsync("plan list --json --no-logo", cancellationToken);

        Assert.Equal(0, execution.ExitCode);
        Assert.Contains("[]", execution.OutputText);
    }

    [Fact]
    public async Task InteractiveSession_CloseEvictsTheLoadedPlan()
    {
        var catalog = new InMemoryPlanCatalog();
        await using var host = ReplTestHost.Create(() => PlanReplApp.Create(catalog));
        var cancellationToken = TestContext.Current.CancellationToken;
        await using var session = await host.OpenSessionAsync(cancellationToken: cancellationToken);
        var path = Path.GetFullPath(Path.Combine("Plans", "row_goal_plan.sqlplan"));

        var opened = await session.RunCommandAsync(
            $"plan open \"{path}\" --no-logo",
            cancellationToken);
        var id = Assert.Single(catalog.GetAllSessions()).SessionId;
        var closed = await session.RunCommandAsync($"plan {id} close --no-logo", cancellationToken);

        Assert.Equal(0, opened.ExitCode);
        Assert.Equal(0, closed.ExitCode);
        Assert.Empty(catalog.GetAllSessions());
    }
}
