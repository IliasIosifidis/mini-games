package io.github.iliasiosifidis.minigames.user;

import jakarta.persistence.*;

import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "users")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(nullable = false, length = 32)
    private String provider;

    @Column(name = "provider_subject", nullable = false)
    private String providerSubject;

    @Column(name = "display_name")
    private String displayName;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "last_login_at", nullable = false)
    private Instant lastLoginAt;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 16)
    private Role role = Role.USER;


    protected User(){} // for the JPA


    public User(String provider, String providerSubject, String displayName) {
        this.provider = provider;
        this.providerSubject = providerSubject;
        this.displayName = displayName;
        this.createdAt = Instant.now();
        this.lastLoginAt = this.createdAt;
    }

    public void recordLogin(String displayName){
        this.displayName = displayName;
        this.lastLoginAt = Instant.now();
    }

    public UUID getId() {return id;}

    public String getProvider() {
        return provider;
    }
    public String getProviderSubject() {
        return providerSubject;
    }
    public String getDisplayName() {
        return displayName;
    }
    public Instant getCreatedAt() {
        return createdAt;
    }
    public Instant getLastLoginAt() {
        return lastLoginAt;
    }
    public Role getRole() {
        return role;
    }

    public boolean isAdmin() {
        return role == Role.ADMIN;
    }
}
