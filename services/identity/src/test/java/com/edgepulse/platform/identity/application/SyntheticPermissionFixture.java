package com.edgepulse.platform.identity.application;

import com.edgepulse.platform.identity.adapter.out.persistence.InMemoryRoleAssignmentRepository;
import com.edgepulse.platform.identity.port.out.RoleAssignmentRepository;
import com.edgepulse.platform.identity.port.out.TokenSignatureVerifier;
import com.edgepulse.platform.identity.rbac.Role;
import com.edgepulse.platform.identity.rbac.policy.AccessTokenClaims;
import com.edgepulse.platform.identity.rbac.policy.AccessTokenValidator;
import com.edgepulse.platform.identity.rbac.policy.AuthStrength;
import com.edgepulse.platform.identity.rbac.policy.ClientAudience;
import com.edgepulse.platform.identity.rbac.policy.IdentityPolicyV1;
import com.edgepulse.platform.identity.rbac.policy.PolicyDecisionPoint;
import com.edgepulse.platform.identity.rbac.policy.SubjectTier;
import com.edgepulse.platform.identity.rbac.policy.TokenRejectedException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/** Fixed clock, in-memory assignments and synthetic claims for identity tests only. */
public final class SyntheticPermissionFixture {
    private SyntheticPermissionFixture() {}

    static final String SYNTHETIC_TENANT = "synthetic-tenant-acme-001";
    static final String OTHER_TENANT = "synthetic-tenant-other-002";

    static final Instant NOW = Instant.parse("2026-09-26T12:00:00Z");
    static final Clock CLOCK = Clock.fixed(NOW, ZoneOffset.UTC);

    static final String ISSUER = "https://idp.synthetic.example/realms/edgepulse";
    static final String WRONG_ISSUER = "https://not-the-real-idp.synthetic.example/realms/edgepulse";
    static final String ADMIN_AUDIENCE = "edgepulse-admin-console";
    static final String OPERATOR_AUDIENCE = "edgepulse-operator-console";
    static final String UNRELATED_AUDIENCE = "some-other-service";
    static final String ADMIN_CLIENT = "edgepulse-admin-console-client";
    static final String OPERATOR_CLIENT = "edgepulse-operator-console-client";
    static final Map<String, AuthStrength> AMR = Map.of("pwd", AuthStrength.SINGLE_FACTOR, "otp", AuthStrength.OTP);

    static final AccessTokenValidator ADMIN_VALIDATOR = new AccessTokenValidator(
            ISSUER, ADMIN_AUDIENCE, Set.of(OPERATOR_AUDIENCE), Set.of(ADMIN_CLIENT), ClientAudience.ADMIN_CONSOLE,
            EnumSet.of(SubjectTier.PRODUCT_ADMIN, SubjectTier.TENANT_ADMIN),
            Duration.ofMinutes(10), Duration.ofSeconds(30), AMR);
    static final AccessTokenValidator OPERATOR_VALIDATOR = new AccessTokenValidator(
            ISSUER, OPERATOR_AUDIENCE, Set.of(ADMIN_AUDIENCE), Set.of(OPERATOR_CLIENT), ClientAudience.OPERATOR_CONSOLE,
            EnumSet.of(SubjectTier.PRODUCT_OPERATOR, SubjectTier.TENANT_OPERATOR),
            Duration.ofMinutes(10), Duration.ofSeconds(30), AMR);

    /** Stands in for {@code adapter.out.jwt.NimbusTokenSignatureVerifier}: no signing, no network. */
    private static final class FakeTokenSignatureVerifier implements TokenSignatureVerifier {
        private final Map<String, AccessTokenClaims> byToken;

        FakeTokenSignatureVerifier(Map<String, AccessTokenClaims> byToken) {
            this.byToken = byToken;
        }

        @Override
        public AccessTokenClaims verify(String rawToken) {
            AccessTokenClaims claims = byToken.get(rawToken);
            if (claims == null) {
                // Any token this fake was not explicitly told about is exactly what a real
                // verifier would call an unrecognized/forged signature.
                throw new TokenRejectedException(TokenRejectedException.Reason.INVALID_SIGNATURE);
            }
            return claims;
        }
    }

    static AccessTokenClaims claims(SubjectTier tier, String subjectId, String tenantId,
            Set<String> audiences, String issuer, Instant expiresAt) {
        String azp = tier.expectedAudience() == ClientAudience.ADMIN_CONSOLE ? ADMIN_CLIENT : OPERATOR_CLIENT;
        Instant issuedAt = expiresAt.isBefore(NOW) ? expiresAt.minusSeconds(60) : NOW.minusSeconds(60);
        return new AccessTokenClaims(issuer, audiences, azp, subjectId, issuedAt, null, expiresAt,
                issuedAt, Set.of("pwd"), tier, tier.isTenantTier() ? tenantId : null);
    }

    static GetTenantPermissionsService service(
            RoleAssignmentRepository roleAssignments, Map<String, AccessTokenClaims> tokens) {
        return new GetTenantPermissionsService(roleAssignments, new FakeTokenSignatureVerifier(tokens),
                ADMIN_VALIDATOR, OPERATOR_VALIDATOR, new PolicyDecisionPoint(IdentityPolicyV1.policySet()), CLOCK);
    }

    static GetTenantPermissionsService serviceWithSyntheticSeed(Map<String, AccessTokenClaims> tokens) {
        return service(InMemoryRoleAssignmentRepository.withSyntheticSeed(), tokens);
    }

    /** A valid admin-console token for {@code synthetic-subject-admin}, TENANT_ADMIN in {@link #SYNTHETIC_TENANT}. */
    public static final String ADMIN_TOKEN = "token-admin";
    /** A valid operator-console token for {@code synthetic-subject-viewer}, TENANT_VIEWER in {@link #SYNTHETIC_TENANT}. */
    static final String VIEWER_OPERATOR_TOKEN = "token-viewer-operator";

    static Map<String, AccessTokenClaims> defaultTokens() {
        Map<String, AccessTokenClaims> tokens = new HashMap<>();
        tokens.put(ADMIN_TOKEN, claims(SubjectTier.TENANT_ADMIN, "synthetic-subject-admin", SYNTHETIC_TENANT,
                Set.of(ADMIN_AUDIENCE), ISSUER, NOW.plusSeconds(240)));
        tokens.put(VIEWER_OPERATOR_TOKEN, claims(SubjectTier.TENANT_OPERATOR, "synthetic-subject-viewer", SYNTHETIC_TENANT,
                Set.of(OPERATOR_AUDIENCE), ISSUER, NOW.plusSeconds(240)));
        return tokens;
    }


    /** Same subject in two tenants with distinct local grants. */
    public static GetTenantPermissionsService forTransportCases(String tenant) {
        var assignments = InMemoryRoleAssignmentRepository.withSyntheticSeed()
                .assign(OTHER_TENANT, "synthetic-subject-admin", Role.TENANT_ADMIN);
        var caller = claims(SubjectTier.TENANT_ADMIN, "synthetic-subject-admin", tenant,
                Set.of(ADMIN_AUDIENCE), ISSUER, NOW.plusSeconds(240));
        return service(assignments, Map.of(ADMIN_TOKEN, caller));
    }
}
