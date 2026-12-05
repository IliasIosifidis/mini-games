package io.github.iliasiosifidis.minigames.user;

import org.springframework.context.event.EventListener;
import org.springframework.security.authentication.event.AuthenticationSuccessEvent;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.security.oauth2.client.authentication.OAuth2LoginAuthenticationToken;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.stereotype.Component;

@Component
public class LoginListener {

    private final UserService userService;

    public LoginListener(UserService userService) {
        this.userService = userService;
    }

    @EventListener
    public void onLogin(AuthenticationSuccessEvent event) {
        if (event.getAuthentication() instanceof OAuth2LoginAuthenticationToken login
                && login.getPrincipal() instanceof OidcUser oidcUser) {
            userService.loginOrRegister(
                    login.getClientRegistration().getRegistrationId(),
                    oidcUser.getSubject(),
                    oidcUser.getFullName());
        }
    }
}
