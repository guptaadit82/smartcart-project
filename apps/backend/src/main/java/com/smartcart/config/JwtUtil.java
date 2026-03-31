package com.smartcart.config;
import io.jsonwebtoken.*;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import java.security.Key;
import java.util.Date;
@Component
public class JwtUtil {
    @Value("${jwt.secret}") private String secret;
    @Value("${jwt.expiration}") private long expiration;
    private Key key() { return Keys.hmacShaKeyFor(secret.getBytes()); }
    public String generateToken(Long userId, String email) {
        return Jwts.builder().subject(email).claim("userId",userId)
            .issuedAt(new Date()).expiration(new Date(System.currentTimeMillis()+expiration))
            .signWith(key()).compact();
    }
    public Claims validateToken(String token) {
        return Jwts.parser().verifyWith((javax.crypto.SecretKey)key()).build()
            .parseSignedClaims(token).getPayload();
    }
    public boolean isValid(String token) {
        try { validateToken(token); return true; } catch(Exception e){ return false; }
    }
}
