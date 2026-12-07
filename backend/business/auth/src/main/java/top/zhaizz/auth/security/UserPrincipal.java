package top.zhaizz.auth.security;

import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;

import java.util.Collection;
import java.util.List;

public class UserPrincipal implements Authentication {

    private Long userId;

    private String role;

    private boolean authenticated = false;

    public UserPrincipal(Long userId, String role) {
        this.userId = userId;
        this.role = role;
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(() -> "ROLE_" + role);
    }

    @Override
    public Object getCredentials() {
        return null;
    }

    @Override
    public Object getDetails() {
        return null;
    }

    @Override
    public Object getPrincipal() {
        return userId;
    }

    @Override
    public boolean isAuthenticated() {
        return authenticated;
    }

    @Override
    public void setAuthenticated(boolean isAuthenticated) throws IllegalArgumentException {
        this.authenticated = isAuthenticated;
    }

    @Override
    public String getName() {
        return String.valueOf(userId);
    }

    public Long getUserId() {
        return this.userId;
    }

    public String getRole() {
        return this.role;
    }

    public UserPrincipal(final Long userId, final String role, final boolean authenticated) {
        this.userId = userId;
        this.role = role;
        this.authenticated = authenticated;
    }
}
