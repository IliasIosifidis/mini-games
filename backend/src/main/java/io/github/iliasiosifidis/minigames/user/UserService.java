package io.github.iliasiosifidis.minigames.user;

import jakarta.transaction.Transactional;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
public class UserService {

    private final UserRepository users;

    public UserService(UserRepository users) {
        this.users = users;
    }

    @Transactional
    public User loginOrRegister(String provider, String subject, String displayName) {
        return users.findByProviderAndProviderSubject(provider, subject)
                .map(existing -> {
                    existing.recordLogin(displayName);   // dirty checking issues the UPDATE
                    return existing;
                })
                .orElseGet(() -> users.save(new User(provider, subject, displayName)));
    }

    @Transactional
    public User current(OAuth2AuthenticationToken auth) {
        return users.findByProviderAndProviderSubject(auth.getAuthorizedClientRegistrationId(), auth.getName())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED));
    }
}
