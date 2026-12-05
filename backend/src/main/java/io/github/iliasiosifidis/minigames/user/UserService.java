package io.github.iliasiosifidis.minigames.user;

import jakarta.transaction.Transactional;
import org.jspecify.annotations.Nullable;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.core.Authentication;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.session.FindByIndexNameSessionRepository;
import org.springframework.session.Session;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.net.http.HttpClient;
import java.util.UUID;

@Service
public class UserService {

    private final UserRepository users;
    private final JdbcTemplate jdbc;

    public UserService(UserRepository users, JdbcTemplate jdbc) {
        this.users = users;
        this.jdbc = jdbc;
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

    @Transactional
    public boolean isAdmin(@Nullable Authentication authentication){
        if (!(authentication instanceof OAuth2AuthenticationToken token)){
            return false;
        }
        return users.findByProviderAndProviderSubject(token.getAuthorizedClientRegistrationId(), token.getName())
                .map(User::isAdmin)
                .orElse(false);
    }

    @Transactional
    public void delete(UUID userId){
        User user = users.findById(userId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND)); // to not delete miself
        users.delete(user);
        jdbc.update("DELETE FROM spring_session WHERE principal_name = ?", user.getProviderSubject());
    }
}
