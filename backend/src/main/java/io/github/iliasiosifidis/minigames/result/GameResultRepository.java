package io.github.iliasiosifidis.minigames.result;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface GameResultRepository extends JpaRepository<GameResult, UUID> {
    List<GameResult> findTop20ByUserIdOrderByCreatedAtDesc(UUID userId);
    Optional<GameResult> findByIdAndUserId(UUID id, UUID userId);
}
