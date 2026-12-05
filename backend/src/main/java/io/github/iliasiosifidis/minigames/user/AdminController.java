package io.github.iliasiosifidis.minigames.user;

import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.time.Instant;
import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/admin/users")
public class AdminController {

    private final UserRepository users;
    private final UserService userService;

    public AdminController(UserRepository users, UserService userService) {
        this.users = users;
        this.userService = userService;
    }

    @GetMapping
    public List<AdminUserView> list(){
        return users.findAll(Sort.by("createdAt")).stream()
                .map(AdminUserView::from)
                .toList();
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable UUID id, OAuth2AuthenticationToken auth){
        if (userService.current(auth).getId().equals(id)){
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "use DELETE /api/me to delete your own account");
        }
        userService.delete(id);
    }

    public record AdminUserView(UUID id, String displayName, Role role, Instant createAt, Instant lastLoginAt){
        static AdminUserView from(User user){
            return new AdminUserView(user.getId(), user.getDisplayName(), user.getRole(),user.getCreatedAt(), user.getLastLoginAt());
        }

    }
}
