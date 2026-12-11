package com.edgepulse.platform.identity.logging;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

import com.edgepulse.platform.contracts.identity.v1.GetTenantPermissionsRequest;
import com.edgepulse.platform.contracts.identity.v1.GetTenantPermissionsResponse;
import com.edgepulse.platform.identity.adapter.in.grpc.TenantPermissionsGrpcService;
import com.edgepulse.platform.identity.adapter.in.rest.RestExceptionAdvice;
import com.edgepulse.platform.identity.domain.TenantId;
import com.edgepulse.platform.identity.domain.TenantIdValidationException;
import com.edgepulse.platform.identity.port.in.AuthenticationFailedException;
import com.edgepulse.platform.identity.port.in.AuthorizationDeniedException;
import com.edgepulse.platform.identity.port.in.InvalidQueryException;
import io.grpc.stub.StreamObserver;
import java.util.List;
import org.junit.jupiter.api.Test;

class TransportRejectionLoggingTest {
    private static final String MARKER = "synthetic-private-marker";

    @Test
    void tenantValidationOmitsRejectedInput() {
        var exception = assertThrows(TenantIdValidationException.class, () -> TenantId.of(MARKER));
        assertFalse(exception.getMessage().contains(MARKER));
    }

    @Test
    void adaptersLogEachOutcomeWithoutExceptionTextOrCause() {
        var cause = new IllegalArgumentException(MARKER);
        var invalid = new InvalidQueryException(MARKER, cause);
        var unauthenticated = new AuthenticationFailedException(MARKER, cause);
        var denied = new AuthorizationDeniedException(MARKER, null);
        var rest = new RestExceptionAdvice();
        try (var log = new WarningCapture(RestExceptionAdvice.class)) {
            assertEquals(400, rest.handleInvalidQuery(invalid).getStatusCode().value());
            assertEquals(401, rest.handleAuthenticationFailed(unauthenticated).getStatusCode().value());
            assertEquals(403, rest.handleAuthorizationDenied(denied).getStatusCode().value());
            assertRedacted(log);
        }
        try (var log = new WarningCapture(TenantPermissionsGrpcService.class)) {
            for (RuntimeException failure : List.of(invalid, unauthenticated, denied)) {
                var grpc = new TenantPermissionsGrpcService(query -> { throw failure; });
                StreamObserver<GetTenantPermissionsResponse> observer = mock();
                grpc.getTenantPermissions(GetTenantPermissionsRequest.getDefaultInstance(), observer);
                verify(observer).onError(any(Throwable.class));
            }
            assertRedacted(log);
        }
    }

    private static void assertRedacted(WarningCapture log) {
        String output = log.text();
        assertEquals(3L, output.lines().count());
        assertFalse(output.contains(MARKER));
        for (String outcome : List.of("invalid_query", "authentication_failed", "authorization_denied")) {
            assertTrue(output.contains(outcome));
        }
    }
}
