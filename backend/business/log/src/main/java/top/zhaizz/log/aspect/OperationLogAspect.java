package top.zhaizz.log.aspect;

import jakarta.servlet.http.HttpServletRequest;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import org.springframework.web.servlet.HandlerMapping;
import top.zhaizz.auth.util.SecurityUtil;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.log.mapper.OperationLogMapper;

import java.time.LocalDateTime;

@Aspect
@Component
public class OperationLogAspect {

    private static final Logger log = LoggerFactory.getLogger(OperationLogAspect.class);

    private final OperationLogMapper operationLogMapper;

    public OperationLogAspect(OperationLogMapper operationLogMapper) {
        this.operationLogMapper = operationLogMapper;
    }

    @Around("@annotation(annotation)")
    public Object around(ProceedingJoinPoint pjp, OperationLog annotation) throws Throwable {
        long start = System.nanoTime();
        try {
            Object result = pjp.proceed();
            record(annotation, null, start);
            return result;
        } catch (Throwable failure) {
            record(annotation, failure, start);
            throw failure;
        }
    }

    private void record(OperationLog annotation, Throwable failure, long start) {
        try {
            top.zhaizz.pojo.entity.OperationLog entity = new top.zhaizz.pojo.entity.OperationLog();
            entity.setAction(annotation.action());
            entity.setModule(annotation.module());
            entity.setStatus(failure == null ? 0 : 1);
            entity.setErrorMsg(failure == null ? null : failure.getClass().getSimpleName());
            entity.setDurationMs((System.nanoTime() - start) / 1_000_000);
            entity.setCreatedAt(LocalDateTime.now());
            entity.setUserId(SecurityUtil.getCurrentUserIdQuietly());
            HttpServletRequest request = currentRequest();
            if (request != null) {
                entity.setMethod(request.getMethod());
                Object pattern = request.getAttribute(HandlerMapping.BEST_MATCHING_PATTERN_ATTRIBUTE);
                entity.setPath(pattern instanceof String route ? route : null);
                entity.setIp(request.getRemoteAddr());
            }
            operationLogMapper.insert(entity);
        } catch (Exception failureToRecord) {
            log.warn("操作日志写入失败，异常类型={}", failureToRecord.getClass().getSimpleName());
        }
    }

    private HttpServletRequest currentRequest() {
        var attrs = RequestContextHolder.getRequestAttributes();
        return attrs instanceof ServletRequestAttributes servlet ? servlet.getRequest() : null;
    }
}
