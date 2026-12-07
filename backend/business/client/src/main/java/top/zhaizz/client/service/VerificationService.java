package top.zhaizz.client.service;

public interface VerificationService {

    void sendVerificationCode(String email);

    void verifyEmail(String email, String code);

    void sendEmailChangeCode(Long userId, String newEmail);

    void verifyEmailChangeCode(Long userId, String newEmail, String code);

    void sendPasswordResetCode(String email);

    void verifyPasswordResetCode(String email, String code);
}
