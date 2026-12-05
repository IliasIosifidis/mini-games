package io.github.iliasiosifidis.minigames.user;

import jakarta.servlet.http.HttpSession;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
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

    @DeleteMapping("/api/me")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void deleteMe(OAuth2AuthenticationToken auth, HttpSession session){
        userService.delete(userService.current(auth).getId());
        session.invalidate();
    }


    public record MeResponse(UUID id, String displayName){}
}
