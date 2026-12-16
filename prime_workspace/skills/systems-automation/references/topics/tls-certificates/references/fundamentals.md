# TLS and Certificate Fundamentals

## Identity
The client verifies the requested hostname against subject alternative names (SAN), not merely the certificate common name or issuer.

## Chain of trust
A valid chain links the server certificate through required intermediates to a trusted root. Servers should send required intermediates; clients maintain trust anchors.

## Validity and usage
Check not-before/not-after dates, system clock, key usage, extended key usage and signature algorithm.

## SNI and endpoint behavior
Server Name Indication may select different certificates for different hostnames on one IP. Verify the actual endpoint and client path.

## Key protection
Private keys must remain confidential with restrictive permissions and secure backup/rotation. Never share keys or commit them to source control.

## Safe diagnosis
Inspect chain and hostname errors; do not disable validation. Retest using the real client with verification enabled.
