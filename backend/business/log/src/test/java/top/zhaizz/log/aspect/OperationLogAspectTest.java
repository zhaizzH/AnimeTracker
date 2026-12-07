package top.zhaizz.log.aspect;

import org.aspectj.lang.ProceedingJoinPoint;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import org.springframework.web.servlet.HandlerMapping;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.log.mapper.OperationLogMapper;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class OperationLogAspectTest {

    @AfterEach
    void clearRequest() { RequestContextHolder.resetRequestAttributes(); }

    @Test
    void writeFailureKeepsSuccessfulResult() throws Throwable {
        OperationLogMapper mapper = mock(OperationLogMapper.class);
        doThrow(new IllegalStateException("secret-sql")).when(mapper).insert(any(top.zhaizz.pojo.entity.OperationLog.class));
        ProceedingJoinPoint call = mock(ProceedingJoinPoint.class);
        Object result = new Object();
        when(call.proceed()).thenReturn(result);
        assertSame(result, new OperationLogAspect(mapper).around(call, annotation()));
        verify(mapper, times(1)).insert(any(top.zhaizz.pojo.entity.OperationLog.class));
    }

    @Test
    void writeFailureKeepsOriginalException() throws Throwable {
        OperationLogMapper mapper = mock(OperationLogMapper.class);
        doThrow(new IllegalStateException("database-secret")).when(mapper).insert(any(top.zhaizz.pojo.entity.OperationLog.class));
        ProceedingJoinPoint call = mock(ProceedingJoinPoint.class);
        RuntimeException failure = new RuntimeException("token-secret");
        when(call.proceed()).thenThrow(failure);
        assertSame(failure, assertThrows(RuntimeException.class,
                () -> new OperationLogAspect(mapper).around(call, annotation())));
    }

    @Test
    void recordsOnlySafeFailureMetadata() throws Throwable {
        OperationLogMapper mapper = mock(OperationLogMapper.class);
        ProceedingJoinPoint call = mock(ProceedingJoinPoint.class);
        when(call.proceed()).thenThrow(new IllegalArgumentException("password=secret"));
        MockHttpServletRequest request = new MockHttpServletRequest("POST", "/users/private-input");
        request.setAttribute(HandlerMapping.BEST_MATCHING_PATTERN_ATTRIBUTE, "/users/{id}");
        request.addHeader("User-Agent", "private-input");
        RequestContextHolder.setRequestAttributes(new ServletRequestAttributes(request));
        assertThrows(IllegalArgumentException.class,
                () -> new OperationLogAspect(mapper).around(call, annotation()));
        ArgumentCaptor<top.zhaizz.pojo.entity.OperationLog> capture = ArgumentCaptor.forClass(top.zhaizz.pojo.entity.OperationLog.class);
        verify(mapper).insert(capture.capture());
        var entity = capture.getValue();
        assertEquals(1, entity.getStatus());
        assertEquals("IllegalArgumentException", entity.getErrorMsg());
        assertEquals("/users/{id}", entity.getPath());
        assertNull(entity.getUserId());
        assertNull(entity.getParams());
        assertNull(entity.getUsername());
        assertNull(entity.getUserAgent());
        verify(call, never()).getArgs();
    }

    private OperationLog annotation() {
        OperationLog annotation = mock(OperationLog.class);
        when(annotation.action()).thenReturn("IMPORT_RUN");
        when(annotation.module()).thenReturn("IMPORT");
        return annotation;
    }
}
