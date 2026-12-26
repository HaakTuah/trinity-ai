# The threat model for trinity-ai

This extends the [shared threat model](../core/floor/threat-model.md).

- **Who, besides:** The player runs the mod in a local Trinity process. Other mods
  share that process and can affect the state it exposes. Build inputs come from
  upstream repositories or a local cache.
- **What is protected, besides:** A stale hook or wrong board could misreport a
  decision or disrupt a party. An altered download could compromise the build.
  Logs, saves and game files can disclose private or protected material.
- **The ways in, besides:** [Security rule 5](../SECURITY.md) covers game state and
  build inputs. The native test executes compiled code on the host or CI runner.
  Manual timing markers can be wrong and require independent verification.
  Fixed-format output avoids recording names, memory dumps or files.
  The mod has no network protocol, account system or save format.
