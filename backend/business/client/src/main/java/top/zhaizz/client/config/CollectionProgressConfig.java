package top.zhaizz.client.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;
import java.time.ZoneId;

@Configuration
public class CollectionProgressConfig {

    @Bean
    public Clock collectionProgressClock() {
        return Clock.system(ZoneId.of("Asia/Shanghai"));
    }
}
