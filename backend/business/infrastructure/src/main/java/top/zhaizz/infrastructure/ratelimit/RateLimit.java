package top.zhaizz.infrastructure.ratelimit;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RateLimit {

    enum LimitKey {

        EMAIL,

        IP
    }

    @interface Rule {

        LimitKey key();

        int limit();

        int windowSeconds();
    }

    Rule[] value();
}
