namespace PlanViewer.Core.Services;

public sealed class IndexInfo
{
    public required string IndexName { get; init; }
    public required string IndexType { get; init; }
    public required bool IsUnique { get; init; }
    public required bool IsPrimaryKey { get; init; }
    public required string KeyColumns { get; init; }
    public required string IncludeColumns { get; init; }
    public required string? FilterDefinition { get; init; }
    public required long RowCount { get; init; }
    public required double SizeMB { get; init; }
    public long UserSeeks { get; init; }
    public long UserScans { get; init; }
    public long UserLookups { get; init; }
    public long UserUpdates { get; init; }
    public int FillFactor { get; init; }
    public bool IsPadded { get; init; }
    public bool AllowRowLocks { get; init; } = true;
    public bool AllowPageLocks { get; init; } = true;
    public bool IsDisabled { get; init; }
    public required string DataCompression { get; init; }
    public string? PartitionScheme { get; init; }
    public string? PartitionColumn { get; init; }
}

public sealed class ColumnInfo
{
    public required int OrdinalPosition { get; init; }
    public required string ColumnName { get; init; }
    public required string DataType { get; init; }
    public required bool IsNullable { get; init; }
    public required bool IsIdentity { get; init; }
    public required bool IsComputed { get; init; }
    public required string? DefaultValue { get; init; }
    public required string? ComputedDefinition { get; init; }
    public required long IdentitySeed { get; init; }
    public required long IdentityIncrement { get; init; }
}
