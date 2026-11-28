using PlanViewer.Core.Models;
using PlanViewer.Core.Output;

namespace PlanViewer.Core.Tests;

public class MermaidExporterTests
{
    [Fact]
    public void Export_GeneratesFlowchartWithOperatorNodesAndEdges()
    {
        var root = new PlanNode
        {
            NodeId = 0,
            PhysicalOp = "SELECT",
            LogicalOp = "SELECT",
            EstimateRows = 100
        };

        var scan = new PlanNode
        {
            NodeId = 1,
            PhysicalOp = "Clustered Index Scan",
            LogicalOp = "Clustered Index Scan",
            EstimateRows = 100,
            Parent = root
        };
        root.Children.Add(scan);

        var statement = new PlanStatement { RootNode = root };
        var mermaid = MermaidExporter.Export(statement);

        Assert.Contains("```mermaid", mermaid);
        Assert.Contains("flowchart RL", mermaid);
        Assert.Contains("n0[\"<b>SELECT</b>", mermaid);
        Assert.Contains("n1[\"<b>Clustered Index Scan</b>", mermaid);
        Assert.Contains("n1 -->|100 rows| n0", mermaid);
        Assert.Contains("classDef normal", mermaid);
    }

    [Fact]
    public void Export_BadgesCriticalAndWarningNodes()
    {
        var root = new PlanNode
        {
            NodeId = 0,
            PhysicalOp = "Nested Loops",
            LogicalOp = "Inner Join",
            HasActualStats = true,
            ActualRows = 50_000,
            ActualElapsedMs = 1200,
            Warnings =
            {
                new PlanWarning
                {
                    WarningType = "Nested Loops High Executions",
                    Severity = PlanWarningSeverity.Critical,
                    Message = "High executions on inner side"
                }
            }
        };

        var child = new PlanNode
        {
            NodeId = 1,
            PhysicalOp = "Sort",
            LogicalOp = "Sort",
            HasActualStats = true,
            ActualRows = 50_000,
            ActualElapsedMs = 500,
            Parent = root,
            Warnings =
            {
                new PlanWarning
                {
                    WarningType = "Sort Spill",
                    Severity = PlanWarningSeverity.Warning,
                    Message = "Sort spilled to tempdb"
                }
            }
        };
        root.Children.Add(child);

        var mermaid = MermaidExporter.Export(root);

        Assert.Contains("🚨 <b>Nested Loops</b>", mermaid);
        Assert.Contains("⚠️ <b>Sort</b>", mermaid);
        Assert.Contains("class n0 critical;", mermaid);
        Assert.Contains("class n1 warning;", mermaid);
    }

    [Fact]
    public void Export_HandlesEmptyPlanStatementGracefully()
    {
        var statement = new PlanStatement();
        var mermaid = MermaidExporter.Export(statement);

        Assert.Contains("Empty Plan Tree", mermaid);
    }
}
