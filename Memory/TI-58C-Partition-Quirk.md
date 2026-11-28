# TI-58C Memory Partition Quirk

Summary: What happens to the TI-58C's memory when its partition is set like a TI-59's, and why.
Scope: TI-58C
Sources: PPC-NOTES (V5N7)
Status: draft

*Carried over from the first analysis of the ROM (2026, kept in the private TI-59-Material) and not re-checked against the current listings. Where it disagrees with [Memory-Map.md](Memory-Map.md), the other document wins; known conflicts are in [../Open-Questions.md](../Open-Questions.md).*

## The quirk

### Behavior

The TI-58C contains a hidden memory partition mechanism controlled by register 59, which acts as a partition boundary between data memory and program memory rather than storing user data. By modifying register 59, users can gain access to **4 extra data registers or 32 additional program steps** beyond the standard allocation. This enables configurations such as 480 program steps with only 3–4 usable data registers on a basic TI-58C.

However, this extended capacity comes with severe restrictions:

1. **Partition is temporary**: Any repartitioning scheme is lost when power is cycled. On startup, the calculator reverts to the "primary" partition scheme, requiring manual reconfiguration each time the machine is turned on.

2. **Register 59 contains critical startup data**: Register 59 holds the LN(10) constant, which is required during calculator initialization. Modifying register 59 risks corrupting this constant.

3. **FIX command corrupts register 59**: Using the `[FIX]` display-format command will alter parts of data memory 59, potentially destroying the LN(10) value.

4. **Missing constant causes total memory loss**: On power-on, the calculator performs a memory check. If the LN(10) constant is not present at startup, the ROM initializes the entire calculator, **erasing all data and program memory**.

### Why This Happens

The TI-58C and TI-59 use a single unified memory bank with a software-controlled partition. Memory register 59 is repurposed as the partition boundary control rather than as user-accessible storage. While the TI-59 provides a dedicated extended-memory bank to overcome this limitation, the TI-58C has no such backup, forcing users to trade usable data registers for additional program steps at the risk of data loss.

### Practical Consequences

| Factor | Impact |
|---|---|
| Partition lost on power cycle | Programs designed for extended memory must reconfigure the partition on every startup |
| LN(10) constant corruption | Any unintended modification to register 59 can trigger total memory erasure |
| FIX command interference | Display formatting commands silently corrupt the partition boundary |
| No recovery path | Once erased on startup, all program and data memory is lost with no ability to recover |

### Source

[TI-58 Memory Organization - rskey.org](https://www.rskey.org/gene/calcgene/58mems.htm)
