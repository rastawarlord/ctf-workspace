---
name: attack-defense
description: Live attack-defense CTF playbook. Keep our service up and passing its SLA checker, reproduce incoming attacks on a local copy, write surgical patches, and attack only the competition's designated opponent targets. Use for "attack defense", "patch service", "sniff traffic", "SLA check", or an active AD round.
---

# Attack-defense

Scoring pressure is high. Follow these rules in order.

## Rules (in priority order)

1. **Keep the SLA.** A patch that breaks the service or the scoring checker costs more than an exploit gains. Test every patch against the checker before deploying.
2. **Target only the designated opponents.** Exploits go only to the IP list the competition publishes. Never scan or attack anything else.
3. **No denial of service and no destructive actions** unless the game rules explicitly allow them.
4. **Quiet exploitation.** Pull flags without crashing the target, so the opponent doesn't notice and copy the exploit.
5. **Speed.** A working 80% patch now beats a perfect one later.

## Round loop

1. **Read the traffic.** Use the capture (pcap) or logs. Find repeated payload strings, odd paths, and shell commands in requests. Note the exploit mechanism, not just the bytes.
2. **Reproduce locally.** Run the same payload against a clean local copy of our service. Confirm it works and the local copy is the same version as the deployed one.
3. **Write the micro-patch.** Make the smallest change that blocks the bug: input length checks, bounds checks, removing an unsafe call, escaping. Don't refactor during a round.
4. **Run the checker.** Run the patched service against the local SLA or functionality checks. All must pass.
5. **Deploy and watch.** Confirm the checker is green after deploy. Keep the previous version for rollback.
6. **Exploit if useful.** Turn a validated exploit into a script that reads the flag from the designated targets. Keep it simple and run it once per tick.

## Lab practice

Practise on the local copies on dockerhost (the `ctf-lab` container or a separate lab container). Don't practise on the live competition targets.

## Logging

For each round, log: the attack seen, the mechanism, the patch applied, the checker result, and any flags submitted. Put this in `progress.md` under the weekend log.
