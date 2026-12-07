# Redirecting Khiops Output to Standard Streams

When Khiops runs in batch mode, its command trace, log messages, and progression messages can be written to standard output or standard error instead of separate files. This is useful when Khiops is launched from a script, a container, or another application that collects process output.

The `-e`, `-p`, `-o`, and `-O` options accept an output path:
- `-e` writes log messages;
- `-p` writes progression messages;
- `-o` writes the commands recorded while the scenario is replayed;
- `-O` does the same as `-o`, but without replaying the commands.

## Send output to standard output

The following command replays `scenario.prm` in batch mode and sends logs, progression messages, and the command trace to standard output:

```bash
khiops -b -i scenario.prm -e /dev/stdout -p /dev/stdout -o /dev/stdout
```

When output is redirected to a standard stream, Khiops prefixes each line with the stream that produced it:

- `Khiops.log` identifies log messages redirected with `-e`;
- `Khiops.progression` identifies progression messages redirected with `-p`;
- `Khiops.command` identifies the command trace redirected with `-o` or `-O`.

For example:

```text
Khiops.command	// 2026-07-03 16:56:26
Khiops.command	// khiops
Khiops.command	// -> Khiops
Khiops.command	ClassManagement.OpenFile       // Open...
Khiops.log	Train supervised model for classification of target variable class
Khiops.progression	2026-07-03 16:56:27	progression_start
Khiops.progression	2026-07-03 16:56:27	Completed task	1	Database basic stats	Initialization
Khiops.progression	2026-07-03 16:56:27	progression_stop
```

On Unix-like systems, use `/dev/stderr` to send all three output streams to standard error:

```bash
khiops -b -i scenario.prm -e /dev/stderr -p /dev/stderr -o /dev/stderr
```

Each option can also be directed independently. For example, this command sends logs to standard error while keeping progression messages and the command trace on standard output:

```bash
khiops -b -i scenario.prm -e /dev/stderr -p /dev/stdout -o /dev/stdout
```

!!! note "Windows"

    Khiops also recognizes `/dev/stdout` and `/dev/stderr` as aliases for the process standard streams, and they follow standard output and standard error redirections.
