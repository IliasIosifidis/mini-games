package io.github.iliasiosifidis.minigames.user;

import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.UUID;

@RestController
public class MeController {

    private final UserService userService;

    public MeController(UserService userService) {
        this.userService = userService;
    }

    @GetMapping("/api/me")
    public MeResponse me(OAuth2AuthenticationToken auth) {
        User user = userService.current(auth);
        return new MeResponse(user.getId(), user.getDisplayName());
    }

    public record MeResponse(UUID id, String displayName){}
}
