# TLS and Certificate Operations

Repair trust and identity problems without weakening certificate validation.

## Workflow
1. Identify client, server hostname, port, SNI name, certificate chain and expected trust anchor.
2. Inspect validity dates, SAN hostname matching, issuer, intermediates, key usage and signature algorithm.
3. Verify system/client trust store and time synchronization.
4. Check whether the server sends the full required chain and uses the correct certificate for SNI.
5. Renew or install the correct certificate/chain through the approved mechanism.
6. Protect private keys with restrictive permissions and appropriate storage.
7. Test with hostname and chain validation enabled from the actual client.
8. Verify renewal automation, expiry monitoring and reload behavior.

## Rules
- Never disable certificate verification or accept arbitrary certificates as a permanent fix.
- A self-signed certificate is not trusted merely because it is locally generated.
- Do not share private keys or place them in source control.
- Do not replace production certificates without approval and rollback.

## Quality gate
Hostname and chain validate; correct trust anchor used; private key protected; expiry/renewal monitored; real client test passes.
