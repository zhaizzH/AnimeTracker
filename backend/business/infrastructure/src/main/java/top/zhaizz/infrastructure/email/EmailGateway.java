package top.zhaizz.infrastructure.email;

public interface EmailGateway {

    void send(String recipient, String subject, String text);
}
