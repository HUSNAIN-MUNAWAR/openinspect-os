# Security and Threat Model

## Principal threats

- Tampered or replayed inspection media
- Unauthorized report modification
- Model artifact replacement
- Malicious uploads and parser abuse
- Cross-tenant object access
- Edge-device compromise or credential theft
- Sync replay and sequence manipulation
- Audit-log deletion or alteration

## Implemented controls

- Tenant identifiers on all domain records and tenant-scoped queries
- SHA-256 checksums for uploads, reports and sync envelopes
- Replay-safe sync event IDs and per-device sequence uniqueness
- Password hashing and JWT primitives
- Bearer authentication is required for tenant-scoped operational routes; the JWT subject and organization claims are checked against an active database user
- `X-Organization-Id` is accepted only when it matches the authenticated user's organization; missing or cross-tenant credentials are rejected
- Organization listing is authenticated and returns only the caller's organization; it cannot be used to enumerate tenants
- Additional user registration requires an administrator from the target organization after the initial bootstrap user
- Upload size/type validation and isolated object paths
- Sync requests must bind the payload device ID to the route device and must pass a constant-time verified payload checksum
- Immutable-style audit events for state-changing actions
- Health/readiness endpoints and correlation-friendly structured records
- Environment-based secret configuration
- Production settings fail closed for the known development JWT secret, token lifetimes above 60 minutes, and wildcard CORS origins

## Production hardening still required

Use managed secrets, TLS/mTLS, malware scanning, object-store signed URLs, append-only audit storage, external identity, database row-level security, SBOMs and hardware-backed device identity before critical-infrastructure deployment.
