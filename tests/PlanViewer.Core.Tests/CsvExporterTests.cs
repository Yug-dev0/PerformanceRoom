using PlanViewer.Core.Models;
using PlanViewer.Core.Output;

namespace PlanViewer.Core.Tests;

public class CsvExporterTests
{
    [Fact]
    public void ExportOperators_GeneratesHeaderAndOperatorRows()
    {
        var result = new AnalysisResult
        {
            Statements =
            {
                new StatementResult
                {
                    StatementType = "SELECT",
                    OperatorTree = new OperatorResult
                    {
                        NodeId = 1,
                        PhysicalOp = "Clustered Index Scan",
                        LogicalOp = "Clustered Index Scan",
                        CostPercent = 100,
                        EstimatedCost = 1.25,
                        EstimatedRows = 500,
                        ActualRows = 450,
                        ActualElapsedMs = 15,
                        ObjectName = "Users",
                        IndexName = "PK_Users_Id",
                        Warnings =
                        {
                            new WarningResult
                            {
                                Severity = "Warning",
                                Type = "Bare Scan",
                                Message = "Scan without predicate"
                            }
                        }
                    }
                }
            }
        };

        var csv = CsvExporter.ExportOperators(result);

        Assert.Contains("StatementIndex,NodeId,PhysicalOp,LogicalOp", csv);
        Assert.Contains("1,1,Clustered Index Scan,Clustered Index Scan,100,1.2500,500,450,15,", csv);
        Assert.Contains("Users,PK_Users_Id,", csv);
        Assert.Contains("[Warning] Bare Scan", csv);
    }

    [Fact]
    public void ExportMissingIndexes_EscapesColumnsWithCommas()
    {
        var result = new AnalysisResult
        {
            Statements =
            {
                new StatementResult
                {
                    StatementType = "SELECT",
                    MissingIndexes =
                    {
                        new MissingIndexResult
                        {
                            Impact = 95.5,
                            Database = "StackOverflow",
                            SchemaName = "dbo",
                            Table = "Posts",
                            EqualityColumns = new List<string> { "[OwnerUserId]", "[PostTypeId]" },
                            InequalityColumns = new List<string> { "[CreationDate]" },
                            IncludeColumns = new List<string> { "[Score]", "[ViewCount]" },
                            CreateStatement = "CREATE NONCLUSTERED INDEX IX_Posts ON dbo.Posts ([OwnerUserId], [PostTypeId])"
                        }
                    }
                }
            }
        };

        var csv = CsvExporter.ExportMissingIndexes(result);

        Assert.Contains("StatementIndex,ImpactPercent,Database,Schema,Table", csv);
        Assert.Contains("1,95.5,StackOverflow,dbo,Posts,\"[OwnerUserId], [PostTypeId]\",[CreationDate],\"[Score], [ViewCount]\",", csv);
        Assert.Contains("CREATE NONCLUSTERED INDEX IX_Posts", csv);
    }

    [Fact]
    public void ExportWaitStats_OutputsWaitRows()
    {
        var result = new AnalysisResult
        {
            Statements =
            {
                new StatementResult
                {
                    StatementType = "SELECT",
                    WaitStats =
                    {
                        new WaitStatResult
                        {
                            WaitType = "PAGEIOLATCH_SH",
                            WaitTimeMs = 5000,
                            WaitCount = 120
                        }
                    }
                }
            }
        };

        var csv = CsvExporter.ExportWaitStats(result);

        Assert.Contains("StatementIndex,WaitType,WaitTimeMs,WaitCount", csv);
        Assert.Contains("1,PAGEIOLATCH_SH,5000,120", csv);
    }
}
