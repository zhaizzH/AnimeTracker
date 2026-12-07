package top.zhaizz.pojo.vo.collection;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

class BuilderDefaultsTest {

    @Test
    void fillsUnsetListDefaultsWithFreshEmptyLists() {
        CollectionProgressExecutionVO first = CollectionProgressExecutionVO.builder().build();
        CollectionProgressExecutionVO second = CollectionProgressExecutionVO.builder().build();

        assertEquals(List.of(), first.getSucceeded());
        assertEquals(List.of(), first.getSkipped());
        assertEquals(List.of(), first.getFailed());
        assertNotSame(first.getSucceeded(), second.getSucceeded());
        assertNotSame(first.getSkipped(), second.getSkipped());
        assertNotSame(first.getFailed(), second.getFailed());
    }

    @Test
    void keepsExplicitNullDistinctFromOmitted() {
        CollectionProgressExecutionVO omitted = CollectionProgressExecutionVO.builder().build();
        CollectionProgressExecutionVO explicit = CollectionProgressExecutionVO.builder()
                .succeeded(null)
                .skipped(null)
                .failed(null)
                .build();

        assertTrue(omitted.getSucceeded().isEmpty());
        assertNull(explicit.getSucceeded());
        assertNull(explicit.getSkipped());
        assertNull(explicit.getFailed());
    }

    @Test
    void preservesExplicitListReference() {
        List<CollectionProgressItemVO> succeeded = new ArrayList<>();
        CollectionProgressExecutionVO result = CollectionProgressExecutionVO.builder()
                .succeeded(succeeded)
                .build();

        assertSame(succeeded, result.getSucceeded());
    }

    @Test
    void initializesNoArgConstructionLists() {
        CollectionProgressExecutionVO vo = new CollectionProgressExecutionVO();

        assertEquals(List.of(), vo.getSucceeded());
        assertEquals(List.of(), vo.getSkipped());
        assertEquals(List.of(), vo.getFailed());
    }

    @Test
    void leavesScalarFieldsAtJavaDefaults() {
        CollectionProgressExecutionVO vo = CollectionProgressExecutionVO.builder().build();

        assertNull(vo.getState());
        assertNull(vo.getPreview());
        assertFalse(vo.isReplayed());
    }
}
