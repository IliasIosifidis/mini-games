package io.github.iliasiosifidis.minigames.game;

import com.fasterxml.jackson.annotation.JsonProperty;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.server.ResponseStatusException;

import java.net.http.HttpClient;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import java.util.Map;

@Component
public class MlClient {

    private final RestClient http;

    public MlClient(RestClient.Builder builder, @Value("${games.ml-base-url}") String baseUrl) {
        HttpClient httpClient = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)   //For the uvicorn (FAST API) doesn't support the h2c upgrade
                .connectTimeout(Duration.ofSeconds(2))
                .build();
        JdkClientHttpRequestFactory requestFactory = new JdkClientHttpRequestFactory(httpClient);
        requestFactory.setReadTimeout(Duration.ofSeconds(5));
        this.http = builder
                .baseUrl(baseUrl)
                .requestFactory(requestFactory)
                .build();
    }

    public List<GameSummary> listGames() {
        return http.get()
                .uri("/games")
                .retrieve()
                .body(new ParameterizedTypeReference<>() {
                });
    }

    public Map<String, Object> schema(String gameId) {
        return http.get()
                .uri("/games/{id}", gameId)
                .retrieve()
                .onStatus(status -> status.value() == 404, (request, response) -> {
                    throw new ResponseStatusException(HttpStatus.NOT_FOUND, "unknown game");
                })
                .body(new ParameterizedTypeReference<>() {
                });
    }

    public Prediction predict(String gameId, Map<String, Object> features) {
        return http.post()
                .uri("/games/{id}/predict", gameId)
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("features", features))
                .retrieve()
                .onStatus(status -> status.value() == 404, (request, response) -> {
                    throw new ResponseStatusException(HttpStatus.NOT_FOUND, "unknown game");
                })
                .onStatus(status -> status.value() == 422, (request, response) -> {
                    throw new InvalidFeaturesException(new String(response.getBody().readAllBytes(), StandardCharsets.UTF_8));
                })
                .body(Prediction.class);
    }

    public record GameSummary(String id, String title, String description, double accuracy) {
    }

    public record Prediction(String game,
                             @JsonProperty("model_version") String modelVersion,
                             String outcome,
                             String label,
                             String message,
                             double confidence,
                             List<Probability> probabilities) {
    }

    public record Probability(String value, String label, double probability) {
    }

    public static class InvalidFeaturesException extends RuntimeException {
        private final String body;

        public InvalidFeaturesException(String body) {
            super("invalid features");
            this.body = body;
        }

        public String body() {
            return body;
        }
    }
}
