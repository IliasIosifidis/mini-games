package io.github.iliasiosifidis.minigames.game;

import io.github.iliasiosifidis.minigames.result.ResultService;
import io.github.iliasiosifidis.minigames.user.User;
import io.github.iliasiosifidis.minigames.user.UserService;
import jakarta.annotation.Nullable;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api")
public class GameController {

    private final MlClient ml;
    private final UserService userService;
    private final ResultService resultService;

    public GameController(MlClient ml, UserService userService, ResultService resultService) {
        this.ml = ml;
        this.userService = userService;
        this.resultService = resultService;
    }

    @GetMapping("/games")
    public List<MlClient.GameSummary> list(){
        return ml.listGames();
    }

    @GetMapping("/games/{gameId}")
    public Map<String, Object> schema(@PathVariable String gameId){
        return ml.schema(gameId);
    }

    @PostMapping("/games/{gameId}/play")
    public PlayResponse play(@PathVariable String gameId,
                             @Valid @RequestBody PlayRequest request,
                             @Nullable OAuth2AuthenticationToken auth){
        MlClient.Prediction prediction = ml.predict(gameId, request.features());
        UUID resultId = null;
        if (auth != null){
            User user = userService.current(auth);
            resultId = resultService.record(user.getId(), gameId, request.features(),prediction).getId();
        }
        return new PlayResponse(prediction, resultId);
    }

    @GetMapping("/csrf")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void csrf(CsrfToken token){
        token.getToken(); // loading the token makes Spring write the XSRF-TOKEN cookie
    }

    @ExceptionHandler(MlClient.InvalidFeaturesException.class)
    public ResponseEntity<String> invalidFeatures(MlClient.InvalidFeaturesException e){
        return ResponseEntity.status(HttpStatus.UNPROCESSABLE_CONTENT)
                .contentType(MediaType.APPLICATION_JSON)
                .body(e.body());
    }

    public record PlayResponse(MlClient.Prediction prediction, @Nullable UUID resultId){}
    public record PlayRequest(@NotNull Map<String, Object> features){}
}
