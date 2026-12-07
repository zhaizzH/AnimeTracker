package top.zhaizz.app.architecture;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.lang.ArchRule;
import org.junit.jupiter.api.Test;
import top.zhaizz.client.archfixture.AllowedCapabilities;
import top.zhaizz.client.archfixture.ForbiddenCapabilities;
import top.zhaizz.common.archfixture.ForbiddenPojo;
import java.util.Map;
import java.util.Set;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.assertj.core.api.Assertions.assertThat;

class ArchitectureBoundaryTest {

    private static final Map<String, Set<String>> ALLOWED = Map.of(
            "common", Set.of(),
            "pojo", Set.of("common"),
            "infrastructure", Set.of("common", "pojo"),
            "auth", Set.of("infrastructure", "common", "pojo"),
            "log", Set.of("auth", "infrastructure", "common", "pojo"),
            "agent", Set.of("log", "auth", "infrastructure", "common", "pojo"),
            "client", Set.of("auth", "log", "infrastructure", "common", "pojo"),
            "admin", Set.of("agent", "auth", "log", "infrastructure", "common", "pojo"),
            "app", Set.of("admin", "client", "agent", "log", "auth", "infrastructure", "common", "pojo"));

    private static final JavaClasses PRODUCTION = new ClassFileImporter()
            .withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS).importPackages("top.zhaizz");

    @Test
    void commonContainsOnlyFoundationDefinitions() {
        assertThat(PRODUCTION.stream().filter(c -> c.getPackageName().startsWith("top.zhaizz.common."))
                .map(c -> c.getName()).toList()).containsExactlyInAnyOrder(
                        "top.zhaizz.common.result.Result", "top.zhaizz.common.result.PageResult",
                        "top.zhaizz.common.exception.BizException", "top.zhaizz.common.constant.ErrorType");
    }

    @Test
    void allModulesRespectDependencyMatrix() {
        ALLOWED.keySet().stream().filter(m -> !m.equals("app"))
                .forEach(m -> dependencyRule(m).check(PRODUCTION));
    }

    @Test
    void internalImplementationsStayInsideTheirModule() {
        ALLOWED.keySet().stream().filter(m -> !m.equals("app"))
                .forEach(m -> internalRule(m).check(PRODUCTION));
    }

    @Test
    void matrixRejectsPreviouslyUncoveredEdges() {
        JavaClasses illegal = new ClassFileImporter().importClasses(ForbiddenCapabilities.class, ForbiddenPojo.class);
        assertThat(dependencyRule("client").evaluate(illegal).hasViolation()).isTrue();
        assertThat(dependencyRule("common").evaluate(illegal).hasViolation()).isTrue();
    }

    @Test
    void internalRulesRejectAdaptersButAcceptPublicCapabilities() {
        JavaClasses illegal = new ClassFileImporter().importClasses(ForbiddenCapabilities.class);
        assertThat(internalRule("log").evaluate(illegal).hasViolation()).isTrue();
        assertThat(internalRule("infrastructure").evaluate(illegal).hasViolation()).isTrue();
        JavaClasses legal = new ClassFileImporter().importClasses(AllowedCapabilities.class);
        assertThat(dependencyRule("client").evaluate(legal).hasViolation()).isFalse();
        assertThat(internalRule("infrastructure").evaluate(legal).hasViolation()).isFalse();
    }

    private static ArchRule dependencyRule(String module) {
        String[] forbidden = ALLOWED.keySet().stream()
                .filter(target -> !target.equals(module) && !ALLOWED.get(module).contains(target))
                .map(target -> "top.zhaizz." + target + "..").toArray(String[]::new);
        return noClasses().that().resideInAPackage("top.zhaizz." + module + "..")
                .should().dependOnClassesThat().resideInAnyPackage(forbidden).allowEmptyShould(true);
    }

    private static ArchRule internalRule(String module) {
        String prefix = "top.zhaizz." + module;
        return noClasses().that().resideOutsideOfPackages(prefix + "..", "top.zhaizz.app..")
                .should().dependOnClassesThat().resideInAnyPackage(
                        prefix + ".mapper..", prefix + ".service.impl..",
                        prefix + ".storage.minio..", prefix + ".email.resend..").allowEmptyShould(true);
    }
}
