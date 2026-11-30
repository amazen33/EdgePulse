import com.edgepulse.platform.contracts.identity.v1.GetTenantPermissionsRequest;
import com.edgepulse.platform.contracts.identity.v1.TenantPermissionsServiceGrpc;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import com.nimbusds.jose.util.JSONObjectUtils;
import com.sun.net.httpserver.HttpServer;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Metadata;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import io.grpc.stub.MetadataUtils;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.KeyPairGenerator;
import java.security.interfaces.RSAPrivateKey;
import java.security.interfaces.RSAPublicKey;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/** Real REST/gRPC traffic to the unmodified service; isolated rehearsal only. */
public final class IdentityContainerProbe {
    private static final String TENANT = "synthetic-tenant-acme-001";
    private static final String OTHER = "synthetic-tenant-other-001";
    private static final String SUBJECT = "synthetic-subject-admin";
    private static final String ISSUER = "https://issuer.invalid/";
    private static final List<Map<String, Object>> RESULTS = new ArrayList<>();
    private static final List<String> TOKENS = new ArrayList<>();
    private static final StringBuilder LOGS = new StringBuilder();
    private static volatile boolean logOverflow;
    private static final Set<String> CORRELATION_IDS = new HashSet<>();
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(2)).build();
    private static RSAKey key;
    private static ManagedChannel channel;

    private static final class ProbeFailure extends RuntimeException {
        ProbeFailure(String message) { super(message); }
    }

    private static void check(boolean value, String name) {
        if (!value) throw new ProbeFailure(name);
    }

    private static RSAKey newKey() throws Exception {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
        generator.initialize(2048);
        var pair = generator.generateKeyPair();
        return new RSAKey.Builder((RSAPublicKey) pair.getPublic())
                .privateKey((RSAPrivateKey) pair.getPrivate())
                .keyID("synthetic-" + UUID.randomUUID()).build();
    }

    private static String token(RSAKey signer, String issuer, String audience,
            String client, String tenant, boolean expired) throws Exception {
        Instant now = Instant.now();
        var claims = new JWTClaimsSet.Builder().issuer(issuer).audience(audience)
                .subject(SUBJECT).issueTime(Date.from(now.minusSeconds(120)))
                .expirationTime(Date.from(now.plusSeconds(expired ? -120 : 240)))
                .claim("azp", client).claim("auth_time", now.minusSeconds(30).getEpochSecond())
                .claim("amr", List.of("otp"))
                .claim("https://edgepulse.example/tier", "tenant_admin")
                .claim("https://edgepulse.example/tenant_id", tenant).build();
        var jwt = new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.RS256)
                .keyID(signer.getKeyID()).build(), claims);
        jwt.sign(new RSASSASigner(signer));
        String value = jwt.serialize();
        TOKENS.add(value);
        return value;
    }

    private static HttpResponse<String> rest(String tenant, String subject, String bearer) throws Exception {
        var builder = HttpRequest.newBuilder(URI.create("http://127.0.0.1:8081/tenants/"
                + tenant + "/permissions?subjectId=" + subject))
                .timeout(Duration.ofSeconds(5)).header("X-Correlation-ID", "synthetic-untrusted");
        if (bearer != null) builder.header("Authorization", "Bearer " + bearer);
        return HTTP.send(builder.GET().build(), HttpResponse.BodyHandlers.ofString());
    }

    private static void correlation(HttpResponse<String> response) {
        String value = response.headers().firstValue("X-Correlation-ID").orElse("");
        check(!value.equals("synthetic-untrusted"), "untrusted correlation header was accepted");
        UUID.fromString(value);
        check(CORRELATION_IDS.add(value), "correlation id reused across HTTP requests");
    }

    private static TenantPermissionsServiceGrpc.TenantPermissionsServiceBlockingStub stub(String bearer) {
        var value = TenantPermissionsServiceGrpc.newBlockingStub(channel).withDeadlineAfter(5, TimeUnit.SECONDS);
        if (bearer == null) return value;
        var metadata = new Metadata();
        metadata.put(Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER), "Bearer " + bearer);
        return value.withInterceptors(MetadataUtils.newAttachHeadersInterceptor(metadata));
    }

    private static GetTenantPermissionsRequest request(String tenant, String subject) {
        return GetTenantPermissionsRequest.newBuilder().setTenantId(tenant).setSubjectId(subject).build();
    }

    private static void success(String name, String subject, String bearer, List<String> expected) throws Exception {
        var response = rest(TENANT, subject, bearer);
        check(response.statusCode() == 200, name + ": REST status");
        correlation(response);
        var json = JSONObjectUtils.parse(response.body());
        check(TENANT.equals(json.get("tenantId")) && subject.equals(json.get("subjectId")), name + ": REST identity");
        check(expected.equals(json.get("permissions")), name + ": REST permissions");
        var grpc = stub(bearer).getTenantPermissions(request(TENANT, subject));
        check(TENANT.equals(grpc.getTenantId()) && subject.equals(grpc.getSubjectId()), name + ": gRPC identity");
        check(expected.equals(grpc.getPermissionsList()), name + ": gRPC permissions");
        RESULTS.add(Map.of("case", name, "result", "pass", "http", 200, "grpc", "OK"));
    }

    private static void rejected(String name, String tenant, String subject, String bearer,
            int http, Status.Code grpc) throws Exception {
        var response = rest(tenant, subject, bearer);
        check(response.statusCode() == http, name + ": REST status");
        correlation(response);
        Status.Code actual = Status.Code.OK;
        try { stub(bearer).getTenantPermissions(request(tenant, subject)); }
        catch (StatusRuntimeException error) { actual = error.getStatus().getCode(); }
        check(actual == grpc, name + ": gRPC status");
        RESULTS.add(Map.of("case", name, "result", "pass", "http", http, "grpc", grpc.name()));
    }

    public static void main(String[] args) throws Exception {
        HttpServer jwks = null;
        Process app = null;
        Thread reader = null;
        long started = System.nanoTime();
        boolean passed = false;
        String failure = "";
        try {
            key = newKey();
            byte[] publicKeys = new JWKSet(key.toPublicJWK()).toString().getBytes(StandardCharsets.UTF_8);
            jwks = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            jwks.createContext("/jwks", exchange -> {
                exchange.getResponseHeaders().set("Content-Type", "application/json");
                exchange.sendResponseHeaders(200, publicKeys.length);
                try (var out = exchange.getResponseBody()) { out.write(publicKeys); }
            });
            jwks.start();
            String cp = "/work/app:/work/lib/*";
            app = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                    "-Xmx384m", "-Dspring.main.banner-mode=off", "-Dserver.address=127.0.0.1",
                    "-Dserver.port=8081", "-Dedgepulse.identity.grpc.port=9091",
                    "-Dedgepulse.identity.auth.jwks-uri=http://127.0.0.1:" + jwks.getAddress().getPort() + "/jwks",
                    "-cp", cp, "com.edgepulse.platform.identity.IdentityServiceApplication")
                    .redirectErrorStream(true).start();
            Process child = app;
            reader = Thread.ofPlatform().daemon().start(() -> {
                try (var lines = child.inputReader(StandardCharsets.UTF_8)) {
                    String line;
                    while ((line = lines.readLine()) != null) {
                        synchronized (LOGS) {
                            if (LOGS.length()+line.length() > 1_000_000) logOverflow = true;
                            else LOGS.append(line).append('\n');
                        }
                    }
                } catch (Exception ignored) { /* Failure is checked through process and request status. */ }
            });
            boolean ready = false;
            long deadline = System.nanoTime() + Duration.ofSeconds(60).toNanos();
            while (System.nanoTime() < deadline && app.isAlive()) {
                try { ready = rest(TENANT, SUBJECT, null).statusCode() == 401; }
                catch (Exception ignored) { /* Startup bounded by the deadline. */ }
                if (ready) break;
                Thread.sleep(100);
            }
            check(ready, "service readiness within 60 seconds");
            channel = ManagedChannelBuilder.forAddress("127.0.0.1", 9091).usePlaintext().build();
            var good = token(key, ISSUER, "edgepulse-admin-console", "edgepulse-admin-console-client", TENANT, false);
            success("signed_admin", SUBJECT, good, List.of("TENANT_MANAGE", "TENANT_READ"));
            success("signed_admin_queries_viewer", "synthetic-subject-viewer", good, List.of("TENANT_READ"));
            rejected("missing_token", TENANT, SUBJECT, null, 401, Status.Code.UNAUTHENTICATED);
            rejected("malformed_token", TENANT, SUBJECT, "synthetic-invalid-token", 401, Status.Code.UNAUTHENTICATED);
            rejected("untrusted_signature", TENANT, SUBJECT,
                    token(newKey(), ISSUER, "edgepulse-admin-console", "edgepulse-admin-console-client", TENANT, false),
                    401, Status.Code.UNAUTHENTICATED);
            rejected("expired_token", TENANT, SUBJECT,
                    token(key, ISSUER, "edgepulse-admin-console", "edgepulse-admin-console-client", TENANT, true),
                    401, Status.Code.UNAUTHENTICATED);
            rejected("wrong_issuer", TENANT, SUBJECT,
                    token(key, "https://synthetic-wrong.invalid/", "edgepulse-admin-console", "edgepulse-admin-console-client", TENANT, false),
                    401, Status.Code.UNAUTHENTICATED);
            rejected("wrong_audience", TENANT, SUBJECT,
                    token(key, ISSUER, "synthetic-wrong-audience", "edgepulse-admin-console-client", TENANT, false),
                    401, Status.Code.UNAUTHENTICATED);
            rejected("wrong_client", TENANT, SUBJECT,
                    token(key, ISSUER, "edgepulse-admin-console", "synthetic-wrong-client", TENANT, false),
                    401, Status.Code.UNAUTHENTICATED);
            rejected("cross_tenant_request", OTHER, SUBJECT, good, 403, Status.Code.PERMISSION_DENIED);
            rejected("ungranted_tenant_caller", TENANT, SUBJECT,
                    token(key, ISSUER, "edgepulse-admin-console", "edgepulse-admin-console-client", OTHER, false),
                    403, Status.Code.PERMISSION_DENIED);
            rejected("empty_subject", TENANT, "", good, 400, Status.Code.INVALID_ARGUMENT);
            synchronized (LOGS) {
                check(!logOverflow, "application logs exceeded the review bound");
                for (String value : TOKENS) check(LOGS.indexOf(value) < 0, "bearer token leaked to application logs");
                check(LOGS.indexOf(key.getPrivateExponent().toString()) < 0, "private key leaked to application logs");
            }
            passed = true;
        } catch (Exception error) {
            // Never print exception bodies: transports may embed credential-bearing request details.
            failure = error instanceof ProbeFailure ? error.getMessage() : error.getClass().getSimpleName();
        } finally {
            if (channel != null) channel.shutdownNow().awaitTermination(5, TimeUnit.SECONDS);
            if (app != null) {
                app.destroy();
                if (!app.waitFor(5, TimeUnit.SECONDS)) app.destroyForcibly().waitFor(5, TimeUnit.SECONDS);
                if (app.isAlive()) { passed = false; failure = "service cleanup failed"; }
            }
            if (reader != null) reader.join(1000);
            if (jwks != null) jwks.stop(0);
        }
        // Only fixed case names/statuses and non-secret measurements leave this process.
        System.out.println(JSONObjectUtils.toJSONString(Map.of(
                "status", passed ? "passed" : "failed", "cases", RESULTS, "failure", failure,
                "elapsedMillis", TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - started),
                "javaVersion", System.getProperty("java.version"), "scope", "identity-only REST/gRPC rehearsal",
                "excluded", List.of("ThingsBoard", "PostgreSQL", "Kubernetes", "production acceptance"))));
        System.exit(passed ? 0 : 1);
    }
}
