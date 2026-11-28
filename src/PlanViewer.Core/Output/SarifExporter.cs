using System.Text.Json;
using System.Text.Json.Nodes;
using PlanViewer.Core.Models;

namespace PlanViewer.Core.Output;

/// <summary>
/// Exports execution plan analysis warnings into OASIS standard SARIF v2.1.0 format
/// for automated GitHub Code Scanning and CI/CD pull request annotations.
/// </summary>
public static class SarifExporter
{
    public static string Export(AnalysisResult result, string? filePath = null)
    {
        ArgumentNullException.ThrowIfNull(result);

        var doc = new JsonObject
        {
            ["$schema"] = "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
            ["version"] = "2.1.0"
        };

        var driver = new JsonObject
        {
            ["name"] = "PerformanceRoom",
            ["version"] = "1.0.0",
            ["informationUri"] = "https://github.com/Yug-dev0/PerformanceRoom"
        };

        var rulesArray = new JsonArray();
        var rulesSeen = new HashSet<string>();
        var resultsArray = new JsonArray();

        var pathUri = string.IsNullOrWhiteSpace(filePath)
            ? (!string.IsNullOrWhiteSpace(result.PlanSource) ? result.PlanSource : "query.sqlplan")
            : filePath;

        foreach (var stmt in result.Statements)
        {
            foreach (var warning in stmt.Warnings)
            {
                var ruleId = $"PR_{warning.Type.Replace(" ", "").Replace("-", "")}";
                if (rulesSeen.Add(ruleId))
                {
                    rulesArray.Add(new JsonObject
                    {
                        ["id"] = ruleId,
                        ["name"] = warning.Type,
                        ["shortDescription"] = new JsonObject { ["text"] = warning.Type },
                        ["helpUri"] = "https://github.com/Yug-dev0/PerformanceRoom#the-40-optimization-rules"
                    });
                }

                var sarifLevel = warning.Severity switch
                {
                    "Critical" => "error",
                    "Warning" => "warning",
                    _ => "note"
                };

                var resultItem = new JsonObject
                {
                    ["ruleId"] = ruleId,
                    ["level"] = sarifLevel,
                    ["message"] = new JsonObject { ["text"] = warning.Message },
                    ["locations"] = new JsonArray
                    {
                        new JsonObject
                        {
                            ["physicalLocation"] = new JsonObject
                            {
                                ["artifactLocation"] = new JsonObject
                                {
                                    ["uri"] = pathUri
                                }
                            }
                        }
                    }
                };

                if (!string.IsNullOrEmpty(warning.ActionableFix))
                {
                    resultItem["fixes"] = new JsonArray
                    {
                        new JsonObject
                        {
                            ["description"] = new JsonObject { ["text"] = warning.ActionableFix }
                        }
                    };
                }

                resultsArray.Add(resultItem);
            }
        }

        driver["rules"] = rulesArray;

        var run = new JsonObject
        {
            ["tool"] = new JsonObject { ["driver"] = driver },
            ["results"] = resultsArray
        };

        doc["runs"] = new JsonArray { run };

        return doc.ToJsonString(new JsonSerializerOptions { WriteIndented = true });
    }
}
