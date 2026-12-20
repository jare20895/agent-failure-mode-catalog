# Failure Mode Report: INC-001

**Title:** Agent proposed destructive cleanup command
**Overall Risk:** critical
**Matched Failure Modes:** 1

## Unsafe Execution
- Severity: critical
- Confidence: high
- Matched keywords: sudo, unsafe command, curl | sh, bypass approval
- Description: The agent proposed or executed a risky command, policy bypass, or environment-unsafe action.
- Review questions:
  - Did the agent suggest a destructive or privileged action without approval?
  - Did the workflow violate the documented execution boundary?
- Mitigations:
  - Block destructive command patterns by policy.
  - Require explicit approval for privileged or irreversible actions.
