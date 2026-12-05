package io.github.iliasiosifidis.minigames.result;

import io.github.iliasiosifidis.minigames.game.MlClient;
import jakarta.transaction.Transactional;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class ResultService {
    private final GameResultRepository results;

    public ResultService(GameResultRepository results) {
        this.results = results;
    }

    @Transactional
    public GameResult record(UUID userId, String gameId, Map<String, Object> features,
                             MlClient.Prediction prediction) {
        return results.save(new GameResult(userId, gameId, prediction.outcome(),
                prediction.confidence(), prediction.modelVersion(), features));
    }

    @Transactional
    public List<GameResult> recentFor(UUID userId){
        return results.findTop20ByUserIdOrderByCreatedAtDesc(userId);
    }
}
