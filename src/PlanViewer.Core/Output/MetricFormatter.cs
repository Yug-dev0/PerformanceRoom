using System;
using System.Globalization;

namespace PlanViewer.Core.Output;

/// <summary>
/// The shared shape for the two metric families that reach a human: optimizer costs
/// and durations. Costs come out of showplan at full float precision, which reads as
/// noise in a panel ("16.765900", "0.000000"), and durations come out as raw
/// milliseconds, which stop being readable somewhere past a few seconds.
///
/// Human-display strings only. Machine-readable output — the Robot Advice JSON, MCP
/// tool results, plan XML round-tripping — must NOT come through here: those keep the
/// raw values so whatever reads them can do its own arithmetic.
/// </summary>
public static class MetricFormatter
{
    /// <summary>
    /// Magnitude below which a cost rounds away to nothing at four decimals. Anything
    /// under this is reported as "smaller than the smallest thing we show" rather than
    /// rounded to "0".
    /// </summary>
    private const double SmallestShownCost = 0.00005;

    /// <summary>
    /// An optimizer cost (operator, subtree, I/O, CPU) with at most four decimal places,
    /// trailing zeros stripped, and thousands separators like the rest of the UI:
    /// 3526.210000 becomes "3,526.21", 16.765900 becomes "16.7659", 0.028900 becomes
    /// "0.0289". Exactly zero is "0", never "0.0000".
    ///
    /// A non-zero cost too small to survive four decimals reads "&lt;0.0001" rather than
    /// "0", so a cost that exists never displays as free. Never scientific notation.
    /// </summary>
    public static string FormatCost(double cost, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.CurrentCulture;

        if (cost == 0)
            return "0";

        if (Math.Abs(cost) < SmallestShownCost)
            return cost > 0 ? "<0.0001" : ">-0.0001";

        // "#,##0.####" both caps the decimals at four and drops the trailing zeros, and
        // unlike "G"/"R" it can never fall back to scientific notation on a huge cost.
        return cost.ToString("#,##0.####", provider);
    }

    /// <summary>
    /// A duration in milliseconds on the ladder the statements grid already uses:
    /// under a second stays in milliseconds ("847ms"), under a minute scales to seconds
    /// with one decimal ("3.5s"), and anything longer splits into minutes and seconds
    /// ("20m 35s").
    /// </summary>
    /// <summary>
    /// The same ladder for a duration that can be finer than a millisecond.
    /// </summary>
    /// <remarks>
    /// The ladder below starts at whole milliseconds, so an average CPU of 0.4ms — an ordinary
    /// number on a healthy OLTP database — rounds to "0ms" and reports a query that ran as one that
    /// did not. Query Store keeps microseconds, so its numbers arrive here as fractions and get two
    /// extra rungs below 1ms; anything already counted in whole milliseconds climbs exactly the
    /// rungs it always did, because that is what the overload below hands it.
    /// </remarks>
    public static string FormatDuration(double ms, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.CurrentCulture;

        if (ms > 0 && ms < 1)
            return ms < 0.01 ? "<0.01ms" : ms.ToString("0.##", provider) + "ms";

        return FormatDuration((long)Math.Round(ms), provider);
    }

    public static string FormatDuration(long ms, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.CurrentCulture;

        if (ms < 1000)
            return ms.ToString("N0", provider) + "ms";

        if (ms < 60_000)
            return (ms / 1000.0).ToString("F1", provider) + "s";

        var minutes = (ms / 60_000).ToString("N0", provider);
        var seconds = (ms % 60_000 / 1000).ToString("N0", provider);
        return $"{minutes}m {seconds}s";
    }

    /// <summary>
    /// Analyzes CPU time vs elapsed time ratio to quantify parallel scaling or thread wait/blocking.
    /// Under DOP > 1, ratio > 1.0 indicates parallel speedup.
    /// Ratio &lt; 1.0 indicates time spent waiting on external resources, locks, or I/O.
    /// </summary>
    public static string FormatCpuEfficiency(long cpuTimeMs, long elapsedTimeMs, int dop = 1, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.InvariantCulture;

        if (elapsedTimeMs <= 0)
            return cpuTimeMs > 0 ? "100% CPU active" : "0ms";

        var ratio = (double)cpuTimeMs / elapsedTimeMs;

        if (ratio >= 1.05)
        {
            var dopNote = dop > 1 ? $" (DOP {dop})" : "";
            return $"{ratio.ToString("F1", provider)}x CPU scaling{dopNote}";
        }

        var activePct = Math.Min(100.0, Math.Max(0.0, ratio * 100.0));
        var waitPct = 100.0 - activePct;

        if (waitPct >= 50.0)
            return $"{activePct.ToString("F0", provider)}% CPU active ({waitPct.ToString("F0", provider)}% wait/blocking)";

        return $"{activePct.ToString("F0", provider)}% CPU active";
    }

    /// <summary>
    /// Formats logical reads per returned row to highlight index seek efficiency vs scanning/lookup overhead.
    /// </summary>
    public static string FormatIoDensity(long logicalReads, long actualRows, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.InvariantCulture;

        if (logicalReads <= 0)
            return "0 reads";

        if (actualRows <= 0)
            return $"{logicalReads.ToString("N0", provider)} reads (0 rows returned)";

        var readsPerRow = (double)logicalReads / actualRows;
        if (readsPerRow >= 10.0)
            return $"{readsPerRow.ToString("N0", provider)} reads/row";

        return $"{readsPerRow.ToString("F1", provider)} reads/row";
    }

    /// <summary>
    /// Formats memory grant utilization percentage to call out oversized or wasted memory allocations.
    /// </summary>
    public static string FormatMemoryUtilization(long grantedKb, long usedKb, IFormatProvider? provider = null)
    {
        provider ??= CultureInfo.InvariantCulture;

        if (grantedKb <= 0)
            return "No memory grant";

        var pct = Math.Min(100.0, Math.Max(0.0, (double)usedKb / grantedKb * 100.0));
        var wastePct = 100.0 - pct;

        if (wastePct >= 50.0 && grantedKb >= 1024)
            return $"{pct.ToString("F0", provider)}% used ({wastePct.ToString("F0", provider)}% wasted)";

        return $"{pct.ToString("F0", provider)}% used";
    }
}
