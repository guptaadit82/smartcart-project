package com.smartcart.controller;
import com.smartcart.config.JwtUtil;
import com.smartcart.dto.AuthDTOs.*;
import com.smartcart.model.User;
import com.smartcart.repository.UserRepository;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;
import java.util.Map;
@RestController @RequestMapping("/api/auth") @RequiredArgsConstructor
public class AuthController {
    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

    @PostMapping("/register")
    public ResponseEntity<?> register(@Valid @RequestBody RegisterRequest req) {
        if (userRepository.existsByEmail(req.getEmail()))
            return ResponseEntity.status(409).body(Map.of("error","Email already registered"));
        User user = new User();
        user.setEmail(req.getEmail());
        user.setPassword(passwordEncoder.encode(req.getPassword()));
        user.setName(req.getName());
        User saved = userRepository.save(user);
        return ResponseEntity.status(201).body(Map.of("message","User registered","userId",saved.getId()));
    }

    @PostMapping("/login")
    public ResponseEntity<?> login(@Valid @RequestBody LoginRequest req) {
        return userRepository.findByEmail(req.getEmail())
            .filter(u->passwordEncoder.matches(req.getPassword(),u.getPassword()))
            .map(u->{
                AuthResponse resp = new AuthResponse();
                resp.setToken(jwtUtil.generateToken(u.getId(),u.getEmail()));
                resp.setEmail(u.getEmail()); resp.setName(u.getName()); resp.setUserId(u.getId());
                return ResponseEntity.ok(resp);
            })
            .orElse(ResponseEntity.status(401).body(null));
    }

    @PostMapping("/verify")
    public ResponseEntity<?> verify(@RequestBody Map<String,String> body) {
        String token = body.get("token");
        if (token==null) return ResponseEntity.status(400).body(Map.of("error","Token required"));
        if (jwtUtil.isValid(token)) return ResponseEntity.ok(Map.of("valid",true));
        return ResponseEntity.status(401).body(Map.of("valid",false,"error","Invalid or expired token"));
    }

    @DeleteMapping("/api/test/reset")
    public ResponseEntity<?> reset() {
        userRepository.deleteAll();
        return ResponseEntity.ok(Map.of("message","Reset complete"));
    }
}
