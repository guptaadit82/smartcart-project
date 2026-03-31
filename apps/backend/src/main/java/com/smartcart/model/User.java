package com.smartcart.model;
import jakarta.persistence.*;
import lombok.Data; import lombok.NoArgsConstructor;
import java.time.LocalDateTime;
@Entity @Table(name="users") @Data @NoArgsConstructor
public class User {
    @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
    @Column(nullable=false,unique=true) private String email;
    @Column(nullable=false) private String password;
    @Column(nullable=false) private String name;
    @Enumerated(EnumType.STRING) private Role role = Role.CUSTOMER;
    private Boolean active = true;
    @Column(name="created_at") private LocalDateTime createdAt = LocalDateTime.now();
    public enum Role { CUSTOMER, ADMIN }
}
