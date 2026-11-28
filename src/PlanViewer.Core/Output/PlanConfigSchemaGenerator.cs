using System.Text.Json;
using System.Text.Json.Nodes;

namespace PlanViewer.Core.Output;

/// <summary>
/// Generates JSON Schema (draft-07) for .planview.json configuration files,
/// providing IntelliSense, autocomplete, and validation in IDEs (VS Code, Visual Studio, Rider).
/// </summary>
public static class PlanConfigSchemaGenerator
{
    public static string GenerateJsonSchema()
    {
        var schema = new JsonObject
        {
            ["$schema"] = "http://json-schema.org/draft-07/schema#",
            ["title"] = "PerformanceRoom Analyzer Configuration",
            ["description"] = "Configuration schema for .planview.json analyzer rules, severity overrides, and suppressions",
            ["type"] = "object",
            ["additionalProperties"] = false
        };

        var properties = new JsonObject();

        // "rules" property
        var rulesObj = new JsonObject
        {
            ["type"] = "object",
            ["description"] = "Rule behavior configuration, including disabled rules and severity overrides",
            ["additionalProperties"] = false
        };

        var rulesProperties = new JsonObject
        {
            ["disabled"] = new JsonObject
            {
                ["type"] = "array",
                ["description"] = "List of rule numbers to disable during analysis (e.g. [2, 19, 45, 47])",
                ["items"] = new JsonObject
                {
                    ["type"] = "integer",
                    ["minimum"] = 1,
                    ["maximum"] = 100
                },
                ["uniqueItems"] = true
            },
            ["severity_overrides"] = new JsonObject
            {
                ["type"] = "object",
                ["description"] = "Map of rule numbers to custom severity level (Critical, Warning, or Info)",
                ["additionalProperties"] = new JsonObject
                {
                    ["type"] = "string",
                    ["enum"] = new JsonArray { "Critical", "Warning", "Info" }
                }
            }
        };

        rulesObj["properties"] = rulesProperties;
        properties["rules"] = rulesObj;

        // "suppressions" property
        var suppressionItem = new JsonObject
        {
            ["type"] = "object",
            ["description"] = "A finding suppression matching query hash and rule/warning type",
            ["additionalProperties"] = false,
            ["properties"] = new JsonObject
            {
                ["query_hash"] = new JsonObject
                {
                    ["type"] = "string",
                    ["description"] = "Query hash (hex string, with or without leading 0x) to target"
                },
                ["rule"] = new JsonObject
                {
                    ["type"] = "integer",
                    ["description"] = "Analyzer rule number to suppress for this query"
                },
                ["type"] = new JsonObject
                {
                    ["type"] = "string",
                    ["description"] = "Matches warning type name exactly (e.g. 'Cartesian Product')"
                },
                ["operator"] = new JsonObject
                {
                    ["type"] = "string",
                    ["description"] = "Optional operator label substring to filter suppression"
                },
                ["reason"] = new JsonObject
                {
                    ["type"] = "string",
                    ["description"] = "Mandatory explanation for why this finding is suppressed"
                }
            },
            ["required"] = new JsonArray { "reason" }
        };

        properties["suppressions"] = new JsonObject
        {
            ["type"] = "array",
            ["description"] = "List of accepted findings to suppress in reports and CI/CD quality gates",
            ["items"] = suppressionItem
        };

        schema["properties"] = properties;

        return schema.ToJsonString(new JsonSerializerOptions { WriteIndented = true });
    }
}
