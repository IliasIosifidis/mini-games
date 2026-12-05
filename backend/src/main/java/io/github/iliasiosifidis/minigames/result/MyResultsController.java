package io.github.iliasiosifidis.minigames.result;

import io.github.iliasiosifidis.minigames.user.UserService;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.Instant;
import java.util.List;
import java.util.UUID;

@RestController
public class MyResultsController {

    private final UserService userService;
    private final ResultService resultService;

    public MyResultsController(UserService userService, ResultService resultService) {
        this.userService = userService;
        this.resultService = resultService;
    }

    @GetMapping("/api/me/results")
    public List<ResultView> myResults(OAuth2AuthenticationToken auth){
        UUID userId = userService.current(auth).getId();
        return resultService.recentFor(userId).stream()
                .map(ResultView::from)
                .toList();
    }

    public record ResultView(UUID id, String gameId, String outcome, double confidence, Instant playedAt){
        static ResultView from(GameResult result){
            return new ResultView(result.getId(), result.getGameId(), result.getOutcome(), result.getConfidence(), result.getCreatedAt());
        }
    }
}
