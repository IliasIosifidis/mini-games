package io.github.iliasiosifidis.minigames.result;

import jakarta.persistence.*;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import java.time.Instant;
import java.util.Map;
import java.util.UUID;

@Entity
@Table(name = "game_results")
public class GameResult {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "user_id", nullable = false, updatable = false)
    private UUID userId;

    @Column(name = "game_id", nullable = false, length = 64, updatable = false)
    private String gameId;

    @Column(nullable = false, length = 64, updatable = false)
    private String outcome;

    @Column(nullable = false, updatable = false)
    private double confidence;

    @Column(name = "model_version", nullable = false, length = 32, updatable = false)
    private String modelVersion;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(nullable = false, columnDefinition = "jasonb", updatable = false)
    private Map<String, Object> features;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    protected GameResult(){}

    public GameResult(UUID id, UUID userId, String gameId, String outcome, double confidence, String modelVersion, Map<String, Object> features, Instant createdAt) {
        this.userId = userId;
        this.gameId = gameId;
        this.outcome = outcome;
        this.confidence = confidence;
        this.modelVersion = modelVersion;
        this.features = Map.copyOf(features);
        this.createdAt = Instant.now();
    }

    public UUID getId() {
        return id;
    }
    public UUID getUserId() {
        return userId;
    }
    public String getGameId() {
        return gameId;
    }
    public String getOutcome() {
        return outcome;
    }
    public double getConfidence() {
        return confidence;
    }
    public String getModelVersion() {
        return modelVersion;
    }
    public Map<String, Object> getFeatures() {
        return features;
    }
    public Instant getCreatedAt() {
        return createdAt;
    }
}
