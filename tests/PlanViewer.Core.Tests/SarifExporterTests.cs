using System.Text.Json;
using System.Text.Json.Nodes;
using PlanViewer.Core.Models;
using PlanViewer.Core.Output;

namespace PlanViewer.Core.Tests;

public class SarifExporterTests
{
    [Fact]
    public void Export_ThrowsArgumentNullException_WhenResultIsNull()
    {
        Assert.Throws<ArgumentNullException>(() => SarifExporter.Export(null!));
    }

    [Fact]
    public void Export_ProducesValidSarifSchema()
    {
        var result = new AnalysisResult
        {
            PlanSource = "test_query.sqlplan",
            Statements = new List<StatementResult>
            {
                new()
                {
                    StatementType = "SELECT",
                    Warnings = new List<WarningResult>
                    {
                        new()
                        {
                            Type = "Rule 40: Cartesian Product",
                            Severity = "Warning",
                            Message = "Cartesian product detected in plan",
                            ActionableFix = "Add join predicates",
                            NodeId = 3
                        },
                        new()
                        {
                            Type = "Rule 2: Spills",
                            Severity = "Critical",
                            Message = "Sort spilled to TempDB",
                            ActionableFix = "Increase memory grant"
                        }
                    }
                }
            }
        };

        var sarifJson = SarifExporter.Export(result, "custom_path.sqlplan");
        Assert.NotNull(sarifJson);

        var doc = JsonNode.Parse(sarifJson);
        Assert.NotNull(doc);
        Assert.Equal("2.1.0", doc["version"]?.ToString());
        Assert.Equal("https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json", doc["$schema"]?.ToString());

        var runs = doc["runs"]?.AsArray();
        Assert.NotNull(runs);
        Assert.Single(runs);

        var run = runs[0];
        Assert.NotNull(run);
        var driver = run["tool"]?["driver"];
        Assert.NotNull(driver);
        Assert.Equal("PerformanceRoom", driver["name"]?.ToString());

        var rules = driver["rules"]?.AsArray();
        Assert.NotNull(rules);
        Assert.Equal(2, rules.Count);

        var results = run["results"]?.AsArray();
        Assert.NotNull(results);
        Assert.Equal(2, results.Count);

        // Check first result (Warning -> warning level)
        var res1 = results[0];
        Assert.NotNull(res1);
        Assert.Equal("warning", res1["level"]?.ToString());
        Assert.Equal("Cartesian product detected in plan", res1["message"]?["text"]?.ToString());
        Assert.Equal("custom_path.sqlplan", res1["locations"]?[0]?["physicalLocation"]?["artifactLocation"]?["uri"]?.ToString());

        // Check second result (Critical -> error level)
        var res2 = results[1];
        Assert.NotNull(res2);
        Assert.Equal("error", res2["level"]?.ToString());
        Assert.Equal("Sort spilled to TempDB", res2["message"]?["text"]?.ToString());
    }
}
