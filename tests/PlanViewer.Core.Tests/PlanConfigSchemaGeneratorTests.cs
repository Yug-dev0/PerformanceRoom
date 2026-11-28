using System.Text.Json.Nodes;
using PlanViewer.Core.Output;

namespace PlanViewer.Core.Tests;

public class PlanConfigSchemaGeneratorTests
{
    [Fact]
    public void GenerateJsonSchema_ProducesValidJsonSchemaDraft07()
    {
        var schemaJson = PlanConfigSchemaGenerator.GenerateJsonSchema();
        Assert.NotNull(schemaJson);

        var doc = JsonNode.Parse(schemaJson);
        Assert.NotNull(doc);

        Assert.Equal("http://json-schema.org/draft-07/schema#", doc["$schema"]?.ToString());
        Assert.Equal("PerformanceRoom Analyzer Configuration", doc["title"]?.ToString());
        Assert.Equal("object", doc["type"]?.ToString());

        var props = doc["properties"];
        Assert.NotNull(props);

        var rulesProp = props["rules"];
        Assert.NotNull(rulesProp);
        Assert.NotNull(rulesProp["properties"]?["disabled"]);
        Assert.NotNull(rulesProp["properties"]?["severity_overrides"]);

        var suppressionsProp = props["suppressions"];
        Assert.NotNull(suppressionsProp);
        Assert.Equal("array", suppressionsProp["type"]?.ToString());
        Assert.NotNull(suppressionsProp["items"]?["properties"]?["reason"]);
    }
}
